"""Tests for the standalone VidLab video CLI helpers."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

CLI_SPEC = importlib.util.spec_from_file_location("vidlab_video_cli", Path(__file__).with_name("test-vidlab-video.py"))
assert CLI_SPEC is not None and CLI_SPEC.loader is not None
CLI = importlib.util.module_from_spec(CLI_SPEC)
sys.modules[CLI_SPEC.name] = CLI
CLI_SPEC.loader.exec_module(CLI)


@pytest.mark.parametrize(
    ("options", "prompt_file_content", "expected_prompt", "expected"),
    [
        ([], None, "A test", ("720p", "16:9")),
        (["--resolution", "1080p", "--ar", "9:16"], "A prompt\nfrom a file\n", "A prompt\nfrom a file\n", ("1080p", "9:16")),
    ],
)
def test_prompt_resolution_and_aspect_ratio_are_forwarded(
    monkeypatch, tmp_path, options, prompt_file_content, expected_prompt, expected
):
    request = {}

    class FakeResponse:
        status = "completed"
        request_id = "generation-123"
        error = None

    class FakeClient:
        def __init__(self, provider):
            assert provider == "vidlab"

        def submit(self, **kwargs):
            request.update(kwargs)
            return FakeResponse()

        def close(self):
            pass

    def save_output(_client, _response, output):
        output.write_bytes(b"video")

    prompt_argument = "A test"
    if prompt_file_content is not None:
        prompt_file = tmp_path / "prompt.txt"
        prompt_file.write_text(prompt_file_content, encoding="utf-8")
        prompt_argument = str(prompt_file)
    monkeypatch.setattr(
        sys,
        "argv",
        ["test-vidlab-video.py", "--model", "wan-3.0", "--prompt", prompt_argument, *options],
    )
    monkeypatch.setenv("VIDLAB_API_KEY", "test-key")
    monkeypatch.setattr(CLI, "REPOSITORY_ROOT", tmp_path)
    monkeypatch.setattr(CLI, "Client", FakeClient)
    monkeypatch.setattr(CLI, "init", lambda: None)
    monkeypatch.setattr(CLI, "process_response", save_output)

    CLI.main()

    assert request["prompt"] == expected_prompt
    assert request["resolution"] == expected[0]
    assert request["aspect_ratio"] == expected[1]
    assert (tmp_path / "tmp" / "vidlab-wan-3.0-1.mp4").read_bytes() == b"video"


def test_output_path_uses_next_available_number(tmp_path):
    first = tmp_path / "vidlab-wan-3.0-1.mp4"
    first.touch()
    second = tmp_path / "vidlab-wan-3.0-2.mp4"
    second.touch()

    output = CLI._reserve_output_path(tmp_path, "wan-3.0")  # pylint: disable=protected-access

    assert output.name == "vidlab-wan-3.0-3.mp4"
    assert output.is_file()
    assert first.stat().st_size == second.stat().st_size == 0
