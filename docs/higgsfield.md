# Higgsfield

The `higgsfield` provider uses the [Higgsfield API](https://docs.higgsfield.ai/docs), with model-specific generation endpoints at `https://api.higgsfield.ai`.

## Credentials

Set `HIGGSFIELD_API_KEY` or pass `api_key` when constructing a client. The value must contain the Higgsfield key ID and secret in the documented `KEY_ID:KEY_SECRET` format. Requests use `Authorization: Key KEY_ID:KEY_SECRET` authentication. Keep the credential in an environment variable or secret store.

## Supported models and workflows

| Model | Workflows |
| --- | --- |
| `higgsfield-ai/soul/v2/standard` | `text-to-image` (`t2i`) |
| `alibaba/qwen-image-3/edit` | `image-to-image` (`i2i`) |
| `alibaba/wan-3.0/text-to-video` | `text-to-video` (`t2v`) |
| `alibaba/wan-3.0/reference-to-video` | reference-to-video (`r2v`) |
| `sand/magi-2/text-to-video` | `text-to-video` (`t2v`) |
| `sand/magi-2/reference-to-video` | reference-to-video (`r2v`) |

Pass the full endpoint identifier as `model`; the adapter forwards it as the request path. Other model-specific input options pass through as keyword arguments. Wan 3.0 supports 480p, 720p, and 1080p output. Magi-2 currently supports 1080p only and durations from four seconds, so the five-second Magi-2 smoke tests use 1080p.

## Synchronous generation

`submit` sends the request, then polls the request status endpoint until completion or failure. Completed image and video URLs are exposed as `media_url`; `.images` and `.bytes` download the output.

```python
from cli import Client

with Client("higgsfield") as client:
    response = client.submit(
        model="higgsfield-ai/soul/v2/standard",
        workflow="t2i",
        prompt="A red fox on a snowy alpine ridge at sunrise",
        resolution="720p",
        aspect_ratio="16:9",
    )
    response.images[0].save("fox.png")
```

For `i2i` and `r2v`, pass a local file or public URL as `image`. Local files are uploaded to Higgsfield using its presigned upload flow; the provider receives the resulting public URL in `image_urls`.

```python
response = client.submit(
    model="alibaba/wan-3.0/reference-to-video",
    workflow="r2v",
    prompt="A slow cinematic push toward the distant coastline",
    image="samples/char-natgeo.jpg",
    duration=5,
    resolution="720p",
)
response.bytes[0]  # MP4 file bytes
```

## Asynchronous generation and webhooks

`submit_async` adds the callback URL as Higgsfield's `hf_webhook` query parameter and returns the queued response immediately:

```python
response = client.submit_async(
    model="sand/magi-2/text-to-video",
    workflow="t2v",
    prompt="A cinematic scene at sunset",
    webhook="https://example.com/api/webhook",
    duration=5,
    resolution="1080p",
)
print(response.request_id, response.status)
```

Higgsfield sends a terminal result envelope to a publicly reachable HTTPS callback. Deliveries are signed using Standard Webhooks; verify signatures before trusting webhook contents. The adapter also supports `status(request_id)` and `cancel(request_id)`.

## API lifecycle

- Local input upload URL: `POST /files/generate-upload-url`; the returned presigned URL receives the file bytes with `PUT` and no Higgsfield credentials.
- Submit: `POST /{model-endpoint}` with model-specific JSON and an `Idempotency-Key`.
- Async callback: `hf_webhook` query parameter on the submit URL.
- Status: `GET /requests/{request_id}/status`.
- Cancel: `POST /requests/{request_id}/cancel` while the request is still queued.

The standalone smoke-test matrix and saved live outputs are tracked in [test/higgsfield.md](../test/higgsfield.md). See the [official API documentation](https://docs.higgsfield.ai/docs) for current request schemas and limits.