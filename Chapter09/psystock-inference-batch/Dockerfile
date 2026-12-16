FROM continuumio/miniconda3:23.3.1-0

WORKDIR /batch-scoring/

# Pinned, tested dependency set for MLflow 1.30.1 (see requirements.in). It includes
# xgboost, which is needed to load the registered model.
COPY requirements.txt   /batch-scoring/
RUN pip install --no-cache-dir -r requirements.txt

COPY ./data             /batch-scoring/data
COPY batch_scoring.py   /batch-scoring/
COPY MLproject          /batch-scoring/

ENV MLFLOW_TRACKING_URI=http://localhost:5000

ENTRYPOINT ["mlflow", "run", ".", "--no-conda"]
