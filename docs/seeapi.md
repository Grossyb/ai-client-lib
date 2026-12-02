# SeeAPI

The `seeapi` provider uses SeeAPI's unified asynchronous generation API at
`https://api.seeapi.com/v1/generations`.

## Credentials

Set `SEEAPI_API_KEY` or pass `api_key` when constructing a client. Requests use
Bearer authentication. Keep the key in an environment variable or secret
store; never put it in source code or chat.

## Representative models and endpoints

| Model | Endpoint | Workflow |
| --- | --- | --- |
| [`z-image-turbo`](https://www.seeapi.com/docs/z-image-turbo/text-to-image/) | `text-to-image` | `text-to-image` (`t2i`) |
| [`flux-3-klein`](https://www.seeapi.com/docs/flux-3-klein/text-to-image/) | `text-to-image` | `text-to-image` (`t2i`) |
| [`flux-3-klein`](https://www.seeapi.com/docs/flux-3-klein/image-edit/) | `image-edit` | `image-to-image` (`i2i`), `edit` |
| [`wan-3-0`](https://www.seeapi.com/docs/wan-3-0/text-to-video/) | `text-to-video` | `text-to-video` (`t2v`) |
| [`wan-3-0`](https://www.seeapi.com/docs/wan-3-0/reference-to-video/) | `reference-to-video` | Reference-to-video (`r2v`) |
| [`magi-2`](https://www.seeapi.com/docs/magi-2/text-to-video/) | `text-to-video` | `text-to-video` (`t2v`) |
| [`magi-2`](https://www.seeapi.com/docs/magi-2/reference-to-video/) | `reference-to-video` | Reference-to-video (`r2v`) |

These are representative models, not a closed list. Supply other SeeAPI model
IDs directly, along with a supported workflow and the model's documented
parameters. For `wan-3-0` and `magi-2`, a prompt-only request defaults to
`text-to-video`; use `workflow="r2v"` for references.

## Synchronous generation

`submit` creates an asynchronous SeeAPI generation, then polls its task details
until it reaches a terminal state or `ClientConfig.poll_timeout` expires.
Generated asset URLs are available on `response.media_url` and
`response.media_urls`.

```python
from cli import Client

with Client("seeapi") as client:
    image = client.submit(
        model="z-image-turbo",
        prompt="A red fox on a snowy alpine ridge at sunrise",
        workflow="t2i",
        aspect_ratio="16:9",
    )
    print(image.media_url)

    video = client.submit(
        model="magi-2",
        prompt="A red kite circles above a rugged coastline",
        workflow="t2v",
        duration_seconds=5,
    )
```

For image editing, pass an accessible image URL. `image` is mapped to
`input.input_images`; the API does not accept local files or data URIs for
references.

```python
edited = client.submit(
    model="flux-3-klein",
    workflow="i2i",
    image="https://example.com/input.png",
    prompt="Change the teapot to matte blue while preserving its shape",
    width=1024,
    height=1024,
)
```

For reference-to-video, pass public image and/or video URLs. `image` maps to
`input.reference_images`. The `video` argument maps to `reference_video_urls`
for Wan 3.0 and `reference_video` for MAGI-2. Additional reference arrays and
video settings can be supplied as keyword arguments using the field names in
the selected model guide.

```python
video = client.submit(
    model="wan-3-0",
    workflow="r2v",
    image="https://example.com/character.png",
    prompt="Use the reference image as the character in a cinematic scene",
    duration_seconds=5,
    resolution="720p",
)
```

## Asynchronous generation and webhooks

`submit_async` returns the accepted task immediately. The supplied `webhook`
is sent as SeeAPI's `callback_url`. For retries of the same request, supply the
same optional `idempotency_key`; otherwise the adapter creates one per
submission.

```python
response = client.submit_async(
    model="magi-2",
    workflow="t2v",
    prompt="A lighthouse keeper climbs a spiral staircase at dusk",
    webhook="https://example.com/api/webhook",
    duration_seconds=5,
)
print(response.request_id, response.status)
```

SeeAPI sends terminal callback notifications. Verify webhook signatures before
trusting callbacks. The repository's webhook receiver is documented in the
[client README](../cli/README.md#webhook-endpoint).

Call `client.status(response.request_id)` to query a task with
`GET /v1/generations/{task_id}`. SeeAPI does not document task cancellation, so
`cancel` raises `CapabilityError`.

## API lifecycle and media inputs

- Submit: `POST /v1/generations` with `model`, `endpoint`, `provider`, and
  model-specific `input`.
- Poll: `GET /v1/generations/{task_id}` until the task is terminal.
- Authentication: `Authorization: Bearer <SEEAPI_API_KEY>`.
- Idempotency: `Idempotency-Key` is generated per submission or can be
  supplied with `idempotency_key`.
- Inputs: public HTTP(S) URLs only for reference media; local file paths and
  data URIs are rejected.
- Statuses: `succeeded` becomes `completed`; failed, canceled, refunded, and
  expired tasks are normalized to the shared response statuses.

See the official [create-generation](https://www.seeapi.com/docs/create-generation/)
and [get-task-detail](https://www.seeapi.com/docs/get-task-detail/) references
for API behavior and the model guides above for supported parameters.
