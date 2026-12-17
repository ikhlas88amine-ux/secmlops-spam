# SecMLOps — Part 3: ML validation and Docker containerization

This is a **delta package based on the repository's `main` branch only**. It does not include or copy files from `feature/docker`.

## Files to add or replace on `main`

### Replace existing files
- `src/prepare.py`
- `src/train.py`
- `src/evaluate.py`
- `src/api.py`

### Add new files
- `dvc.yaml`
- `params.yaml`
- `requirements-runtime.txt`
- `Dockerfile`
- `.dockerignore`
- `artifacts/.gitignore`
- `.github/workflows/ml-validation-docker.yml`

### Dependency handling
Do not modify the existing `requirements.txt`: DVC is a pipeline/development tool, not an API runtime dependency. Install it separately with `pip install "dvc==3.59.2"`. The production image uses `requirements-runtime.txt`, so DVC and test/development packages are not installed inside the container.

## Important compatibility decision

The existing tracked files `models/model.joblib`, `data/raw.csv`, `data/test.csv`, and `reports/metrics.json` are deliberately left untouched. Existing tests and the local API continue to use `models/model.joblib` by default. The DVC workflow writes its independently reproducible artifacts under `artifacts/`; the Docker image receives `artifacts/model.joblib` and sets `MODEL_PATH=/app/artifacts/model.joblib`.

This avoids making the DVC stages overwrite Git-tracked artifacts on `main`, and avoids breaking tests already introduced by `feature/ci` that load `models/model.joblib`.

## Local execution (PowerShell)

```powershell
# From the repository root after applying the files
python -m pip install -r requirements.txt
python -m pip install "dvc==3.59.2"

dvc repro

# Build only after the DVC Quality Gate has passed
docker build -t secmlops-spam:local .
docker run --rm -p 8000:8000 secmlops-spam:local
```

Then test `GET http://localhost:8000/health`, `POST http://localhost:8000/predict`, and `http://localhost:8000/docs`.

## DVC remote

No remote URL or credential is assumed. The GitHub workflow can reproduce the pipeline from the dataset committed in `data/SMSSpamCollection` and therefore does not require a DVC remote for this demo. If the team later wants to share DVC cache/artifacts between machines, configure an approved shared remote and store credentials in GitHub Secrets; do not commit credentials.

## Gates

- ML gate: spam-class F1 must be at least `ml.min_f1` in `params.yaml` (0.85, the threshold proposed in the existing `data/README.md`). Evaluation writes `artifacts/metrics.json` and exits non-zero on failure; therefore `dvc repro` fails.
- Docker gate: the Docker job depends on successful ML validation, downloads that exact model artifact, builds the image, smoke-tests the API, and runs Trivy.
- Trivy: this initial demonstration blocks CRITICAL vulnerabilities and ignores unfixed findings. Revisit the severity threshold with the security-team owner before a production release.

The workflow builds and scans the image but deliberately does not push to a registry or deploy to Kubernetes. Those steps belong to the Registry/CD/Kubernetes owner (project part 4).
