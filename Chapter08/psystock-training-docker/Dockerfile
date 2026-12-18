FROM continuumio/miniconda3:23.3.1-0

COPY ./training_project /src

WORKDIR /src

# Pinned, tested dependency set for MLflow 1.30.1 (see requirements.in). It includes
# pymysql and boto3 for a MySQL tracking store and S3 artifact storage.
RUN pip install --no-cache-dir -r requirements.txt

ENTRYPOINT ["mlflow", "run", "."]
