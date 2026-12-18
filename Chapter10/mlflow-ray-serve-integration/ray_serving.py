import time

import pandas as pd
import ray
from ray import serve

import mlflow.pyfunc


# The book used the Ray Serve 1.x API here (client.create_backend). That API was
# removed from Ray, so this is the same backend written as a Ray Serve 2.x deployment.
@serve.deployment
class MLflowBackend:
    def __init__(self, model_uri):
        self.model = mlflow.pyfunc.load_model(model_uri=model_uri)

    async def __call__(self, request):
        # The request body is a JSON list of rows, one list of feature values per row.
        rows = await request.json()
        return self.model.predict(pd.DataFrame(rows)).tolist()


ray.init()
# This can be the same checkpoint that was saved by MLflow Tracking
model_uri = "./tmp/0/31fc9974587243d181fdbebfd4d2b6ad/artifacts/model"
# Or you can load a model from the MLflow model registry
# model_uri = "models:/my_registered_model/Production"
serve.run(MLflowBackend.bind(model_uri))

# Keep the script, and the Ray instance it started, running so that the model stays
# available at http://localhost:8000/ until you stop it with Ctrl+C.
while True:
    time.sleep(10)
