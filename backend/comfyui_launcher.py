import subprocess
import time
from pathlib import Path


def ensure_comfyui_running(client, comfyui_dir: Path, python_exe: str = "python", startup_timeout: float = 60.0) -> bool:
    """ComfyUI가 이미 떠있으면 True를 즉시 반환한다.
    아니면 서브프로세스로 기동을 시도하고, startup_timeout 안에 살아나면 True, 아니면 False."""
    if client.is_alive():
        return True

    subprocess.Popen(
        [python_exe, "main.py", "--listen", "127.0.0.1", "--port", "8188"],
        cwd=str(comfyui_dir),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    elapsed = 0.0
    interval = 2.0
    while elapsed < startup_timeout:
        time.sleep(interval)
        elapsed += interval
        if client.is_alive():
            return True
    return False
