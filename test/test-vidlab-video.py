"""Manually generate a VidLab video with optional reference images."""

# pylint: disable=invalid-name

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cli.client import Client
from srv.logger import init, log
from test.helpers import process_response, reserve_video_output_path, video_prompt_name

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent


def _positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be a positive integer") from error
    if number <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def _read_prompt(value: str) -> str:
    prompt_file = Path(value)
    if prompt_file.is_file():
        return prompt_file.read_text(encoding="utf-8")
    return value


def main() -> None:
    init()
    parser = argparse.ArgumentParser(description="Generate a VidLab video with optional reference images")
    parser.add_argument("--model", required=True, help="VidLab video model identifier")
    parser.add_argument("--prompt", required=True, help="Prompt text or path to a UTF-8 text file")
    parser.add_argument(
        "--image",
        dest="images",
        action="append",
        default=[],
        help="Reference image URL or local path; may be supplied multiple times",
    )
    parser.add_argument("--duration", type=_positive_int, default=5, help="Duration in seconds (default: 5)")
    parser.add_argument(
        "--resolution",
        default="720p",
        help="VidLab resolution preset (default: 720p)",
    )
    parser.add_argument("--ar", default="16:9", help="Aspect ratio (default: 16:9)")
    args = parser.parse_args()

    if not os.environ.get("VIDLAB_API_KEY"):
        parser.error("VIDLAB_API_KEY environment variable not set")

    workflow = "i2v" if args.images else "t2v"
    output = reserve_video_output_path(
        REPOSITORY_ROOT / "tmp",
        args.model,
        video_prompt_name(args.prompt),
        workflow,
        "vidlab",
    )
    client = Client(provider="vidlab")
    log.info('VidLab request: model="%s" images=%d output="%s"', args.model, len(args.images), output)
    try:
        request = {
            "model": args.model,
            "prompt": _read_prompt(args.prompt),
            "workflow": workflow,
            "duration": args.duration,
            "resolution": args.resolution,
            "aspect_ratio": args.ar,
        }
        if args.images:
            request["image"] = args.images
        response = client.submit(**request)
        if response.status != "completed":
            raise RuntimeError(f"VidLab generation {response.request_id} did not complete: {response.error}")
        process_response(client, response, output)
        if not output.is_file() or output.stat().st_size == 0:
            raise RuntimeError(f"VidLab generation {response.request_id} produced no video at {output}")
        log.info('Output: path="%s"', output)
    finally:
        client.close()
        if output.exists() and output.stat().st_size == 0:
            output.unlink()


if __name__ == "__main__":
    main()
