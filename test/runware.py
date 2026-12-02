"""Standalone Runware smoke tests for the unified client."""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cli.client import Client
from cli.core import ProviderError
from srv.logger import init, log
from test.helpers import parse_kwargs, process_response

IMAGE_MODEL = "runware:z-image@0"
VIDEO_MODEL = "sandai:magi@2"
PROMPTS = {
    "t2i": "A red fox on a snowy alpine ridge at sunrise, crisp natural-history photography.",
    "i2i": "Add soft golden-hour light while preserving the original landscape and subjects.",
    "t2v": "A red kite circles above a rugged coastline as waves break below; track toward a lighthouse in sea mist.",
    "i2v": "Animate the landscape with subtle environmental movement and a slow camera push toward the horizon.",
    "r2v": "Use Image 1 as the character and Image 2 as the background in a cinematic five-second shot.",
}


def _output_path(output_dir: Path, model: str, workflow: str) -> Path:
    extension = ".png" if workflow in {"t2i", "i2i"} else ".mp4"
    safe_model = model.replace(":", "-").replace("@", "-")
    return output_dir / f"runware-{safe_model}-{workflow}{extension}"


def _run(
    client: Client,
    model: str,
    workflow: str,
    prompt: str,
    image: str | None,
    output: Path,
    kwargs: dict[str, Any],
    webhook: str | None = None,
) -> None:
    request = {"model": model, "prompt": prompt, "workflow": workflow, **kwargs}
    if image is not None:
        request["image"] = image
    log.info('Runware request: model="%s" workflow="%s" image="%s"', model, workflow, image)
    if webhook:
        response = client.submit_async(**request, webhook=webhook)
    else:
        response = client.submit(**request)
    process_response(client, response, output)
    if webhook:
        return
    if response.status != "completed":
        raise RuntimeError(f"Runware task {response.request_id} did not complete: {response.error}")
    if not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError(f"Runware task {response.request_id} produced no saved media at {output}")


def _all_cases() -> list[tuple[str, str, str | None, dict[str, Any]]]:
    return [
        (IMAGE_MODEL, "t2i", None, {"width": 1024, "height": 1024}),
        (IMAGE_MODEL, "i2i", "samples/char-natgeo.jpg", {"width": 1024, "height": 1024}),
        (VIDEO_MODEL, "t2v", None, {"width": 1920, "height": 1080, "duration": 4}),
        (VIDEO_MODEL, "i2v", "samples/char-natgeo.jpg", {"width": 1920, "height": 1080, "duration": 4}),
        (
            VIDEO_MODEL,
            "r2v",
            None,
            {
                "width": 1920,
                "height": 1080,
                "duration": 5,
                "reference_images": ["samples/char-natgeo.jpg", "samples/bg-sunset.jpg"],
            },
        ),
    ]


def main() -> None:
    init()
    parser = argparse.ArgumentParser(description="Test Runware image and video generation")
    parser.add_argument("--all", action="store_true", help="Run all documented model/workflow combinations")
    parser.add_argument("--model", help="Runware model identifier")
    parser.add_argument("--workflow", choices=("t2i", "i2i", "t2v", "i2v", "r2v"), help="Generation workflow")
    parser.add_argument("--prompt", help="Generation prompt (required for a single run)")
    parser.add_argument("--image", default=None, help="Optional image URL or local path")
    parser.add_argument("--webhook", default=None, help="Optional HTTPS callback for async submission")
    parser.add_argument("--output", default=None, help="Optional output path for a synchronous run")
    parser.add_argument("--output-dir", default="/tmp", help="Directory for generated media in --all mode")
    parser.add_argument("--kwargs", default="{}", type=parse_kwargs, help="Runware task options as a JSON object")
    args = parser.parse_args()

    if not os.environ.get("RUNWARE_API_KEY"):
        parser.error("RUNWARE_API_KEY environment variable not set")
    if args.all:
        single_run_options = (args.model, args.workflow, args.prompt, args.image, args.webhook, args.output)
        if any(single_run_options):
            parser.error("--all cannot be combined with single-run options")
    elif not args.model or not args.workflow or not args.prompt:
        parser.error("--model, --workflow, and --prompt are required unless --all is used")

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    client = Client(provider="runware")
    log.info("Client: %s", client)
    try:
        if args.all:
            failures = []
            for model, workflow, image, kwargs in _all_cases():
                prompt = f"{PROMPTS[workflow]} Variation {time.time_ns() % 1_000_000}."
                try:
                    _run(client, model, workflow, prompt, image, _output_path(output_dir, model, workflow), kwargs)
                except (ProviderError, RuntimeError) as error:
                    failure = f"{model} {workflow}: {error}"
                    failures.append(failure)
                    log.error("Runware smoke test failed: %s", failure)
            if failures:
                raise RuntimeError(f"{len(failures)} Runware smoke test(s) failed: {'; '.join(failures)}")
            return

        output = Path(args.output) if args.output else _output_path(output_dir, args.model, args.workflow)
        _run(
            client,
            args.model,
            args.workflow,
            args.prompt,
            args.image,
            output,
            args.kwargs,
            webhook=args.webhook,
        )
    finally:
        client.close()


if __name__ == "__main__":
    main()
