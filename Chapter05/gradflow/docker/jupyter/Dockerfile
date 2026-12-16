############## custom jupyter image ###############
ARG JUPYTER_BASE_IMAGE
ARG JUPYTER_BASE_VERSION
FROM jupyter/${JUPYTER_BASE_IMAGE}:${JUPYTER_BASE_VERSION} AS jupyter

ARG MLFLOW_ARTIFACT_STORE
ARG MLFLOW_VERSION
ARG JUPYTER_USERNAME
ENV HOME_DIR=/home/$JUPYTER_USERNAME
ENV WORK_DIR=$HOME_DIR/work

USER root
RUN mkdir -p $MLFLOW_ARTIFACT_STORE

USER $NB_UID

# Install the pinned Python dependencies in advance. requirements.txt is the lock
# generated from requirements.in; MLFLOW_VERSION (from .env) has to match the MLflow
# version pinned there, otherwise pip stops with a conflict.
# Useful for development since changes in code will not trigger a layer re-build
WORKDIR $WORK_DIR
COPY ./requirements.txt ./
RUN pip install --no-cache-dir "mlflow==${MLFLOW_VERSION}" -r ./requirements.txt && \
    fix-permissions $CONDA_DIR

# install experiment code in editable mode
COPY ./setup.py ./
COPY ./src/ ./src/

USER root
RUN chown -R $NB_UID:$NB_GID ./src/
USER $NB_UID

RUN pip install -e .

################## test image ###################
FROM jupyter AS test

ARG TEST_DIR=/tests

COPY ./docker/jupyter/requirements.test.txt ${TEST_DIR}/
RUN pip install -r ${TEST_DIR}/requirements.test.txt

COPY ./tests/docker ${TEST_DIR}/docker
COPY ./tests/run_docker_tests.sh ${TEST_DIR}/
COPY ./docker/jupyter/scripts/wait-for-it.sh ${TEST_DIR}/
USER root
RUN chmod +x ${TEST_DIR}/wait-for-it.sh ${TEST_DIR}/run_docker_tests.sh
USER $NB_UID

WORKDIR ${TEST_DIR}
