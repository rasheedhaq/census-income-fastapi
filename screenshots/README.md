# Evidence screenshots

Captured from the real GitHub repository
(https://github.com/rasheedhaq/census-income-fastapi) and the real Render
deployment (https://census-income-fastapi-03fz.onrender.com). None of them
are faked or generated locally.

| File | What it shows |
| --- | --- |
| `continuous_integration.png` | GitHub Actions "CI" run on `main`: job `pytest and flake8 (Python 3.13)` succeeded (13 tests passed, flake8 clean) |
| `continuous_deployment.png` | Render service `census-income-fastapi` linked to `rasheedhaq/census-income-fastapi` branch `main`, Auto-Deploy "After CI Checks Pass", and a successful deploy of the latest `main` commit |
| `live_get.png` | Browser on the live root URL https://census-income-fastapi-03fz.onrender.com/ showing the welcome message |
| `live_post.png` | Terminal running `python live_post.py --url https://census-income-fastapi-03fz.onrender.com` showing status code 200 and the prediction |
| `example.png` | Live API docs https://census-income-fastapi-03fz.onrender.com/docs with `GET /` and `POST /predict` (expanded, example request body) |
| `branch_protection.png` | (Supporting) GitHub Settings > Branches rule for `main`: pull request required and status check `pytest and flake8 (Python 3.13)` required |

No screenshot contains a token, key, cookie or deploy-hook URL.
