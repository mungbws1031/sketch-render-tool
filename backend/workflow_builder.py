import json
from pathlib import Path


class WorkflowBuildError(Exception):
    pass


def load_node_map(node_map_path: Path) -> dict:
    return json.loads(Path(node_map_path).read_text(encoding="utf-8"))


def build_workflow(template: dict, node_map: dict, params: dict) -> dict:
    """template(ComfyUI API 포맷 워크플로우)를 깊은 복사한 뒤,
    node_map에 정의된 역할(role)에 따라 params 값을 해당 노드에 치환한다."""
    workflow = json.loads(json.dumps(template))
    for role, value in params.items():
        if role not in node_map:
            raise WorkflowBuildError(f"node_map에 '{role}' 항목이 없습니다")
        mapping = node_map[role]
        node_id = mapping["node_id"]
        input_key = mapping["input_key"]
        if node_id not in workflow:
            raise WorkflowBuildError(f"워크플로우에 노드 '{node_id}'가 없습니다 (role={role})")
        workflow[node_id]["inputs"][input_key] = value
    return workflow
