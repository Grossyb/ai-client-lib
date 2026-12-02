# SeeAPI Smoke Tests

The standalone runner exercises a single generation through the unified client.
Set `SEEAPI_API_KEY` in the environment first. Media references must be public
HTTP(S) URLs; local file paths and data URIs are not accepted by SeeAPI.

Text-to-image:

```bash
source venv/bin/activate
export SEEAPI_API_KEY=...
python -m test.seeapi --model z-image-turbo --workflow t2i \
  --prompt "A red fox on a snowy alpine ridge at sunrise" \
  --kwargs '{"aspect_ratio":"16:9"}' \
  --output /tmp/seeapi-z-image-turbo-t2i.png
```

Flux 3 Klein image edit:

```bash
python -m test.seeapi --model flux-3-klein --workflow i2i \
  --image https://example.com/input.png \
  --prompt "Change the teapot to matte blue while preserving its shape" \
  --kwargs '{"width":1024,"height":1024}' \
  --output /tmp/seeapi-flux-3-klein-i2i.png
```

Wan 3.0 text-to-video:

```bash
python -m test.seeapi --model wan-3-0 --workflow t2v \
  --prompt "A red kite circles above a rugged coastline" \
  --kwargs '{"duration_seconds":5,"resolution":"720p"}' \
  --output /tmp/seeapi-wan-3-0-t2v.mp4
```

MAGI-2 reference-to-video:

```bash
python -m test.seeapi --model magi-2 --workflow r2v \
  --image https://example.com/character.png \
  --prompt "Use the reference image as a character walking through a garden" \
  --kwargs '{"duration_seconds":5,"resolution":"1080p"}' \
  --output /tmp/seeapi-magi-2-r2v.mp4
```

Append `--webhook https://example.com/api/webhook` to return after task
acceptance instead of polling. Generation calls are billable; check the
selected model's current pricing before running the standalone tests.

## Offline adapter tests

Request serialization, status polling, asynchronous callback submission,
reference mapping, and unsupported local media are covered without live API
requests:

```bash
source venv/bin/activate
pytest test/test_seeapi_adapter.py
```
