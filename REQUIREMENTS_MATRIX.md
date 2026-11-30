# Requirement matrix - resubmission for the 3 failed specs

Reviewer feedback from attempts 1 and 2 (screenshots kept privately, not
submitted). Attempt 2 accepted the CI workflow itself but found no CI run
evidence, no `example.png`/`live_post.png`, no live Render service, no
protected-branch evidence and a live-URL placeholder still in the README.

- Repository: https://github.com/rasheedhaq/census-income-fastapi
- CI run on `main`:
  https://github.com/rasheedhaq/census-income-fastapi/actions/runs/46394609731
- Live API: https://census-income-fastapi-03fz.onrender.com

Status key: **Done** = implemented and verified (locally, on GitHub, on the
Render dashboard or on the live API).

| # | Spec (failed) | Reviewer requirement | Implementation | Evidence | Status |
| --- | --- | --- | --- | --- | --- |
| 1a | Git + CI | Workflow file under `.github/workflows/` (local `scripts/check.py` is not enough) | `.github/workflows/ci.yml` (GitHub Actions) | file | Done |
| 1b | Git + CI | Runs on push to main/master | `on: push/pull_request: branches: [main]` | file | Done |
| 1c | Git + CI | Same Python as development (3.13) | `setup-python` reads `.python-version` = 3.13 | file + run log | Done |
| 1d | Git + CI | pytest runs, >= 6 tests pass | `python -m pytest -v` (13 tests) | CI run log (13 passed), `evidence/validation.txt` | Done |
| 1e | Git + CI | flake8 passes with no errors | `python -m flake8 --extend-exclude .venv` | CI run log, `evidence/validation.txt` | Done |
| 1f | Git + CI | Accessible GitHub repo URL or `continuous_integration.png` | public repo `rasheedhaq/census-income-fastapi`, CI green on `main` | repo URL, CI run URL, `screenshots/continuous_integration.png` | Done |
| 2a | Query live API | Script uses `requests` to POST to the deployed API | `live_post.py` (refuses localhost) | file | Done |
| 2b | Query live API | Prints inference result and HTTP status code | prints `Status code:` and `Result:` | file | Done |
| 2c | Query live API | Response comes from the deployed API, not local | `--url` = https://census-income-fastapi-03fz.onrender.com: status 200, `>50K` | `evidence/live_api.txt`, `screenshots/live_post.png` | Done |
| 2d | Query live API | Screenshot of the API documentation | browser on the live https://census-income-fastapi-03fz.onrender.com/docs with `GET /` and `POST /predict` (example body) | `screenshots/example.png` | Done |
| 3a | CD deploy | Deploy to a cloud platform (Render, Heroku, ...) | Render web service `census-income-fastapi` connected to this repository (Render GitHub integration); Blueprint definition in `render.yaml` | https://census-income-fastapi-03fz.onrender.com | Done |
| 3b | CD deploy | Deploy from protected main/master branch | `branch: main`; `main` protected: PR required, required check `pytest and flake8 (Python 3.13)`, up to date, admins included | public API https://api.github.com/repos/rasheedhaq/census-income-fastapi/branches/main (`protected: true`), `screenshots/branch_protection.png` | Done |
| 3c | CD deploy | Deploy only after pytest and flake8 pass | Render deploys only `main`, and `main` accepts changes only through pull requests whose required check `pytest and flake8 (Python 3.13)` passed on an up-to-date branch (3b), so every deployed commit passed pytest and flake8 first; `render.yaml` also declares `autoDeployTrigger: checksPass` | branch protection (3b), `screenshots/branch_protection.png`, `render.yaml` | Done |
| 3d | CD deploy | Automatic deployment enabled | Auto-Deploy of branch `main` enabled on the Render service | `screenshots/continuous_deployment.png` (merges `037afc3` and `3029917` deployed by Auto-Deploy) | Done |
| 3e | CD deploy | No secrets in source, history, screenshots or YAML | no keys/hooks needed; `.gitignore` blocks env/keys | grep scan | Done |
| 3f | CD deploy | Browser GET on live root domain | `GET /` returns the welcome message (status 200) | `evidence/live_api.txt`, `screenshots/live_get.png` | Done |
| 3g | CD deploy | README has the real live URL (no placeholder) | README links to the repo, CI, live API and `/docs` | `README.md` | Done |
