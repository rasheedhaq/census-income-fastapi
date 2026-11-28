# Deploying an ML Model to a Cloud Application Platform with FastAPI

Repository platform: Azure DevOps
Repository URL: https://dev.azure.com/<organization>/<project>/_git/<repository>
This repository is private. The submitted complete-repository ZIP contains the .git directory with the full commit history.

Census income classifier (CI/CD on Azure Pipelines, hosted on Azure App
Service): a `RandomForestClassifier` trained on the Census income data,
evaluated on categorical slices, tested with pytest, linted with flake8,
served with FastAPI, and **continuously deployed to Azure App Service after
the Azure Pipelines CI stage passes**.

- Live API (Azure App Service): `<LIVE_API_URL>`  <!-- e.g. https://census-income-fastapi.azurewebsites.net -->
- Interactive docs: `<LIVE_API_URL>/docs`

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

## Continuous integration (Azure Pipelines)

`azure-pipelines.yml`, stage **CI** (job `pytest and flake8`), runs on every
push to `main` and every pull request into `main`. On `ubuntu-latest` it
selects Python 3.13 (the development version, `UsePythonVersion@0`),
installs `requirements.txt`, runs `python -m pytest -v` and
`python -m flake8 --extend-exclude .venv`. Any failure fails the run. The
tested code plus the trained model (`model/*.pkl`) is published as the
pipeline artifact `app`.

## Continuous deployment (Azure App Service)

Stage **CD** of `azure-pipelines.yml` deploys automatically:

- `dependsOn: CI` + `succeeded()` - deploys only when pytest and flake8 pass.
- Only for pushes to `refs/heads/main` (never for pull requests).
- `AzureWebApp@1` deploys the `app` artifact to the Linux web app
  `census-income-fastapi` (runtime `PYTHON|3.13`), start command
  `python -m uvicorn main:app --host 0.0.0.0 --port 8000`,
  `SCM_DO_BUILD_DURING_DEPLOYMENT=true` so App Service installs
  `requirements.txt`.
- Azure credentials live only in the Azure DevOps service connection
  `census-fastapi-azure`; no secrets, keys or PATs are in the repository.

Branch policy on `main` (Repos > Branches > Policies): require a pull request
and add a build validation policy for this pipeline.

## Query the live API

`live_post.py` uses `requests` to POST a Census record to the **deployed**
API (it refuses localhost) and prints the HTTP status code and the model
inference result:

```sh
python live_post.py --url <LIVE_API_URL>
# or: LIVE_API_URL=<LIVE_API_URL> python live_post.py
```

Expected output:

```text
POST <LIVE_API_URL>/predict
Status code: 200
Result: {'prediction': '>50K'}
Model inference: >50K
```

A cold App Service instance may take up to a minute to answer the first
request, so the script uses a 60 s timeout.

## Evidence screenshots

Stored in `screenshots/` (see `screenshots/README.md`):
`continuous_integration.png`, `continuous_deployment.png`, `live_get.png`,
`live_post.png`. The rubric mapping is in `REQUIREMENTS_MATRIX.md`.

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
- `scripts/make_repo_zip.sh <azure-repos-url>` builds the complete-repository
  submission ZIP (with `.git`) from a fresh clone and verifies it.
