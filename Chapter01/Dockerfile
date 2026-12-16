FROM jupyter/scipy-notebook:python-3.10.11

# Pinned, tested dependency set for MLflow 1.30.1 (see requirements.in).
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
