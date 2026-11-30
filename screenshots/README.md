# Evidence screenshots (to be captured by the learner)

These must come from the real GitHub repository and the real Render
deployment. None of them are faked or generated locally.

| File | What it must show |
| --- | --- |
| `continuous_integration.png` | GitHub Actions "CI" run on `main` with pytest (13 passed) and flake8 green |
| `continuous_deployment.png` | Render service Settings showing Auto-Deploy "After CI Checks Pass" on branch `main`, plus Events showing a successful deploy of the latest `main` commit |
| `live_get.png` | Browser on the live root URL `https://<service>.onrender.com/` showing the welcome message |
| `live_post.png` | Terminal running `python live_post.py --url https://<service>.onrender.com` showing status code 200 and the prediction |
| `example.png` | Browser on the live API docs `https://<service>.onrender.com/docs`, `POST /predict` expanded with the example request body |
| `branch_protection.png` | (Supporting) GitHub Settings > Branches rule for `main`: pull request required and status check `pytest and flake8 (Python 3.13)` required |

Do not include any URL that contains a deploy hook key or token.
