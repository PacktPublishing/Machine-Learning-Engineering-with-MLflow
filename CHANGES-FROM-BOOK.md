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

Checked on this branch: the Jupyter image and the `stockpred` image build,
`mlflow run .` completes inside the Docker environment, `mlflow models serve` answers
a prediction request, and the notebook runs top to bottom against the pinned
dependencies.

## Chapters 3, 4 and 5 (the `gradflow` workbench)

The same Docker Compose workbench is repeated in `Chapter03`, `Chapter04`, `Chapter05`
and `Chapter08`. All four copies received the same changes.

| File | Change | Why |
|---|---|---|
| `.env` | Jupyter base image tag `python-3.10.11`; `MLFLOW_VERSION=1.30.1` | The old image is Python 3.7 and amd64-only, and the copies disagreed on the MLflow version (1.13 and 1.18) |
| `constraints.in`, `constraints.txt` (new) | Pinned versions for everything the Jupyter image installs | `requirements.txt` stays the short list of names you edit, as in the book; pip installs them at the pinned versions (`-c constraints.txt`) |
| `docker/jupyter/Dockerfile` | MLflow and the libraries are installed with pip under those constraints instead of an unpinned `conda install`; the classic-notebook extensions are no longer installed; `fix-permissions` on the home folder runs as root; the test script is made executable | The unpinned install pulled packages MLflow 1.x cannot run with. On the newer base image the build stopped at `fix-permissions`, and `make test` failed with `command not found` |
| `docker/mlflow/Dockerfile`, `docker/mlflow/requirements.in`, `docker/mlflow/requirements.txt` | `python:3.10-slim` with a pinned lock and `psycopg2-binary` | Same pinning as the other chapters |
| `Makefile` | Calls `docker compose`, and falls back to `docker-compose` where only that exists | Current Docker installs ship Compose as a plugin; the standalone `docker-compose` command is retired |
| `tests/run_docker_tests.sh` | The editable-install check no longer names the Python 3.7 folder | |
| `setup.py`, `tox.ini`, `.travis.yml`, `docker/python-dev/Dockerfile` | Python 3.10 instead of 3.7; `pylint<2.12` for the lint step; two small lint fixes in `setup.py` | `make tox` failed: the `pylint-fail-under` helper does not work with newer pylint |

`MLFLOW_VERSION` in `.env` has to match the MLflow version in `constraints.txt` and
`docker/mlflow/requirements.txt`. To use another version, change it in `constraints.in`
and `docker/mlflow/requirements.in` as well and regenerate both pinned files.

The newer Jupyter image always opens JupyterLab, so `make notebook` now opens JupyterLab
too.

| Notebook | Change | Why |
|---|---|---|
| `Chapter03/gradflow/notebooks/randomizer_model/` | Removed from the repository | It was an incomplete saved model (its pickle file is git-ignored), and it made `stockpred_randomizer.ipynb` fail with `Path 'randomizer_model' already exists and is not empty`. The notebook creates the folder; delete it before running the notebook a second time |
| `Chapter04/.../retrieve_training_data.ipynb` | Reads `btc_usd_2014_2020.csv` (new, stored next to the notebook) instead of downloading from Yahoo Finance. Last cell fixed: indentation, an undefined variable and a missing `mlflow.start_run()` | Yahoo changed its API after publication and the download broke |
| `Chapter04` and `Chapter05` `mlflow_run_keras.ipynb` | `Adam(learning_rate=...)` instead of `Adam(lr=...)`. Chapter 5 copy: `verbose=0` (it was a syntax error), and the model is loaded from the run the notebook just created instead of a hard-coded path | Current Keras ignores `lr` |
| `Chapter05/.../models_under_the_hood_mlflow.ipynb` | Loads the digits dataset (`digits` was undefined); the `MLmodel` listing moved from a code cell to a text cell | The listing is YAML and cannot be executed |
| `Chapter05/.../random_custom_logging_model.ipynb` | Added the missing imports and the cell that loads `training_data.csv` | The notebook used names it never defined |

Running `retrieve_training_data.ipynb` rewrites `training_data.csv`. The result differs
from the committed file in about 60 of its 2,281 rows, because Yahoo has corrected its
BTC-USD history since 2021 (the book's download had four days missing). The committed
`training_data.csv` is unchanged, so the other notebooks use the book's data unless you
re-run this one.

Two warnings in the notebook output can be ignored:

- `You are using an unsupported version of sklearn` (or `xgboost`, `tensorflow`): MLflow
  1.30.1 is older than these library releases. Autologging works with them.
- `Logging model metadata to the tracking server has failed` in the hyperopt notebook:
  each trial fits the model five times in one run, and the record of the fifth model
  exceeds MLflow's 5,000-character limit for a tag. The model files are still stored.

If Postgres stops with `data directory "/var/lib/postgresql/data" has invalid
permissions`, a reader reported that moving the project to a folder under their home
directory and deleting the `data/` folder fixed it.

Checked on this branch (Linux, amd64): in `Chapter03`, `Chapter04` and `Chapter05`,
`make build` and `make up` start Jupyter, MLflow and Postgres, and every notebook of
the chapter runs top to bottom against the tracking server. `make test` passes in
`Chapter04` and `make tox` in `Chapter03`. The `Chapter08` copy builds and starts.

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

## Chapter 10

| File | Change | Why |
|---|---|---|
| `mlflow-ray-serve-integration/ray_serving.py` | Rewritten as a Ray Serve 2 deployment (`@serve.deployment`, `serve.run`). By default it loads the model stored under `tmp/`, accepts a JSON list of rows over HTTP, and keeps running until you stop it | The book's listing uses the Ray Serve 1.x API (`client.create_backend`). Ray removed that API, and Ray 1.x cannot be installed on Python 3.10. The registry URI in the original also had a typo (`model:/` for `models:/`) |
| `mlflow-ray-serve-integration/requirements.in`, `requirements.txt` (new) | Pinned lock with Ray 2.3.1 | |

This is the one example on this branch whose code is structured differently from the
printed listing.

To try it, from `Chapter10/mlflow-ray-serve-integration/`:

```bash
python ray_serving.py
```

Then, from a second terminal:

```bash
curl -X POST http://localhost:8000/ -H "Content-Type: application/json" -d "[[1,1,0,0,0,0,1,1,0,0,0,1,0,0]]"
```

Checked on this branch: the request returns a prediction from the stored XGBoost model.
The Databricks archive `databricks-notebooks/bitpred_poc.dbc` was not run (it needs a
Databricks workspace).

## Chapter 11

No code changes. `model_performance_drifts/requirements.in` and `requirements.txt` (new)
pin `evidently==0.1.19.dev0`, the release contemporary with the book: the notebooks use
its `Dashboard` and `tabs` API, which later Evidently releases changed and then removed.
That release does not work with NumPy 1.24, so the lock holds NumPy at 1.23.

Checked on this branch: the three notebooks run top to bottom and write their reports.

## Chapter 12

| File | Change | Why |
|---|---|---|
| `automl_pycaret/` and `automl_pycaret_fraud/`: `requirements.in`, `requirements.txt` (new) | Pinned lock with PyCaret 3.0.0 | PyCaret 2, which the book used, does not install on Python 3.10. PyCaret 3 runs the notebooks' code unchanged. This lock is resolved for Python 3.10 on Linux only (the reason is in `requirements.in`) |
| `automl_pycaret_fraud/creditcard.csv` | Renamed from `credicard.csv` | The notebook reads `creditcard.csv` |
| `automl_pycaret_fraud/training_data.csv` (new) | Copy of the file in `automl_pycaret/` | The copy of `automl_psystock_mlflow.ipynb` in this folder reads it |
| `mlflow-pystock-plugin/mlflow_psystock_plugin/` | Folder renamed from `mlflow-psystock-plugin`; `f_deployment_name` corrected to `p_deployment_name` | A folder with hyphens in its name cannot be imported as a Python package, and the variable was undefined |
| `mlflow-pystock-plugin/setup.py` | The deployment target is registered as `psystock` instead of `faketarget` | Matches the comment in the file and the name of the plugin |
| `psystock-java-example/` | `Main.java` moved to the folder that matches its package; `mainClass` corrected; MLflow client 1.30.1; the JAR bundles its dependencies; the program creates a run instead of logging to a run called `test`; the readme mentions the tracking server | `java -jar` failed with `Could not find or load main class`, and no run with the ID `test` exists |

The last cell of each PyCaret notebook is `!mlflow ui`, which starts the UI and keeps
running until you interrupt it. The models PyCaret compares, and their scores, differ
from the book's screenshots because PyCaret 3 ships newer versions of them.

Checked on this branch: the three PyCaret notebooks run up to that last cell and log
their experiments. With the plugin installed (`pip install -e .` in
`mlflow-pystock-plugin/`), `mlflow deployments help`, `create`, `list`, `get` and
`run-local` with `-t psystock` all answer. `mvn package` builds the Java example, and
`java -jar target/java-maven-command-line-1.0-SNAPSHOT.jar` logs a parameter, a metric
and a tag to a run on a local tracking server. The Databricks archive
`mlflow-example-r/r_sample.dbc` was not run.
