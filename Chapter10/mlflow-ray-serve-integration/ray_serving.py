import time

import pandas as pd
import ray
from ray import serve
from starlette.requests import Request

import mlflow.pyfunc


# The book's script used the Ray Serve API of Ray 1.0 (serve.start() and
# client.create_backend()). That API was removed from Ray, and no Ray release that
# still has it runs on Python 3.10, so the same example is written here with the
# deployment API of Ray 2.
@serve.deployment
class MLflowBackend:
    def __init__(self, model_uri):
        self.model = mlflow.pyfunc.load_model(model_uri=model_uri)

    async def __call__(self, request: Request):
        # Expects a JSON body such as
        # {"data": [[1, 0, 1, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1]]}
        body = await request.json()
        return self.model.predict(pd.DataFrame(body["data"])).tolist()


ray.init()
# This can be the same checkpoint that was saved by MLflow Tracking. The folder below
# holds the training-model-psystock model that is registered in Chapter 9.
model_uri = "tmp/0/31fc9974587243d181fdbebfd4d2b6ad/artifacts/model"
# Or you can load a model from the MLflow model registry. Set MLFLOW_TRACKING_URI to
# the tracking server of Chapter 9 before starting this script.
# model_uri = "models:/training-model-psystock/Production"
serve.run(MLflowBackend.bind(model_uri))

# Keep the deployment up until the script is stopped with Ctrl+C.
print("Serving on http://127.0.0.1:8000/")
while True:
    time.sleep(10)
