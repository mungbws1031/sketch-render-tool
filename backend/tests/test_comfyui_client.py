from unittest.mock import MagicMock, patch

import pytest
import requests

from backend.comfyui_client import ComfyUIClient, ComfyUIError


def test_is_alive_true_when_200():
    client = ComfyUIClient()
    with patch("backend.comfyui_client.requests.get") as mock_get:
        mock_get.return_value = MagicMock(status_code=200)
        assert client.is_alive() is True


def test_is_alive_false_on_connection_error():
    client = ComfyUIClient()
    with patch("backend.comfyui_client.requests.get", side_effect=requests.RequestException):
        assert client.is_alive() is False


def test_submit_workflow_returns_prompt_id():
    client = ComfyUIClient()
    with patch("backend.comfyui_client.requests.post") as mock_post:
        mock_post.return_value = MagicMock(status_code=200, json=lambda: {"prompt_id": "abc123"})
        assert client.submit_workflow({"3": {}}) == "abc123"


def test_submit_workflow_raises_on_non_200():
    client = ComfyUIClient()
    with patch("backend.comfyui_client.requests.post") as mock_post:
        mock_post.return_value = MagicMock(status_code=500, text="internal error")
        with pytest.raises(ComfyUIError):
            client.submit_workflow({"3": {}})


def test_submit_workflow_raises_on_connection_error():
    client = ComfyUIClient()
    with patch("backend.comfyui_client.requests.post", side_effect=requests.ConnectionError):
        with pytest.raises(ComfyUIError):
            client.submit_workflow({"3": {}})


def test_submit_workflow_raises_when_prompt_id_missing():
    client = ComfyUIClient()
    with patch("backend.comfyui_client.requests.post") as mock_post:
        mock_post.return_value = MagicMock(status_code=200, json=lambda: {})
        with pytest.raises(ComfyUIError):
            client.submit_workflow({"3": {}})


def test_wait_for_result_returns_entry_when_completed():
    client = ComfyUIClient(poll_interval=0.01, timeout=1.0)
    response = MagicMock(status_code=200, json=lambda: {"abc123": {"status": {"completed": True}, "outputs": {}}})
    with patch("backend.comfyui_client.requests.get", return_value=response):
        entry = client.wait_for_result("abc123")
        assert entry["status"]["completed"] is True


def test_wait_for_result_raises_on_error_status():
    client = ComfyUIClient(poll_interval=0.01, timeout=1.0)
    response = MagicMock(
        status_code=200,
        json=lambda: {"abc123": {"status": {"status_str": "error", "completed": False}}},
    )
    with patch("backend.comfyui_client.requests.get", return_value=response):
        with pytest.raises(ComfyUIError):
            client.wait_for_result("abc123")


def test_wait_for_result_raises_on_timeout():
    client = ComfyUIClient(poll_interval=0.01, timeout=0.03)
    response = MagicMock(status_code=200, json=lambda: {})
    with patch("backend.comfyui_client.requests.get", return_value=response):
        with pytest.raises(ComfyUIError):
            client.wait_for_result("abc123")


def test_wait_for_result_raises_comfyui_error_on_connection_error_mid_poll():
    client = ComfyUIClient(poll_interval=0.01, timeout=1.0)
    with patch("backend.comfyui_client.requests.get", side_effect=requests.ConnectionError):
        with pytest.raises(ComfyUIError):
            client.wait_for_result("abc123")


def test_fetch_image_bytes_returns_content():
    client = ComfyUIClient()
    response = MagicMock(status_code=200, content=b"fake-png-bytes")
    with patch("backend.comfyui_client.requests.get", return_value=response):
        assert client.fetch_image_bytes("out.png") == b"fake-png-bytes"


def test_fetch_image_bytes_raises_on_connection_error():
    client = ComfyUIClient()
    with patch("backend.comfyui_client.requests.get", side_effect=requests.ConnectionError):
        with pytest.raises(ComfyUIError):
            client.fetch_image_bytes("out.png")
