# Requirement matrix - resubmission for the 3 failed specs

Submission route: **Azure DevOps + complete-repository ZIP (with `.git`)**.
Reviewer feedback from attempt 1 is kept privately and is not submitted.
Status key: **Done** = implemented and verified locally; **User** = needs the
learner's Azure DevOps/Azure account and cannot be produced or faked locally.

| # | Spec (failed) | Reviewer requirement | Implementation | Evidence | Status |
| --- | --- | --- | --- | --- | --- |
| 1a | Git + CI | Pipeline file in the repo (local `scripts/check.py` is not enough) | `azure-pipelines.yml` (Azure Pipelines) | file | Done |
| 1b | Git + CI | Runs on push to main/master | `trigger: main`, `pr: main` | file | Done |
| 1c | Git + CI | Same Python as development (3.13) | `UsePythonVersion@0` `versionSpec: 3.13` | file + run log | Done |
| 1d | Git + CI | pytest runs, >= 6 tests pass | `python -m pytest -v` (13 tests) | `evidence/validation.txt` | Done (local) |
| 1e | Git + CI | flake8 passes with no errors | `python -m flake8 --extend-exclude .venv` | `evidence/validation.txt` | Done (local) |
| 1f | Git + CI | Git history + passing CI evidence | git repo on `main`, `.git` included in ZIP | `screenshots/continuous_integration.png` | User: push to Azure Repos, run, capture |
| 2a | Query live API | Script uses `requests` to POST to the deployed API | `live_post.py` (refuses localhost) | file | Done |
| 2b | Query live API | Prints inference result and HTTP status code | prints `Status code:` and `Result:` | file | Done |
| 2c | Query live API | Response comes from the deployed API, not local | `--url`/`LIVE_API_URL` = App Service URL | `screenshots/live_post.png` | User: deploy + capture |
| 3a | CD deploy | Deploy to a cloud application platform | `AzureWebApp@1` to Azure App Service (Linux, Python 3.13) | Azure portal / pipeline | User: create web app + service connection |
| 3b | CD deploy | Deploy from protected main/master branch | CD condition `refs/heads/main`, not PRs; branch policy | repo policies | User: enable branch policy |
| 3c | CD deploy | Deploy only after pytest and flake8 pass | `dependsOn: CI` + `succeeded()` | file | Done (config) |
| 3d | CD deploy | Automatic deployment enabled | CD stage runs on every successful push to `main` | `screenshots/continuous_deployment.png` | User: capture |
| 3e | CD deploy | No secrets in source, history, screenshots or YAML | credentials only in service connection; `.gitignore` blocks env/keys | grep scan | Done |
| 3f | CD deploy | Browser GET on live root domain | `GET /` welcome message | `screenshots/live_get.png` | User: capture |
