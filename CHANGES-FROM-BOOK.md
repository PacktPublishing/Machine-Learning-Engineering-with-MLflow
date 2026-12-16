# Changes from the book (stable branch)

The book was written against MLflow 1.18 and Python 3.7/3.8, with most dependencies
left unpinned. Those unpinned dependencies have since moved on, and much of the
original code no longer installs or runs as published. This branch keeps the book's
code and commands working by moving to the last MLflow 1.x release and pinning
everything around it.

| | Book | This branch |
|---|---|---|
| MLflow | 1.18.0 | 1.30.1 |
| Python | 3.7 / 3.8 | 3.10 |
| Dependencies | mostly unpinned | fully pinned (`requirements.txt` locks) |

MLflow 1.30.1 keeps the MLflow APIs and command-line options that the book's code in
this repository uses, so commands work as printed, with the exceptions listed below.
"Changes" always means changes from the code published with the book (the `master`
branch).

## How this branch was checked

The code of every chapter was run on this branch, on Linux (x86-64), from a fresh copy
of the repository and as a normal, non-root user, with Docker (Compose plugin), conda
and Python 3.10. Each chapter section below ends with a "Checked" paragraph that says
exactly what was run.

Not run, and marked as such below: everything that needs a Databricks workspace
(Chapters 10 and 12), everything that needs an AWS account (the SageMaker part of
Chapter 9) and the Travis CI files. macOS, Windows and ARM machines were not tested.

## Notebooks

Every notebook now starts with a "Stable branch note". It says in which environment
the notebook was checked and lists what changed in that notebook. All notebooks were
run from top to bottom on this branch and saved with their outputs, so the outputs in
the repository come from MLflow 1.30.1 and do not match the book's screenshots line
for line.

## How dependencies are pinned

Each project folder has two files:

- `requirements.in`: the handful of direct dependencies, edited by hand.
- `requirements.txt`: the full lock generated from it. Install this one.

To regenerate a lock (only needed if you change `requirements.in`):

```bash
uv pip compile --universal --python-version 3.10 --exclude-newer 2023-04-10 --no-header requirements.in -o requirements.txt
```

`--exclude-newer 2023-04-10` resolves packages as they were shortly after MLflow 1.30.1
was released, which is what keeps the set mutually compatible. A few locks are
generated with an extra constraints file; the exact command is at the top of their
`requirements.in`.

scikit-learn, XGBoost and TensorFlow are held at the newest releases that MLflow 1.30.1
was tested with (1.1.2, 1.6.2 and 2.10.0). Newer releases mostly work, but MLflow then
prints `You are using an unsupported version of ...` whenever autologging starts.

## Chapter 1

| File | Change | Why |
|---|---|---|
| `Dockerfile` | Base image pinned to `jupyter/scipy-notebook:python-3.10.11`; installs from `requirements.txt` | `pip install sklearn` no longer installs scikit-learn, and unpinned `mlflow` pulled an incompatible release |
| `stockpred/Dockerfile` | Base image pinned to `continuumio/miniconda3:23.3.1-0`; installs from `requirements.txt` | The original had a missing line continuation and an unquoted `>=`, so the image did not build |
| `stockpred/train.py` | `acquire_training_data()` reads `data/btc_usd.csv` instead of downloading from Yahoo Finance | Yahoo changed its API after publication and the download broke. The CSV holds the same 2019-07-01 to 2019-09-30 BTC-USD window the book used |
| `stockpred/Makefile` | `serve` recipe line starts with a tab and passes `--env-manager local` | It started with a space, which `make` rejects. For the flag, see "Serving models" under Chapter 9 |
| `run.sh` | Marked executable | |
| `chapther_01_introducing_ml_flow.ipynb` | Code unchanged; note and new outputs | |

Checked: `run.sh`'s image builds and starts Jupyter; the notebook runs top to bottom
inside it and `mlflow ui --host 0.0.0.0` shows the run. In `stockpred`,
`make build-image` and `mlflow run .` complete, and `mlflow models serve` with
`--env-manager local` answers a prediction request for the logged model.

## Chapters 3, 4 and 5: the `gradflow` environment

`Chapter03/gradflow`, `Chapter04/gradflow`, `Chapter05/gradflow` and
`Chapter08/gradflow` are four copies of the same Docker Compose environment (Jupyter,
an MLflow tracking server and PostgreSQL). All four received the same changes.

| File | Change | Why |
|---|---|---|
| `.env` | `MLFLOW_VERSION=1.30.1`; Jupyter base images at tag `python-3.10.11` | The copies used MLflow 1.13 or 1.18 on a Python 3.7 image that exists for x86-64 only |
| `requirements.in`, `requirements.txt` | The libraries the chapter's notebooks use, fully pinned | The originals were short unpinned lists |
| `docker/jupyter/Dockerfile` | Installs `requirements.txt` with pip in place of the `conda install` step; no longer installs the two classic-notebook extensions or upgrades pip; the test image makes `run_docker_tests.sh` executable | The conda step installed unpinned packages and took about 13 minutes when tried on the original image. `fix-permissions $HOME_DIR` was dropped because it fails on the newer base image |
| `docker/mlflow/Dockerfile`, `docker/mlflow/requirements.*` | `python:3.10.11-slim-bullseye`; installs a pinned set with MLflow 1.30.1 and `psycopg2-binary` | The original installed unpinned packages on Python 3.7 |
| `Makefile` | Uses `docker compose` when the `docker-compose` command is not installed | Compose V1 was retired in 2023 and new Docker installations only have the plugin |
| `setup.py` | `python_requires=">=3.7"` (was `==3.7.*`); two small lint fixes | The `workbench` package could not be installed on Python 3.10 |
| `tests/run_docker_tests.sh`, `docker/jupyter/requirements.test.*` | The editable-install check no longer uses a Python 3.7 path; test tools are pinned | `make test` failed: the unpinned `pytest` pulled in a `packaging` release that conflicts with MLflow 1.30.1, the test script was not executable, and its check looked for a Python 3.7 path |
| `tox.ini`, `docker/python-dev/*`, `.pylintrc`, `.travis.yml` | Python 3.10; tools pinned; `pylint --fail-under` replaces the `pylint-fail-under` helper; the `apt-get` step and one obsolete pylint option are gone | The helper breaks with pylint 2.12 and later, and pylint has the option built in. On the pinned Python 3.10 image `apt-get install git` fails because the image's Debian package lists are out of date; git is not needed |

In both Dockerfiles `MLFLOW_VERSION` from `.env` has to match the MLflow version in
the lock; if it does not, the image build stops with a pip conflict.

Checked, in each of the four copies: `make` builds the images and starts the three
services as a non-root user, Jupyter answers on port 8888 and the MLflow UI on port
5000, runs are stored in PostgreSQL with their artifacts under `data/artifacts`, and
`make down` stops everything. `make test` passes (5 tests) in Chapters 3 and 8 and
`make tox` passes in Chapters 3 and 4. In the Chapter 5 environment a model was
registered, moved to `Production` and loaded back through `models:/<name>/Production`.
Not run: the `tensorflow` and `pyspark` variants of the Makefile and `.travis.yml`.

### Chapter 3 notebooks

| File | Change | Why |
|---|---|---|
| `notebooks/mlflow_sample.ipynb` | Code unchanged | |
| `notebooks/stockpred_randomizer.ipynb` | The cell that saves the model first deletes the `randomizer_model` folder of a previous run | `mlflow.pyfunc.save_model` stops with `Path 'randomizer_model' already exists and is not empty`, so the notebook could only be run once |
| `notebooks/randomizer_model/` | Removed from the repository and ignored | It was a half-saved copy (no `python_model.pkl`) that made the first run fail as well |

### Chapter 4 notebooks

| File | Change | Why |
|---|---|---|
| `notebooks/retrieve_training_data.ipynb` | Reads `btc_usd.csv` instead of downloading from Yahoo Finance; the last cell got its missing `with mlflow.start_run():` line and `y` became `Y` | The Yahoo download through `pandas-datareader` no longer works; the last cell had an indentation error and an undefined name |
| `notebooks/btc_usd.csv` | New: daily BTC-USD prices for the 2,295 days of the book's download (2014-09-17 to 2021-01-01), fetched from Yahoo Finance again for this branch | With it the notebook writes a `training_data.csv` that is byte for byte the file in the repository, so Chapters 4 and 5 keep the book's data. To get that, the snapshot leaves out four days that were missing from the book's download (2020-04-17, 2020-10-09, 2020-10-12, 2020-10-13) and keeps two pairs of days (26/27 March 2017 and 29/30 March 2020) in the order that download had them. The ten rows printed in the book's notebook have the same values; the book shows its September dates one day early |
| The other four notebooks | Code unchanged | |

`mlflow_run_logistic_regression.ipynb` prints the same F1 score as in the book
(0.6634). The hyperopt notebook still prints `Logging model metadata to the tracking
server has failed` once per trial; the book's own output has the same warning.

### Chapter 5 notebooks

| File | Change | Why |
|---|---|---|
| `notebooks/hyperopt_optimization_logistic_regression_mlflow.ipynb` | Code unchanged | |
| `notebooks/mlflow_run_keras.ipynb` | `verbose=)` is now `verbose=0`; the last cell loads the model of the run made in the notebook (`runs:/<run id>/model`) | The first was a syntax error; the second was a path that only existed on the author's machine |
| `notebooks/models_under_the_hood_mlflow.ipynb` | Added `digits = datasets.load_digits()`; the second cell prints the `MLmodel` file of the run instead of holding a pasted copy of one | `digits` was undefined, and the pasted YAML is not Python |
| `notebooks/random_custom_logging_model.ipynb` | Added the missing imports and the cell that loads `training_data.csv`, both taken from Chapter 4's `mlflow_run_logistic_regression.ipynb` | The notebook was incomplete and did not run. `RandomPredictor` is still defined but not used by any later cell, as in the original |

## Chapter 7

### `psystock-data-features-main`

| File | Change | Why |
|---|---|---|
| `conda.yaml` | Python 3.10; pip dependencies come from the pinned `requirements.txt`; its own environment name | The original installed MLflow's development branch through `git+git://`, a protocol GitHub has switched off. For the name, see the note below |
| `load_raw_data.py` | Loads `data/original_raw/data.csv` instead of downloading from Yahoo Finance | Yahoo changed its API after publication and the download broke |
| `feature_set_generation.py` | Removed the leftover `raise Exception(...)` line | It stopped the step with `NameError: name 'x' is not defined` |

MLflow reuses one conda environment for every project whose `conda.yaml` has the same
contents; it does not look at `requirements.txt`. The `conda.yaml` files of Chapters 7,
8 and 9 therefore carry different names. (An earlier state of this branch had identical
files, and the Chapter 8 project then ran in the Chapter 7 environment and failed with
`No module named 'xgboost'`.) If you change a `requirements.txt` yourself, remove the
matching `mlflow-<hash>` conda environment so that it is rebuilt.

If you start `mlflow run` from an activated virtualenv, conda has to be initialised in
that shell (`conda init`), or `MLFLOW_CONDA_HOME` has to point at the conda
installation. Otherwise MLflow activates the virtualenv again instead of the project's
conda environment, and the steps fail with missing modules.

The lock uses Great Expectations 0.16.6, the release contemporary with MLflow 1.30.1;
the checks in `check_verify_data.py` run on it unchanged. Running the pipeline rewrites
`data/raw`, `data/staging` and `data/training` from the stored snapshot. The copies in
the repository come from a later download (2021-04-02 to 2021-07-03), so git shows
them as modified afterwards.

Checked: `mlflow run . --experiment-name=psystock_data_pipelines` builds the conda
environment and completes all three steps.

### `psystock_feature_store`

The feature definitions use the Feast 0.10 API, so this folder has its own
`requirements.txt` with `feast==0.10.8`. Feast 0.10 is not compatible with protobuf 4
or pandas 2, so the lock holds both back. Install it in a separate environment from
the MLflow projects.

Checked: `feast apply` registers the entity and feature view, and
`add_features.ipynb` runs top to bottom. As in the book's original output, the
historical feature lookup returns `NaN`: the entity rows are dated April 2021 and the
only feature row is dated June 2021, outside the one-hour `ttl`.

## Chapter 8

Applies to `psystock-training` and its copy in `psystock-training-docker/training_project`.
`Chapter08/gradflow` is covered under "Chapters 3, 4 and 5" above.

| File | Change | Why |
|---|---|---|
| `conda.yaml` | Python 3.10; pip dependencies come from the pinned `requirements.txt`; its own environment name | The original installed MLflow's development branch through `git+git://`, a protocol GitHub has switched off, plus the retired `sklearn` package. For the name, see the note in Chapter 7 |
| `main.py` | The model is registered as `runs:/<run_id>/model` instead of a path built from `artifact_uri` | **Behaviour change in MLflow 1.30.1:** a tracking server rejects a bare local path as a model source (`Invalid model version source`). The run URI points at the same model |
| `register_model.py` | URI corrected to `runs:/<run_id>/model`, with a note that the run ID is a placeholder | The original URI contained an extra `artifacts/` segment |
| `mlflow_db` | Migrated with `mlflow db upgrade` | MLflow 1.30.1 refuses to start on the 2021 database schema |
| `psystock-training-docker/Dockerfile` | Base image pinned to `continuumio/miniconda3:23.3.1-0`; installs from `requirements.txt` (which adds `pymysql` and `boto3`); `apt-get` step removed | The old base image is amd64-only and its package sources have moved; prebuilt wheels make the compiler unnecessary |

If you kept a tracking database from an older MLflow, migrate it once before starting
the server: `mlflow db upgrade sqlite:///mlflow_db`.

The training image needs to know where the tracking server is, otherwise it falls back
to local files and registration fails with `Model registry functionality is
unavailable`. Pass it with `-e MLFLOW_TRACKING_URI=<tracking server URL>` on
`docker run`. On Linux, `--network host` lets the container reach a server that
listens on `localhost`. The container builds its conda environment when it starts, so
it needs network access at that point.

Checked: with `mlflow server --backend-store-uri sqlite:///mlflow_db
--default-artifact-root ./tmp/` running, `mlflow run .` builds the conda environment,
trains, evaluates and registers a new version of `training-model-psystock`.
`mlflow run . -e register_model` registers a version once the placeholder run ID is
replaced. The training Docker image builds and completes the same pipeline with
`docker run --network host -e MLFLOW_TRACKING_URI=http://localhost:5000 <image>`.

## Chapter 9

| File | Change | Why |
|---|---|---|
| `Makefile`, `gradflow/Makefile` | Both define `gradflow-light`; `gradflow/Makefile` keeps `gradflow-tracking` as an alias | The book runs `make gradflow-light` from `Chapter09/gradflow/`, where the target had a different name |
| `mlflow_db` files | Migrated with `mlflow db upgrade` | Same schema error as in Chapter 8 |
| `psystock-inference-api/` | Same `conda.yaml`, `main.py` and `register_model.py` fixes as the Chapter 8 training project; `MLproject` got the `train_model`, `evaluate_model` and `register_model` entry points | It is a copy of that project. Without the entry points `mlflow run .` stopped with `Could not find train_model among entry points ['main']` |
| `psystock-inference-batch/Dockerfile` | Pinned base image; installs from `requirements.txt`; copies `data/`; `ENTRYPOINT` split into separate arguments | The original `ENTRYPOINT` was a single string, which Docker cannot execute, and the image lacked `xgboost`, which the model needs |
| `psystock-inference-api-aws-sagemaker/requirements.*` | New: pinned set with MLflow 1.30.1 and `boto3` | `api_predictions_client.py` and the `mlflow sagemaker` commands import `boto3`, which no other lock contains |

The Production model in the committed tracking database was trained by the Chapter 8
project and takes 14 inputs. `psystock-inference-api/train_model.py` reads its data
file differently and, as in the original, also feeds the two index columns to the
model, which then takes 16 inputs. The request examples of the chapter fit the
14-input model.

Serving models: start them with `mlflow models serve -m models:/training-model-psystock/Production --env-manager local`
(or the older `--no-conda`) from the pinned environment, and add `-p 5001` while the
tracking server occupies port 5000. Without that flag MLflow first builds a separate
conda environment from the model's own `conda.yaml`. That file lists `mlflow` without
a version, so the environment does not get MLflow 1.30.1 but whatever release is the
newest for its Python version.

Batch scoring in Docker: the container has to reach the tracking server and read the
model files, which live under the server's `./tmp/` folder. On Linux, from
`Chapter09/psystock-inference-batch/`:

```bash
docker build -t psystock-inference-batch .
```

```bash
docker run --network host -v "$(pwd)/../gradflow/tmp:/batch-scoring/tmp" -v "$(pwd)/data:/batch-scoring/data" psystock-inference-batch
```

To run it without Docker, make the model files visible in the same way first
(`ln -s ../gradflow/tmp tmp`), then run
`MLFLOW_TRACKING_URI=http://localhost:5000 mlflow run . --env-manager local`.

SageMaker: `mlflow sagemaker build-and-push-container` does not work any more with
MLflow 1.30.1. The Dockerfile that MLflow generates installs the latest Miniconda on
Ubuntu 18.04, and that installer now stops with `Installer requires GLIBC >=2.28, but
system has 2.27`. This is inside MLflow, not in the book's code, and is not fixed on
this branch. The steps that need an AWS account (pushing the image, `mlflow sagemaker
deploy` and a real call from `api_predictions_client.py`) were not run.

Checked: `make gradflow-light` starts the server on the committed database; the
registered Production model is served and answers `application/json; format=pandas-split`
requests and plain `application/json` requests such as `{"data": [[...]]}`;
`mlflow run .` in `psystock-inference-api` trains, evaluates and registers a model;
the batch image scores `data/input.csv` into a `data/output.csv` identical to the one
in the repository, and so does the run without Docker. `api_predictions_client.py`
starts and stops at the point where it needs AWS settings.

## Chapter 10

| File | Change | Why |
|---|---|---|
| `mlflow-ray-serve-integration/ray_serving.py` | Rewritten for the deployment API of Ray 2 (`@serve.deployment`, `serve.run`); serves the model stored in this folder; keeps running until stopped | The original used the Ray 1.0 API (`serve.start()`, `client.create_backend()`), which was removed from Ray; no Ray release that still has it runs on Python 3.10. Its model URIs were placeholders, one with the scheme misspelled as `model:/` |
| `mlflow-ray-serve-integration/requirements.*` | New: pinned set with MLflow 1.30.1 and Ray 2.3.1 | The folder had no dependency list |

Run it from `Chapter10/mlflow-ray-serve-integration/` with `python ray_serving.py` and
send requests such as
`curl -X POST http://127.0.0.1:8000/ -H 'Content-Type: application/json' -d '{"data": [[1,0,1,1,0,1,0,1,0,1,0,1,0,1]]}'`.

Checked: the script starts Ray Serve and returns the same prediction as
`mlflow models serve` for the same input, both with the model folder and, after
switching the two `model_uri` lines, with `models:/training-model-psystock/Production`
from the Chapter 9 tracking server.

Not run: `databricks-notebooks/bitpred_poc.dbc`. It needs a Databricks workspace and
uses the MLflow version of the Databricks runtime, not the pinned one. Its code is the
logistic regression of Chapter 4 with the data loaded through Spark.

## Chapter 11

| File | Change | Why |
|---|---|---|
| `model_performance_drifts/requirements.*` | New: pinned set with MLflow 1.30.1 and Evidently 0.1.19 (NumPy below 1.24) | The notebooks use the `Dashboard` and `tabs` API of Evidently as it was in June 2021. Later releases changed that API and then removed it, and Evidently 0.1.19 does not run on NumPy 1.24 |
| The three notebooks | Code unchanged | |
| `mlflow_db` | Migrated with `mlflow db upgrade` | Same schema error as in Chapter 8 |

Checked: the three notebooks run top to bottom and write their reports, and
`mlflow ui --backend-store-uri sqlite:///mlflow_db` opens the committed database. The
HTML and JSON reports in the repository are the book's originals; the regenerated ones
were not committed.

## Chapter 12

| File | Change | Why |
|---|---|---|
| `automl_pycaret/requirements.*`, `automl_pycaret_fraud/requirements.*` | New: pinned set with MLflow 1.30.1 and PyCaret 3.0.0, for Python 3.10 only | The book used PyCaret 2, which can no longer be installed on Python 3.10 (it depends on the retired `sklearn` package). PyCaret 3.0.0 supports MLflow 1.x and Python up to 3.10 |
| `automl_pycaret/automl_psystock_mlflow.ipynb` | Code unchanged | With PyCaret 3, `setup()` no longer asks you to confirm the data types and its tables look different |
| `automl_pycaret_fraud/credicard.csv` | Renamed to `creditcard.csv` | `automl_fraud_detection_mlflow.ipynb` reads `creditcard.csv`. The file holds the first 999 rows of the public dataset; the book's run used all 284,807 |
| `automl_pycaret_fraud/automl_psystock_mlflow.ipynb` | Reads `../automl_pycaret/training_data.csv` | It is a copy of the notebook in `automl_pycaret/`, and its folder has no `training_data.csv` |
| `mlflow-pystock-plugin/` | Package folder renamed from `mlflow-psystock-plugin` to `mlflow_psystock_plugin`; `f_deployment_name` corrected to `p_deployment_name` | The plugin installed but could not be loaded (`No module named 'mlflow_psystock_plugin'`), and two methods used an undefined name. The deployment target is still called `faketarget`, as in the original `setup.py` |
| `psystock-java-example/pom.xml` | MLflow client 1.30.1; main class `ai.psystock.jclient.Main`; the JAR now includes its dependencies | `java -jar` stopped with `Could not find or load main class ai.psystock.jclient` |
| `psystock-java-example/.../Main.java` | Creates a run and logs to it; prints the run ID | It logged to a run with the fixed ID `test`, which no server has (`RESOURCE_DOES_NOT_EXIST`) |

The last cell of the three AutoML notebooks, `!mlflow ui`, keeps running until the
kernel is interrupted, so it has no saved output.

Checked: the three notebooks run top to bottom (the `!mlflow ui` cells were skipped)
and `mlflow ui` then shows their experiments. With the plugin installed in the pinned
environment (`pip install .`), `mlflow deployments help`, `create`, `list`, `get`,
`update`, `predict`, `run-local` and `delete` work with `-t faketarget`. The Java
example builds with `mvn package` and, with `MLFLOW_TRACKING_URI` set,
`java -jar target/java-maven-command-line-1.0-SNAPSHOT.jar` logs a finished run with
its parameter, metric and tag (checked with JDK 21 and Maven 3.9).

Not run: `mlflow-example-r/r_sample.dbc`, which needs a Databricks workspace.
