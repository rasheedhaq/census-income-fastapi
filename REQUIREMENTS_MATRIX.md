# Requirement matrix - resubmission for the 3 failed specs

Reviewer feedback from attempts 1 and 2 (screenshots kept privately, not
submitted). Attempt 2 accepted the CI workflow itself but found no CI run
evidence, no `example.png`/`live_post.png`, no live Render service, no
protected-branch evidence and `<LIVE_API_URL>` still in the README.
Status key: **Done** = implemented and verified locally; **User** = needs the
learner's GitHub/Render account and cannot be produced or faked locally.

| # | Spec (failed) | Reviewer requirement | Implementation | Evidence | Status |
| --- | --- | --- | --- | --- | --- |
| 1a | Git + CI | Workflow file under `.github/workflows/` (local `scripts/check.py` is not enough) | `.github/workflows/ci.yml` (GitHub Actions) | file | Done |
| 1b | Git + CI | Runs on push to main/master | `on: push/pull_request: branches: [main]` | file | Done |
| 1c | Git + CI | Same Python as development (3.13) | `setup-python` reads `.python-version` = 3.13 | file + run log | Done |
| 1d | Git + CI | pytest runs, >= 6 tests pass | `python -m pytest -v` (13 tests) | `evidence/validation.txt` | Done (local) |
| 1e | Git + CI | flake8 passes with no errors | `python -m flake8 --extend-exclude .venv` | `evidence/validation.txt` | Done (local) |
| 1f | Git + CI | Accessible GitHub repo URL or `continuous_integration.png` | local git repo on `main` with commits | repo URL, `screenshots/continuous_integration.png` | User: push + capture |
| 2a | Query live API | Script uses `requests` to POST to the deployed API | `live_post.py` (refuses localhost) | file | Done |
| 2b | Query live API | Prints inference result and HTTP status code | prints `Status code:` and `Result:` | file | Done |
| 2c | Query live API | Response comes from the deployed API, not local | `--url`/`LIVE_API_URL` = Render URL | `screenshots/live_post.png` | User: deploy + capture |
| 2d | Query live API | Screenshot of the API documentation | FastAPI `/docs` with the `/predict` example | `screenshots/example.png` | User: capture |
| 3a | CD deploy | Deploy to a cloud platform (Render, Heroku, ...) | `render.yaml` Render Blueprint web service | Render dashboard | User: create service |
| 3b | CD deploy | Deploy from protected main/master branch | `branch: main` + GitHub branch protection requiring CI | `screenshots/branch_protection.png` | User: enable protection + capture |
| 3c | CD deploy | Deploy only after pytest and flake8 pass | `autoDeployTrigger: checksPass` | Render settings | Done (config) |
| 3d | CD deploy | Automatic deployment enabled | `autoDeployTrigger: checksPass` (= "After CI Checks Pass") | `screenshots/continuous_deployment.png` | User: capture |
| 3e | CD deploy | No secrets in source, history, screenshots or YAML | no keys/hooks needed; `.gitignore` blocks env/keys | grep scan | Done |
| 3f | CD deploy | Browser GET on live root domain | `GET /` welcome message | `screenshots/live_get.png` | User: capture |
| 3g | CD deploy | README has the real live URL (no `<LIVE_API_URL>`) | README links | `README.md` | User: fill after deploy |
