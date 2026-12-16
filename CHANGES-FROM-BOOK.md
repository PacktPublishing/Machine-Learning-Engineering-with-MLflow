# Changes from the book (stable branch)

The book was written against MLflow 1.18 and Python 3.7/3.8, with most dependencies
left unpinned. Those unpinned dependencies have since moved on, and a fresh install of
the original code no longer runs. This branch keeps the book's code and commands
working by moving to the last MLflow 1.x release and pinning everything around it.

| | Book | This branch |
|---|---|---|
| MLflow | 1.18.0 | 1.30.1 |
| Python | 3.7 / 3.8 | 3.10 |
| Dependencies | mostly unpinned | fully pinned (`requirements.txt` locks) |

MLflow 1.30.1 keeps the MLflow APIs and command-line options that the book's code in
this repository uses, so commands should work as printed.

## How dependencies are pinned

Each project folder has two files:

- `requirements.in`: the handful of direct dependencies, edited by hand.
- `requirements.txt`: the full lock generated from it. Install this one.

To regenerate a lock (only needed if you change `requirements.in`):

```bash
uv pip compile --universal --python-version 3.10 --exclude-newer 2023-04-10 --no-header requirements.in -o requirements.txt
```

`--exclude-newer 2023-04-10` resolves packages as they were shortly after MLflow 1.30.1
was released, which is what keeps the set mutually compatible.

## Chapter 1

| File | Change | Why |
|---|---|---|
| `Dockerfile` | Base image pinned to `jupyter/scipy-notebook:python-3.10.11`; installs from `requirements.txt` | `pip install sklearn` no longer installs scikit-learn, and unpinned `mlflow` pulled an incompatible release |
| `stockpred/Dockerfile` | Base image pinned to `continuumio/miniconda3:23.3.1-0`; installs from `requirements.txt` | The original had a missing line continuation and an unquoted `>=`, so the image did not build |
| `stockpred/train.py` | `acquire_training_data()` reads `data/btc_usd.csv` instead of downloading from Yahoo Finance | Yahoo changed its API after publication and the download broke. The CSV holds the same 2019-07-01 to 2019-09-30 BTC-USD window the book used |
| `stockpred/Makefile` | `serve` recipe line starts with a tab | It started with a space, which `make` rejects |
| `run.sh` | Marked executable | |

Checked on this branch: the `stockpred` image builds, `mlflow run .` completes inside
the Docker environment, `mlflow models serve` answers a prediction request, and the
notebook runs top to bottom against the pinned dependencies.

## Chapter 8

Applies to `psystock-training` and its copy in `psystock-training-docker/training_project`.

| File | Change | Why |
|---|---|---|
| `conda.yaml` | Python 3.10; pip dependencies come from the pinned `requirements.txt` | The original installed MLflow's development branch through `git+git://`, a protocol GitHub has switched off, plus the retired `sklearn` package |
| `main.py` | The model is registered as `runs:/<run_id>/model` instead of a path built from `artifact_uri` | **Behaviour change in MLflow 1.30.1:** a tracking server rejects a bare local path as a model source (`Invalid model version source`). The run URI points at the same model |
| `register_model.py` | URI corrected to `runs:/<run_id>/model`, with a note that the run ID is a placeholder | The original URI contained an extra `artifacts/` segment |
| `mlflow_db` | Migrated with `mlflow db upgrade` | MLflow 1.30.1 refuses to start on the 2021 database schema |
| `psystock-training-docker/Dockerfile` | Base image pinned to `continuumio/miniconda3:23.3.1-0`; installs from `requirements.txt` (which adds `pymysql` and `boto3`); `apt-get` step removed | The old base image is amd64-only and its package sources have moved; prebuilt wheels make the compiler unnecessary |

If you kept a tracking database from an older MLflow, migrate it once before starting
the server: `mlflow db upgrade sqlite:///mlflow_db`.

The training image needs to know where the tracking server is, otherwise it falls back
to local files and registration fails with `Model registry functionality is
unavailable`. Pass it with `-e MLFLOW_TRACKING_URI=<tracking server URL>` on
`docker run`.

Checked on this branch: with `mlflow server --backend-store-uri sqlite:///mlflow_db
--default-artifact-root ./tmp/` running, `mlflow run .` builds the conda environment,
trains, evaluates and registers `training-model-psystock`. The training Docker image
builds and completes the same pipeline.

## Chapter 9

| File | Change | Why |
|---|---|---|
| `Makefile`, `gradflow/Makefile` | Both define `gradflow-light`; `gradflow/Makefile` keeps `gradflow-tracking` as an alias | The book runs `make gradflow-light` from `Chapter09/gradflow/`, where the target had a different name |
| `mlflow_db` files | Migrated with `mlflow db upgrade` | Same schema error as in Chapter 8 |
| `psystock-inference-api/` | Same `conda.yaml`, `main.py` and `register_model.py` fixes as the Chapter 8 training project | It is a copy of that project |
| `psystock-inference-batch/Dockerfile` | Pinned base image; installs from `requirements.txt`; copies `data/`; `ENTRYPOINT` split into separate arguments | The original `ENTRYPOINT` was a single string, which Docker cannot execute, and the image lacked `xgboost`, which the model needs |

Serving: start models with `mlflow models serve -m models:/training-model-psystock/Production --no-conda`
(or `--env-manager local`) from the pinned environment. Without that flag MLflow builds
a separate environment from the model's own `conda.yaml`, which lists `mlflow` without
a version and so installs the newest MLflow instead of 1.30.1.

Batch scoring in Docker: the container has to reach the tracking server and read the
model files, which live under the server's `./tmp/` folder. On Linux, from
`Chapter09/psystock-inference-batch/`:

```bash
docker build -t psystock-inference-batch .
```

```bash
docker run --network host -v "$(pwd)/../gradflow/tmp:/batch-scoring/tmp" -v "$(pwd)/data:/batch-scoring/data" psystock-inference-batch
```

Checked on this branch: `make gradflow-light` starts the server on the committed
database, the registered Production model is served and answers both
`application/json; format=pandas-split` and plain `application/json` requests, and the
batch image scores `data/input.csv` into `data/output.csv`. The SageMaker steps were
not run (they need an AWS account).

## Chapter 7

### `psystock-data-features-main`

| File | Change | Why |
|---|---|---|
| `conda.yaml` | Python 3.10; pip dependencies come from the pinned `requirements.txt` | Same `git+git://` problem as Chapter 8 |
| `load_raw_data.py` | Loads `data/original_raw/data.csv` instead of downloading from Yahoo Finance | Yahoo changed its API after publication and the download broke |
| `feature_set_generation.py` | Removed the leftover `raise Exception(...)` line | It stopped the step with `NameError: name 'x' is not defined` |

The lock uses Great Expectations 0.16.6, the release contemporary with MLflow 1.30.1;
the checks in `check_verify_data.py` run on it unchanged.

Checked on this branch: `mlflow run . --experiment-name=psystock_data_pipelines`
builds the conda environment and completes all three steps.

### `psystock_feature_store`

The feature definitions use the Feast 0.10 API, so this folder has its own
`requirements.txt` with `feast==0.10.8`. Feast 0.10 is not compatible with protobuf 4
or pandas 2, so the lock holds both back. Install it in a separate environment from
the MLflow projects.

Checked on this branch: `feast apply` registers the entity and feature view, and
`add_features.ipynb` runs top to bottom. As in the book's original output, the
historical feature lookup returns `NaN`: the entity rows are dated April 2021 and the
only feature row is dated June 2021, outside the one-hour `ttl`.
