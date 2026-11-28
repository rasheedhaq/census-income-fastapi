# Submission contract (resubmission, attempt 2)

Route: **Azure DevOps (private Azure Repos) + complete-repository ZIP**
uploaded with "Zip File". The ZIP is made from a fresh clone and **includes
`.git`**. Do not use "Select GitHub repo" and do not submit a source-only ZIP.

## Required layout

| Path | Content |
| --- | --- |
| `README.md`, `ENVIRONMENT.md`, `SUBMISSION.md`, `REQUIREMENTS_MATRIX.md` | Repository info, setup, CI/CD, live API usage, rubric mapping |
| `requirements.txt`, `setup.py`, `pyproject.toml`, `.python-version` | Dependencies, packaging, Python 3.13 pin |
| `azure-pipelines.yml` | CI (pytest + flake8, Python 3.13) and CD (Azure App Service after CI passes) |
| `main.py`, `starter/**/*.py` | FastAPI app, training, preprocessing, model code |
| `tests/**/*.py` | Model and API tests (13) |
| `request.py` | Local HTTP GET/POST script (`requests`) |
| `live_post.py` | POST to the **live** API, prints status code and result |
| `data/census.csv`, `model/*.pkl` | Data and trained artifacts (no retraining to serve) |
| `model_card.md`, `slice_output.txt` | Model card and slice metrics |
| `evidence/*` | Local validation, HTTP and OpenAPI evidence |
| `screenshots/*.png` | `continuous_integration`, `continuous_deployment`, `live_get`, `live_post` |
| `scripts/check.py`, `scripts/make_repo_zip.sh` | Local gate and complete-repository ZIP builder |

## Before submitting

1. `python scripts/check.py` exits 0 locally.
2. Code is pushed to Azure Repos `main`; the latest pipeline run is green
   (CI and CD stages).
3. `python live_post.py --url <LIVE_API_URL>` prints `Status code: 200`.
4. All four screenshots are in `screenshots/`, committed and pushed.
5. `README.md` contains the real Azure Repos URL and live URL.
6. No secrets anywhere (code, history, YAML, screenshots, `.git/config`).

## Build the ZIP (fresh clone, includes `.git`)

```sh
scripts/make_repo_zip.sh https://dev.azure.com/<org>/<project>/_git/<repo>
```

It clones into `../fastapi-ml-model-submission`, verifies a clean tree,
`git fsck --full`, required files and no credentials in `.git/config`, then
creates `../fastapi-ml-model-submission.zip` and checks `unzip -t` and the
`/.git/HEAD` entry. Upload that ZIP with "Zip File".
