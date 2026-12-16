############## custom jupyter image ###############
ARG JUPYTER_BASE_IMAGE
ARG JUPYTER_BASE_VERSION
FROM jupyter/${JUPYTER_BASE_IMAGE}:${JUPYTER_BASE_VERSION} AS jupyter

ARG MLFLOW_ARTIFACT_STORE
ARG MLFLOW_VERSION
ARG JUPYTER_USERNAME
ENV HOME_DIR=/home/$JUPYTER_USERNAME
ENV WORK_DIR=$HOME_DIR/work

# constraints.txt pins every package installed below to a tested version (generated
# from constraints.in). MLFLOW_VERSION has to match the MLflow version pinned there.
COPY ./constraints.txt /tmp/constraints.txt
RUN pip install --no-cache-dir -c /tmp/constraints.txt \
        "mlflow==${MLFLOW_VERSION}" \
        psycopg2-binary \
        tqdm && \
    fix-permissions $CONDA_DIR

USER root
RUN ldconfig && \
    mkdir -p $MLFLOW_ARTIFACT_STORE

USER $NB_UID

# Install Python dependencies from requirements.txt in advance
# Useful for development since changes in code will not trigger a layer re-build
WORKDIR $WORK_DIR
COPY ./requirements.txt ./
RUN pip install --no-cache-dir -c /tmp/constraints.txt -r ./requirements.txt && \
    fix-permissions $CONDA_DIR

# install experiment code in editable mode
COPY ./setup.py ./
COPY ./src/ ./src/

# fix-permissions has to run as root here: the files copied above belong to root
USER root
RUN chown -R $NB_UID:$NB_GID ./src/ && \
    fix-permissions $HOME_DIR
USER $NB_UID

RUN pip install -e .

################## test image ###################
FROM jupyter AS test

ARG TEST_DIR=/tests

COPY ./docker/jupyter/requirements.test.txt ${TEST_DIR}/
RUN pip install --no-cache-dir -c /tmp/constraints.txt -r ${TEST_DIR}/requirements.test.txt

COPY ./tests/docker ${TEST_DIR}/docker
COPY ./tests/run_docker_tests.sh ${TEST_DIR}/
COPY ./docker/jupyter/scripts/wait-for-it.sh ${TEST_DIR}/
USER root
RUN chmod +x ${TEST_DIR}/wait-for-it.sh ${TEST_DIR}/run_docker_tests.sh
USER $NB_UID

WORKDIR ${TEST_DIR}
