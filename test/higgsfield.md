# Higgsfield Smoke Tests

Run the full documented model/workflow matrix with `HIGGSFIELD_API_KEY` set to `KEY_ID:KEY_SECRET`:

```bash
source venv/bin/activate
export HIGGSFIELD_API_KEY=...
python -m test.higgsfield --all
```

The runner varies each prompt, uses `samples/char-natgeo.jpg` for Qwen image editing and reference-to-video, and saves completed outputs under `tmp/`. It tests Soul-v2 `t2i`, Qwen Image 3 `i2i`, and Wan 3.0 and Magi-2 `t2v`/`r2v`. Wan requests use five seconds at 720p. Magi-2 only accepts 1080p and a minimum duration of four seconds, so its five-second cases use 1080p.

`--webhook URL` can be used for a single asynchronous submission. The callback must be publicly reachable over HTTPS. Async submission and webhook argument handling are covered by offline adapter tests; no live callback was used in this run.

## Live Run Results

Live run: 2026-12-01. Four of six requests completed and their media was saved. Both Magi-2 endpoints returned `403 model_unavailable` for this account, before a request was queued.

| Model | Workflow | Result | Request ID | Saved output |
| --- | --- | --- | --- | --- |
| `soul-v2` | `t2i` | Completed | `01a23158-b3ec-72ea-af6e-385ebed80e04` | [PNG](../tmp/higgsfield-soul-v2-t2i.png) |
| `qwen-image-3` | `i2i` | Completed | `01a23159-33b7-7a46-830e-bb3143ac8d8a` | [PNG](../tmp/higgsfield-qwen-image-3-i2i.png) |
| `wan-3.0` | `t2v` | Completed | `01a23159-f24d-7315-ae7a-efdaf8954b14` | [MP4](../tmp/higgsfield-wan-3-0-t2v.mp4) |
| `wan-3.0` | `r2v` | Completed | `01a2315e-14d4-734a-a7d8-87e34d37cf41` | [MP4](../tmp/higgsfield-wan-3-0-r2v.mp4) |
| `magi-2` | `t2v` | Unavailable: `403 model_unavailable` | Not queued | No output |
| `magi-2` | `r2v` | Unavailable: `403 model_unavailable` | Not queued | No output |

The concise run report is also saved at [`tmp/higgsfield-results.md`](../tmp/higgsfield-results.md).