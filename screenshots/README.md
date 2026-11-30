# Evidence screenshots

Captured from the real GitHub repository
(https://github.com/rasheedhaq/census-income-fastapi) and the real Render
deployment (https://census-income-fastapi-03fz.onrender.com). None of them
are faked or generated locally.

| File | What it shows |
| --- | --- |
| `continuous_integration.png` | GitHub Actions "CI" run on `main`: job `pytest and flake8 (Python 3.13)` succeeded (13 tests passed, flake8 clean) |
| `continuous_deployment.png` | Render service `census-income-fastapi` linked to `rasheedhaq/census-income-fastapi` branch `main`, Auto-Deploy "After CI Checks Pass", and a successful deploy of the latest `main` commit |
| `live_get.png` | Browser whose address bar shows the live root URL https://census-income-fastapi-03fz.onrender.com and the GET response `{"message":"Welcome to the Census income prediction API."}` |
| `live_post.png` | Terminal running `python live_post.py --url https://census-income-fastapi-03fz.onrender.com` (Python 3.13.16): status code 200, result `{'prediction': '>50K'}` |
| `example.png` | Browser on the live API docs https://census-income-fastapi-03fz.onrender.com/docs: `GET /` and `POST /predict` (expanded, with the example request body and the `200` response example) |
| `branch_protection.png` | (Supporting) Terminal authenticated as the repository owner `rasheedhaq` running `gh api repos/rasheedhaq/census-income-fastapi/branches/main/protection`: required status check `pytest and flake8 (Python 3.13)` (strict), pull request required, admins enforced, force pushes and deletions disabled |

`continuous_integration.png` was captured from the public GitHub Actions run
page with a headless Chromium. `example.png`, `live_get.png`, `live_post.png`
and `branch_protection.png` are screen grabs of a real Chromium window or
xterm running on the development VM's virtual display (Xvfb), unedited.
Branch protection can also be checked without logging in at
https://api.github.com/repos/rasheedhaq/census-income-fastapi/branches/main
(`"protected": true`).

No screenshot contains a token, key, cookie or deploy-hook URL.
