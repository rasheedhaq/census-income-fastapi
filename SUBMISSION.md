# Submission contract (resubmission, attempt 3)

Primary route: **GitHub repository URL**
https://github.com/rasheedhaq/census-income-fastapi (public; CI/CD visible to
the reviewer). Live API: https://census-income-fastapi-03fz.onrender.com.
The ZIP built by `scripts/make_repo_zip.sh` from a fresh clone (includes
`.git`) is a copy of the same repository.

## Required layout

| Path | Content |
| --- | --- |
| `README.md`, `ENVIRONMENT.md`, `SUBMISSION.md`, `REQUIREMENTS_MATRIX.md` | Setup, CI/CD, live API usage, rubric mapping |
| `requirements.txt`, `setup.py`, `pyproject.toml`, `.python-version` | Dependencies, packaging, Python 3.13 pin |
| `.github/workflows/ci.yml` | GitHub Actions CI: pytest + flake8 on push/PR to `main` |
| `render.yaml` | Render Blueprint of the web service (`branch: main`, `autoDeployTrigger: checksPass`) |
| `main.py`, `starter/**/*.py` | FastAPI app, training, preprocessing, model code |
| `tests/**/*.py` | Model and API tests (13) |
| `request.py` | Local HTTP GET/POST script (`requests`) |
| `live_post.py` | POST to the **live** API, prints status code and result |
| `data/census.csv`, `model/*.pkl` | Data and trained artifacts (no retraining to serve) |
| `model_card.md`, `slice_output.txt` | Model card and slice metrics |
| `evidence/*` | Local validation, local HTTP, live API transcript and OpenAPI evidence |
| `screenshots/*.png` | `continuous_integration`, `continuous_deployment`, `live_get`, `live_post`, `example`, `branch_protection` |
| `scripts/check.py`, `scripts/make_repo_zip.sh`, `submission_files.txt` | Local gate and fresh-clone ZIP builder |

## Before submitting

1. `python scripts/check.py` exits 0 locally.
2. The latest **CI** run on `main` in GitHub Actions is green.
3. Render's Deploys page shows the latest `main` merge deployed by
   Auto-Deploy and Live.
4. `python live_post.py --url https://census-income-fastapi-03fz.onrender.com`
   prints `Status code: 200`.
5. All screenshots listed in `screenshots/README.md` are committed.
6. `README.md` contains the real repository and live URLs.
7. No secrets anywhere (code, history, YAML, screenshots).

Build the backup ZIP (fresh clone with `.git`; refuses to overwrite and
fails if a required screenshot is missing):

```sh
scripts/make_repo_zip.sh https://github.com/rasheedhaq/census-income-fastapi.git
```
