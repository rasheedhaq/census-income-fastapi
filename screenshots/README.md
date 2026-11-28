# Evidence screenshots (to be captured by the learner)

These must come from the real GitHub repository and the real Render
deployment. None of them are faked or generated locally.

| File | What it must show |
| --- | --- |
| `continuous_integration.png` | GitHub Actions "CI" run on `main` with pytest (13 passed) and flake8 green |
| `continuous_deployment.png` | Render service Settings showing Auto-Deploy "After CI Checks Pass" on branch `main` (or Events showing a successful deploy) |
| `live_get.png` | Browser on the live root URL `https://<service>.onrender.com/` showing the welcome message |
| `live_post.png` | Terminal running `python live_post.py --url https://<service>.onrender.com` showing status code 200 and the prediction |

Do not include any URL that contains a deploy hook key or token.
