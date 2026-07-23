from pathlib import Path
from unittest.mock import MagicMock, patch

from backend.comfyui_launcher import ensure_comfyui_running


def test_returns_true_immediately_if_already_alive():
    client = MagicMock()
    client.is_alive.return_value = True
    with patch("backend.comfyui_launcher.subprocess.Popen") as mock_popen:
        assert ensure_comfyui_running(client, Path("C:/ComfyUI")) is True
        mock_popen.assert_not_called()


def test_launches_and_returns_true_once_alive():
    client = MagicMock()
    client.is_alive.side_effect = [False, False, True]
    with patch("backend.comfyui_launcher.subprocess.Popen") as mock_popen, \
         patch("backend.comfyui_launcher.time.sleep"):
        result = ensure_comfyui_running(client, Path("C:/ComfyUI"), startup_timeout=10.0)
        assert result is True
        mock_popen.assert_called_once()


def test_returns_false_on_startup_timeout():
    client = MagicMock()
    client.is_alive.return_value = False
    with patch("backend.comfyui_launcher.subprocess.Popen"), \
         patch("backend.comfyui_launcher.time.sleep"):
        assert ensure_comfyui_running(client, Path("C:/ComfyUI"), startup_timeout=5.0) is False
