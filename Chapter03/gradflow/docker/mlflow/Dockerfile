FROM python:3.10.11-slim-bullseye

EXPOSE 5000

ARG MLFLOW_VERSION
ARG SERVER_DIR=/server

# Pinned, tested dependency set for the tracking server (see requirements.in).
# MLFLOW_VERSION (from .env) has to match the MLflow version pinned there,
# otherwise pip stops with a conflict.
COPY ./requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir "mlflow==${MLFLOW_VERSION}" -r /tmp/requirements.txt && \
    mkdir -p ${SERVER_DIR}

COPY ./scripts/wait-for-it.sh ${SERVER_DIR}/
RUN chmod +x ${SERVER_DIR}/wait-for-it.sh

WORKDIR ${SERVER_DIR}

# wait as long as 60 seconds for posgres to init db, which takes a lot of time particularly in mac osx
CMD ./wait-for-it.sh ${MLFLOW_BACKEND_STORE}:${POSTGRES_PORT} -t ${WAIT_FOR_IT_TIMEOUT} -- \
    mlflow server \
    --backend-store-uri postgresql://${POSTGRES_USER}:${POSTGRES_PASSWORD}@${MLFLOW_BACKEND_STORE}:${POSTGRES_PORT}/${POSTGRES_DATABASE} \
    --default-artifact-root /${MLFLOW_ARTIFACT_STORE} \
    --host ${MLFLOW_TRACKING_SERVER_HOST} \
    --port ${MLFLOW_TRACKING_SERVER_PORT}
