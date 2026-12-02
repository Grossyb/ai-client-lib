# Runware Smoke Tests

The standalone runner supports individual calls or the documented model/workflow matrix. The full run sends five generations: Z-Image `t2i` and `i2i`, plus MAGI-2 `t2v`, `i2v`, and `r2v`. Video requests use 1920 × 1080; the `r2v` case uses five seconds and `samples/char-natgeo.jpg` plus `samples/bg-sunset.jpg`. Synchronous outputs are saved under `/tmp/`.

```bash
source venv/bin/activate
export RUNWARE_API_KEY=...
python -m test.runware --all
```

For a single request:

```bash
python -m test.runware --model runware:z-image@0 --workflow t2i \
  --prompt "A red fox on a snowy alpine ridge at sunrise" --output /tmp/runware-fox.png \
  --kwargs '{"width":1024,"height":1024}'
```

For Z-Image-Turbo image-to-image:

```bash
python -m test.runware --model 'runware:z-image@turbo' --workflow i2i \
  --image samples/char-natgeo.jpg --prompt "Enhance this portrait with soft golden-hour light" \
  --output /tmp/runware-z-image-turbo-i2i.png --kwargs '{"width":720,"height":1280}'
```

For Krea 2 Turbo image-to-image:

```bash
python -m test.runware --model 'krea:krea@2-turbo' --workflow i2i \
  --image samples/char-natgeo.jpg --prompt "Enhance this portrait with soft golden-hour light" \
  --output /tmp/runware-krea-2-turbo-i2i.png --kwargs '{"width":720,"height":1280}'
```

For MAGI-2 reference-to-video:

```bash
python -m test.runware --model sandai:magi@2 --workflow r2v \
  --prompt "Use Image 1 as the character and Image 2 as the background in a cinematic five-second shot" \
  --kwargs '{"width":1920,"height":1080,"duration":5,"reference_images":["samples/char-natgeo.jpg","samples/bg-sunset.jpg"]}' \
  --output /tmp/runware-magi-2-r2v.mp4
```

An optional `--webhook URL` exercises `submit_async` for a single request. Generation calls are billable; select individual workflows and confirm model pricing before running the standalone tests.

## Offline adapter tests

The provider's request payloads, response normalization, async webhook submission, polling, error handling, and input mapping are exercised without live API requests by:

```bash
source venv/bin/activate
pytest test/test_runware_adapter.py
```
