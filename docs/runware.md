# Runware

The `runware` provider uses the [Runware Models API](https://runware.ai/docs/models-api/introduction) REST endpoint at `https://api.runware.ai/v1`.

## Credentials

Set `RUNWARE_API_KEY` or pass `api_key` when constructing a client. Requests use Bearer authentication. Keep the key in an environment variable or secret store, never in source code.

## Example models and workflows

| Model | Workflows |
| --- | --- |
| `runware:z-image@0` | `text-to-image` (`t2i`), `image-to-image` (`i2i`) |
| [`runware:z-image@turbo`](https://runware.ai/models/alibaba-z-image-turbo) | `text-to-image` (`t2i`), `image-to-image` (`i2i`) |
| [`krea:krea@2-turbo`](https://runware.ai/docs/models/krea-2-turbo) | `text-to-image` (`t2i`), `image-to-image` (`i2i`) |
| `sandai:magi@2` | `text-to-video` (`t2v`), `image-to-video` (`i2v`), reference-to-video (`r2v`) |

These are representative examples, not an exhaustive model list. Runware routes model identifiers through a shared API, so other supported Runware model IDs can be passed as `model`. Model-specific options are forwarded as keyword arguments; use the official [Z-Image](https://runware.ai/docs/models/alibaba-z-image) and [MAGI-2](https://runware.ai/docs/models/sandai-magi-2) references for supported fields and constraints.

## Synchronous generation

`submit` sends one task with `deliveryMethod="sync"`. Runware may return a `processing` response for work that exceeds its synchronous window; the adapter then polls `getResponse` until the task completes or `ClientConfig.poll_timeout` expires.

```python
from cli import Client

with Client("runware") as client:
    image = client.submit(
        model="runware:z-image@0",
        workflow="t2i",
        prompt="A red fox on a snowy alpine ridge at sunrise",
        width=1024,
        height=1024,
    )
    image.images[0].save("fox.png")

    video = client.submit(
        model="sandai:magi@2",
        workflow="t2v",
        prompt="A red kite circles above a rugged coastline",
        width=1920,
        height=1080,
        duration=4,
    )
    video.bytes[0]
```

For `i2i`, an `image` input is passed as `inputs.seedImage`; Krea 2 Turbo uses its documented `inputs.referenceImages` field instead. For `i2v`, the image is passed as the first entry in `inputs.frameImages`; a `video` input for `video-to-video` is passed as `inputs.referenceVideos`. Public URLs and data URIs pass through. Local files are converted to data URIs within the configured `data_uri_max_bytes` limit.

For MAGI-2 reference-to-video, pass local or public image inputs through `reference_images`; the adapter converts local files to data URIs and sends them in `inputs.referenceImages`. This is distinct from `i2v`, which uses `inputs.frameImages` to define a first frame.

```python
response = client.submit(
    model="sandai:magi@2",
    workflow="r2v",
    prompt="Use Image 1 as the character and Image 2 as the background in a cinematic shot",
    reference_images=["samples/char-natgeo.jpg", "samples/bg-sunset.jpg"],
    width=1920,
    height=1080,
    duration=5,
)
```

Other model-specific inputs can be passed through in Runware's documented form, for example `inputs={"referenceImages": ["https://example.com/ref.jpg"]}`. The adapter does not restrict accepted identifiers to the example models above.

## Asynchronous generation and webhooks

`submit_async` uses `deliveryMethod="async"` and sends the supplied webhook as `webhookURL`. It returns the accepted Runware task UUID and current status without waiting for generation to finish.

```python
response = client.submit_async(
    model="sandai:magi@2",
    workflow="t2v",
    prompt="A red kite circles above a rugged coastline",
    webhook="https://example.com/api/webhook?token=your-callback-token",
    width=1920,
    height=1080,
    duration=4,
)
print(response.request_id, response.status)
```

Runware posts the task result to the webhook URL. Its callback payload contains a `data` array on success or an `errors` array on failure. Use HTTPS and validate callback query parameters in your receiver. The repository's webhook receiver is documented in the [client README](../cli/README.md#webhook-endpoint).

Call `client.status(response.request_id)` to check a task using Runware's `getResponse` task. Runware does not document task cancellation, so `cancel` raises `CapabilityError`.

## API lifecycle

- Submit tasks: `POST /v1` with a JSON array containing one Runware task.
- Poll a task: `POST /v1` with `{"taskType": "getResponse", "taskUUID": "<task UUID>"}`.
- Authentication: `Authorization: Bearer <RUNWARE_API_KEY>`.
- Output URLs from `imageURL` and `videoURL` are exposed through `media_url`.
- Async notifications use the `webhookURL` task option.

See the official [API introduction](https://runware.ai/docs/models-api/introduction), [task polling](https://runware.ai/docs/models-api/task-polling), and [webhooks](https://runware.ai/docs/models-api/webhooks) documentation for current API details.
