import time

import requests


class ComfyUIError(Exception):
    pass


class ComfyUIClient:
    def __init__(self, base_url: str = "http://127.0.0.1:8188", poll_interval: float = 2.0, timeout: float = 300.0):
        self.base_url = base_url.rstrip("/")
        self.poll_interval = poll_interval
        self.timeout = timeout

    def is_alive(self) -> bool:
        try:
            resp = requests.get(f"{self.base_url}/system_stats", timeout=5)
            return resp.status_code == 200
        except requests.RequestException:
            return False

    def submit_workflow(self, workflow: dict) -> str:
        resp = requests.post(f"{self.base_url}/prompt", json={"prompt": workflow}, timeout=10)
        if resp.status_code != 200:
            raise ComfyUIError(f"워크플로우 제출 실패: {resp.status_code} {resp.text}")
        data = resp.json()
        prompt_id = data.get("prompt_id")
        if not prompt_id:
            raise ComfyUIError(f"응답에 prompt_id가 없습니다: {data}")
        return prompt_id

    def wait_for_result(self, prompt_id: str) -> dict:
        elapsed = 0.0
        while elapsed < self.timeout:
            resp = requests.get(f"{self.base_url}/history/{prompt_id}", timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                entry = data.get(prompt_id)
                if entry is not None:
                    status = entry.get("status", {})
                    if status.get("status_str") == "error":
                        raise ComfyUIError(f"ComfyUI 생성 실패: {status}")
                    if status.get("completed"):
                        return entry
            time.sleep(self.poll_interval)
            elapsed += self.poll_interval
        raise ComfyUIError(f"타임아웃: {self.timeout}초 내에 완료되지 않았습니다")

    def fetch_image_bytes(self, filename: str, subfolder: str = "", folder_type: str = "output") -> bytes:
        params = {"filename": filename, "subfolder": subfolder, "type": folder_type}
        resp = requests.get(f"{self.base_url}/view", params=params, timeout=30)
        if resp.status_code != 200:
            raise ComfyUIError(f"이미지 조회 실패: {resp.status_code}")
        return resp.content
