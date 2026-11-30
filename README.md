# Deploying an ML Model to a Cloud Application Platform with FastAPI

Census income classifier (CI on GitHub Actions, CD on Render): a
`RandomForestClassifier` trained on the Census income data, evaluated on
categorical slices, tested with pytest, linted with flake8, served with
FastAPI, and **continuously deployed to Render after GitHub Actions CI passes**.

- GitHub repository: https://github.com/rasheedhaq/census-income-fastapi
- CI runs (GitHub Actions, workflow **CI**):
  https://github.com/rasheedhaq/census-income-fastapi/actions/workflows/ci.yml
- Live API (Render): https://census-income-fastapi-03fz.onrender.com
  - `GET https://census-income-fastapi-03fz.onrender.com/` - welcome message
  - `POST https://census-income-fastapi-03fz.onrender.com/predict` - model inference
- Interactive docs: https://census-income-fastapi-03fz.onrender.com/docs

## Quick start (local, Python 3.13)

```sh
python3.13 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -v          # 13 tests
python -m flake8 --extend-exclude .venv
python -m uvicorn main:app --host 127.0.0.1 --port 8000
python request.py --base-url http://127.0.0.1:8000   # local GET + POST
```

The trained artifacts in `model/` are committed; serving never retrains.

## Continuous integration (GitHub Actions)

`.github/workflows/ci.yml` (workflow name **CI**, job
`pytest and flake8 (Python 3.13)`) runs on every push and pull request to
`main`. It installs `requirements.txt` on the Python version in
`.python-version` (3.13, the development version), runs `python -m pytest -v`
and `python -m flake8`. Any failure fails the check.

## Continuous deployment (Render)

The Render web service `census-income-fastapi`, live at
https://census-income-fastapi-03fz.onrender.com, is connected to this
repository through Render's GitHub integration and deploys the protected
`main` branch with **Auto-Deploy** enabled: every merge into `main` is built
and deployed automatically. No secrets, API keys or deploy hooks are used or
stored anywhere.

Render's deploy history (`screenshots/continuous_deployment.png`) shows the
merges of pull requests #3 (`037afc3`) and #4 (`3029917`) into `main`
deployed automatically (trigger **Auto-Deploy**).

pytest and flake8 pass before anything is deployed. `main` is protected on
GitHub (Settings > Branches): a pull request is required before merging, the
status check `pytest and flake8 (Python 3.13)` must pass on an up-to-date
branch, the rule also applies to administrators, and force pushes and branch
deletion are blocked. Every change therefore reaches `main`, the only branch
Render deploys, through a pull request whose CI passed. The protection is
publicly verifiable without logging in:
https://api.github.com/repos/rasheedhaq/census-income-fastapi/branches/main
(`"protected": true`, required check `pytest and flake8 (Python 3.13)`).

`render.yaml` is the Render Blueprint (infrastructure as code) for this
service:

- `branch: main` - deploys only the protected `main` branch.
- `autoDeployTrigger: checksPass` - Render's "After CI Checks Pass"
  Auto-Deploy mode; with it, Render also waits for the CI check on the
  `main` commit itself before deploying.
- Build: `python -m pip install -r requirements.txt`; start:
  `python -m uvicorn main:app --host 0.0.0.0 --port $PORT`; health check `/`.
- Python 3.13 is selected by `.python-version`.

## Query the live API

`live_post.py` uses `requests` to POST a Census record to the **deployed**
API (it refuses localhost) and prints the HTTP status code and the model
inference result:

```sh
python live_post.py --url https://census-income-fastapi-03fz.onrender.com
# or:
export LIVE_API_URL=https://census-income-fastapi-03fz.onrender.com
python live_post.py
```

Output against the live service:

```text
POST https://census-income-fastapi-03fz.onrender.com/predict
Status code: 200
Result: {'prediction': '>50K'}
Model inference: >50K
```

A browser GET on https://census-income-fastapi-03fz.onrender.com/ returns
`{"message":"Welcome to the Census income prediction API."}`. The full live
transcript (GET `/`, `/docs`, POST for both classes and an invalid body
returning 422) is in `evidence/live_api.txt`.

The free Render instance sleeps when idle; the first request may take up to
a minute, so the script uses a 60 s timeout.

## Evidence screenshots

Stored in `screenshots/` (details in `screenshots/README.md`):

| File | Shows |
| --- | --- |
| `continuous_integration.png` | Successful GitHub Actions **CI** run on `main` (pytest + flake8) |
| `continuous_deployment.png` | Render deploy history: service linked to this repo's `main`; merges to `main` deployed automatically (trigger **Auto-Deploy**) |
| `branch_protection.png` | Protection on `main` (owner's `gh api` output): PR and the CI check required |
| `example.png` | Browser on the live API docs (`/docs`) with `GET /` and `POST /predict` |
| `live_get.png` | Browser GET on the live root URL (address bar and response) |
| `live_post.png` | `live_post.py` POST to the live API: status code and inference |

The rubric mapping is in `REQUIREMENTS_MATRIX.md`.

## Implementation details

All commands run from the project root with the Python 3.13 environment
active (`python`).

### Model and preprocessing artifacts

`python -m starter.train_model` loads `data/census.csv`, strips incidental
whitespace (`starter.ml.data.load_data`), makes a stratified 80/20 split
(`random_state=42`), fits the encoders on the training split only, trains a
`RandomForestClassifier`, prints held-out metrics, writes `slice_output.txt`,
and saves three joblib artifacts:

| File | Contents |
| --- | --- |
| `model/model.pkl` | Trained `RandomForestClassifier` |
| `model/encoder.pkl` | `OneHotEncoder` fitted on the training split's categorical features |
| `model/lb.pkl` | `LabelBinarizer` fitted on the training labels (`<=50K` → 0, `>50K` → 1) |

Held-out metrics (6,513 rows): precision 0.8009, recall 0.5874, F1 0.6777.
See `model_card.md` for details.

Loading procedure: `starter.ml.model.load_artifacts(model_dir)` returns
`(model, encoder, lb)` by calling `joblib.load` on the three files above.
`main.py` calls it once at import with the project-relative path
`Path(__file__).parent / "model"`; inference never retrains or refits.
Training is not required to run the API because the artifacts are submitted.

### Slice evaluation

```sh
python -m starter.slice_evaluation
```

Reloads the saved artifacts, rebuilds the same held-out split, and rewrites
`slice_output.txt` with precision, recall and F1 for every value of
`education`, `race` and `sex` in the held-out data (no retraining).

### API

Start: `python -m uvicorn main:app --host 127.0.0.1 --port 8000`

- `GET /` → `{"message": "Welcome to the Census income prediction API."}`
- `POST /predict` → body is one Census record using the original feature
  names, including hyphens (`education-num`, `marital-status`,
  `capital-gain`, `capital-loss`, `hours-per-week`, `native-country`).
  Response: `{"prediction": "<=50K"}` or `{"prediction": ">50K"}`.
  The request example and aliases are visible at `/docs` and in
  `evidence/openapi.json`.

### Real HTTP requests

With the server running, in a second terminal:

```sh
python request.py --base-url http://127.0.0.1:8000
```

It calls `GET /` and `POST /predict` (one high- and one low-income record),
prints status codes, bodies and predictions, uses a timeout (`--timeout`,
default 10 s), and exits nonzero on any connection error, non-200 status or
invalid prediction. Output is recorded in `evidence/http.txt`.

### Tests and evidence

- `tests/test_model.py`: model, preprocessing, metrics, slice and artifact tests.
- `tests/test_api.py`: GET `/`, POST cases for both classes using the real
  artifacts, and a validation (422) case.
- `python scripts/check.py` runs pytest and flake8; see `evidence/validation.txt`.
- `submission_files.txt` lists the artifacts and additional supporting files.
- `scripts/make_repo_zip.sh https://github.com/rasheedhaq/census-income-fastapi.git`
  builds a complete-repository ZIP (with `.git`) from a fresh clone and
  verifies it.
