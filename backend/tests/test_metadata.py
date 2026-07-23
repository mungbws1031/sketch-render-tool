from PIL import Image
from backend.metadata import embed_metadata, read_metadata


def test_embed_and_read_metadata_roundtrip(tmp_path):
    img_path = tmp_path / "test.png"
    Image.new("RGB", (8, 8), color="red").save(img_path)
    params = {"positive_prompt": "white ABS", "seed": 42, "controlnet_strength": 0.8}

    embed_metadata(img_path, params)
    result = read_metadata(img_path)

    assert result == params


def test_read_metadata_returns_none_when_absent(tmp_path):
    img_path = tmp_path / "plain.png"
    Image.new("RGB", (8, 8), color="blue").save(img_path)

    assert read_metadata(img_path) is None


def test_embed_metadata_preserves_korean_text(tmp_path):
    img_path = tmp_path / "korean.png"
    Image.new("RGB", (8, 8), color="green").save(img_path)
    params = {"positive_prompt": "하얀색 ABS 플라스틱"}

    embed_metadata(img_path, params)
    result = read_metadata(img_path)

    assert result["positive_prompt"] == "하얀색 ABS 플라스틱"
