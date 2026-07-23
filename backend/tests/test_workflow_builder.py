import pytest
from backend.workflow_builder import build_workflow, load_node_map, WorkflowBuildError

TEMPLATE = {
    "3": {"class_type": "KSampler", "inputs": {"seed": 0, "steps": 25}},
    "6": {"class_type": "CLIPTextEncode", "inputs": {"text": ""}},
    "7": {"class_type": "CLIPTextEncode", "inputs": {"text": ""}},
    "10": {"class_type": "LoadImage", "inputs": {"image": ""}},
    "12": {"class_type": "ControlNetApply", "inputs": {"strength": 1.0}},
}

NODE_MAP = {
    "positive_prompt": {"node_id": "6", "input_key": "text"},
    "negative_prompt": {"node_id": "7", "input_key": "text"},
    "seed": {"node_id": "3", "input_key": "seed"},
    "controlnet_strength": {"node_id": "12", "input_key": "strength"},
    "input_image": {"node_id": "10", "input_key": "image"},
}


def test_build_workflow_patches_all_mapped_values():
    params = {
        "positive_prompt": "white ABS plastic, studio lighting",
        "negative_prompt": "blurry, low quality",
        "seed": 42,
        "controlnet_strength": 0.8,
        "input_image": "sketch_001.png",
    }
    result = build_workflow(TEMPLATE, NODE_MAP, params)
    assert result["6"]["inputs"]["text"] == "white ABS plastic, studio lighting"
    assert result["7"]["inputs"]["text"] == "blurry, low quality"
    assert result["3"]["inputs"]["seed"] == 42
    assert result["12"]["inputs"]["strength"] == 0.8
    assert result["10"]["inputs"]["image"] == "sketch_001.png"


def test_build_workflow_does_not_mutate_template():
    build_workflow(TEMPLATE, NODE_MAP, {"seed": 99})
    assert TEMPLATE["3"]["inputs"]["seed"] == 0


def test_build_workflow_raises_on_unknown_role():
    with pytest.raises(WorkflowBuildError):
        build_workflow(TEMPLATE, NODE_MAP, {"unknown_role": "x"})


def test_build_workflow_raises_on_missing_node_in_template():
    bad_map = {"seed": {"node_id": "999", "input_key": "seed"}}
    with pytest.raises(WorkflowBuildError):
        build_workflow(TEMPLATE, bad_map, {"seed": 1})


def test_load_node_map_reads_json_file(tmp_path):
    node_map_file = tmp_path / "node_map.json"
    node_map_file.write_text('{"seed": {"node_id": "3", "input_key": "seed"}}', encoding="utf-8")
    result = load_node_map(node_map_file)
    assert result == {"seed": {"node_id": "3", "input_key": "seed"}}
