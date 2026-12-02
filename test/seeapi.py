"""Standalone SeeAPI smoke test for the unified client."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cli.client import Client
from srv.logger import init, log
from test.helpers import parse_kwargs, process_response


def main() -> None:
    init()
    parser = argparse.ArgumentParser(description="Test SeeAPI image and video generation")
    parser.add_argument("--model", required=True, help="SeeAPI model identifier")
    parser.add_argument(
        "--workflow",
        choices=("t2i", "i2i", "t2v", "r2v"),
        required=True,
        help="Generation workflow",
    )
    parser.add_argument("--prompt", required=True, help="Generation prompt")
    parser.add_argument("--image", default=None, help="Optional publicly accessible image URL")
    parser.add_argument("--video", default=None, help="Optional publicly accessible video URL")
    parser.add_argument("--webhook", default=None, help="Optional HTTPS callback URL")
    parser.add_argument("--output", default=None, help="Optional output path")
    parser.add_argument("--kwargs", default="{}", type=parse_kwargs, help="Model input options as a JSON object")
    args = parser.parse_args()

    if not os.environ.get("SEEAPI_API_KEY"):
        parser.error("SEEAPI_API_KEY environment variable not set")

    if args.output:
        output = Path(args.output)
    else:
        extension = ".png" if args.workflow in {"t2i", "i2i"} else ".mp4"
        output = Path("/tmp") / f"seeapi-{args.model}-{args.workflow}{extension}"

    request: dict[str, Any] = {
        "model": args.model,
        "workflow": args.workflow,
        "prompt": args.prompt,
        **args.kwargs,
    }
    if args.image is not None:
        request["image"] = args.image
    if args.video is not None:
        request["video"] = args.video

    log.info('SeeAPI request: model="%s" workflow="%s"', args.model, args.workflow)
    client = Client(provider="seeapi")
    try:
        if args.webhook:
            response = client.submit_async(**request, webhook=args.webhook)
        else:
            response = client.submit(**request)
        process_response(client, response, str(output))
        if not args.webhook and response.status != "completed":
            raise RuntimeError(f"SeeAPI task {response.request_id} did not complete: {response.error}")
    finally:
        client.close()


if __name__ == "__main__":
    main()
