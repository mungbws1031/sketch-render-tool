import json
from pathlib import Path

from PIL import Image
from PIL.PngImagePlugin import PngInfo

METADATA_KEY = "sketchforge_params"


def embed_metadata(image_path: Path, params: dict) -> None:
    """PNG 파일에 생성 파라미터를 tEXt 청크로 임베드하고 같은 경로에 재저장한다."""
    img = Image.open(image_path)
    png_info = PngInfo()
    png_info.add_text(METADATA_KEY, json.dumps(params, ensure_ascii=False))
    img.save(image_path, pnginfo=png_info)


def read_metadata(image_path: Path) -> dict | None:
    """PNG에서 sketchforge 파라미터를 복원한다. 임베드된 게 없으면 None."""
    img = Image.open(image_path)
    raw = getattr(img, "text", {}).get(METADATA_KEY)
    if raw is None:
        return None
    return json.loads(raw)
