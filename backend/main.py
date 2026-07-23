import json
import os
import uuid
from io import BytesIO
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from PIL import Image

from .comfyui_client import ComfyUIClient, ComfyUIError
from .comfyui_launcher import ensure_comfyui_running
from .metadata import embed_metadata
from .workflow_builder import WorkflowBuildError, build_workflow, load_node_map

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
WORKFLOWS_DIR = BASE_DIR / "workflows"
OUTPUTS_DIR = BASE_DIR / "outputs"
OUTPUTS_DIR.mkdir(exist_ok=True)

MAX_IMAGE_SIZE = 4096
ALLOWED_CONTENT_TYPES = {"image/png", "image/jpeg"}

COMFYUI_DIR = Path(os.environ.get("COMFYUI_DIR", "C:/ComfyUI"))
COMFYUI_PYTHON = os.environ.get("COMFYUI_PYTHON", "python")
COMFYUI_INPUT_DIR = Path(os.environ.get("COMFYUI_INPUT_DIR", "."))

app = FastAPI(title="SketchForge")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/outputs", StaticFiles(directory=str(OUTPUTS_DIR)), name="outputs")

comfyui = ComfyUIClient(base_url=os.environ.get("COMFYUI_URL", "http://127.0.0.1:8188"))
JOBS: dict[str, dict] = {}


def _discover_controlnet_types() -> dict[str, tuple[Path, Path]]:
    types: dict[str, tuple[Path, Path]] = {}
    if not WORKFLOWS_DIR.exists():
        return types
    for template_path in sorted(WORKFLOWS_DIR.glob("sketch_render_*.json")):
        name = template_path.stem[len("sketch_render_"):]
        node_map_path = WORKFLOWS_DIR / f"node_map_{name}.json"
        if node_map_path.exists():
            types[name] = (template_path, node_map_path)
    return types


def _validate_image(upload: UploadFile, data: bytes) -> None:
    if upload.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(400, f"지원하지 않는 이미지 형식입니다: {upload.content_type}")
    try:
        img = Image.open(BytesIO(data))
        if max(img.size) > MAX_IMAGE_SIZE:
            raise HTTPException(400, f"이미지가 너무 큽니다 (최대 {MAX_IMAGE_SIZE}px)")
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(400, "손상되었거나 지원하지 않는 이미지 파일입니다")


def _run_generation(job_id: str, image_filename: str, params: dict, controlnet_type: str) -> None:
    JOBS[job_id] = {"status": "running"}
    try:
        if not ensure_comfyui_running(comfyui, COMFYUI_DIR, COMFYUI_PYTHON):
            raise ComfyUIError("ComfyUI 서버를 시작할 수 없습니다")

        types = _discover_controlnet_types()
        if controlnet_type not in types:
            raise WorkflowBuildError(f"지원하지 않는 controlnet_type: {controlnet_type}")
        template_path, node_map_path = types[controlnet_type]
        template = json.loads(template_path.read_text(encoding="utf-8"))
        node_map = load_node_map(node_map_path)

        workflow_params = {**params, "input_image": image_filename}
        workflow = build_workflow(template, node_map, workflow_params)

        prompt_id = comfyui.submit_workflow(workflow)
        entry = comfyui.wait_for_result(prompt_id)

        image_info = None
        for node_output in entry.get("outputs", {}).values():
            if "images" in node_output:
                image_info = node_output["images"][0]
                break
        if image_info is None:
            raise ComfyUIError("결과 이미지를 찾을 수 없습니다")

        image_bytes = comfyui.fetch_image_bytes(
            image_info["filename"], image_info.get("subfolder", ""), image_info.get("type", "output")
        )
        result_path = OUTPUTS_DIR / f"{job_id}.png"
        result_path.write_bytes(image_bytes)
        params_used = {**params, "controlnet_type": controlnet_type}
        embed_metadata(result_path, params_used)

        JOBS[job_id] = {"status": "done", "image_url": f"/outputs/{job_id}.png", "params_used": params_used}
    except (ComfyUIError, WorkflowBuildError) as exc:
        JOBS[job_id] = {"status": "error", "error_message": str(exc)}
    except Exception as exc:  # 예상 밖 실패도 job 상태로 노출 (백그라운드 태스크가 조용히 죽지 않게)
        JOBS[job_id] = {"status": "error", "error_message": f"예상치 못한 오류: {exc}"}


@app.get("/api/controlnet-types")
async def get_controlnet_types():
    return {"types": list(_discover_controlnet_types().keys())}


@app.post("/api/generate")
async def generate(
    background_tasks: BackgroundTasks,
    sketch: UploadFile = File(...),
    prompt: str = Form(...),
    negative_prompt: str = Form(""),
    controlnet_weight: float = Form(0.8),
    controlnet_type: str = Form(...),
    seed: Optional[int] = Form(None),
):
    types = _discover_controlnet_types()
    if controlnet_type not in types:
        raise HTTPException(400, f"지원하지 않는 controlnet_type: {controlnet_type} (사용 가능: {list(types)})")
    if not (0.3 <= controlnet_weight <= 1.2):
        raise HTTPException(400, "controlnet_weight는 0.3~1.2 사이여야 합니다")

    data = await sketch.read()
    _validate_image(sketch, data)

    job_id = str(uuid.uuid4())
    suffix = Path(sketch.filename or "").suffix or ".png"
    image_filename = f"{job_id}{suffix}"
    COMFYUI_INPUT_DIR.mkdir(parents=True, exist_ok=True)
    (COMFYUI_INPUT_DIR / image_filename).write_bytes(data)

    actual_seed = seed if seed is not None else uuid.uuid4().int % (2**32)
    params = {
        "positive_prompt": prompt,
        "negative_prompt": negative_prompt,
        "controlnet_strength": controlnet_weight,
        "seed": actual_seed,
    }

    JOBS[job_id] = {"status": "queued"}
    background_tasks.add_task(_run_generation, job_id, image_filename, params, controlnet_type)
    return {"job_id": job_id}


@app.get("/api/jobs/{job_id}")
async def get_job(job_id: str):
    job = JOBS.get(job_id)
    if job is None:
        raise HTTPException(404, "job을 찾을 수 없습니다")
    return job
