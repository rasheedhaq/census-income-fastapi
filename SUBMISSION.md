# Submission contract (resubmission, attempt 2)

Primary route: **GitHub repository URL** (CI/CD must be visible to the
reviewer). The ZIP built by `scripts/package_submission.py` is a backup copy
with the same files.

## Required layout

| Path | Content |
| --- | --- |
| `README.md`, `ENVIRONMENT.md`, `SUBMISSION.md`, `REQUIREMENTS_MATRIX.md` | Setup, CI/CD, live API usage, rubric mapping |
| `requirements.txt`, `setup.py`, `pyproject.toml`, `.python-version` | Dependencies, packaging, Python 3.13 pin |
| `.github/workflows/ci.yml` | GitHub Actions CI: pytest + flake8 on push/PR to `main` |
| `render.yaml` | Render Blueprint: auto-deploy `main` after CI checks pass |
| `main.py`, `starter/**/*.py` | FastAPI app, training, preprocessing, model code |
| `tests/**/*.py` | Model and API tests (13) |
| `request.py` | Local HTTP GET/POST script (`requests`) |
| `live_post.py` | POST to the **live** API, prints status code and result |
| `data/census.csv`, `model/*.pkl` | Data and trained artifacts (no retraining to serve) |
| `model_card.md`, `slice_output.txt` | Model card and slice metrics |
| `evidence/*` | Local validation, HTTP and OpenAPI evidence |
| `screenshots/*.png` | `continuous_integration`, `continuous_deployment`, `live_get`, `live_post` |
| `scripts/check.py`, `scripts/package_submission.py`, `submission_files.txt` | Local gate and ZIP packager |

## Before submitting

1. `python scripts/check.py` exits 0 locally.
2. The latest **CI** run on `main` in GitHub Actions is green.
3. Render shows Auto-Deploy "After CI Checks Pass" and a live deploy.
4. `python live_post.py --url <LIVE_API_URL>` prints `Status code: 200`.
5. All four screenshots are in `screenshots/` and committed.
6. `README.md` contains the real repository and live URLs.
7. No secrets anywhere (code, history, YAML, screenshots).

Build the backup ZIP (refuses to overwrite; adds screenshots that exist):

```sh
python scripts/package_submission.py ../submission_attempt2.zip
```
