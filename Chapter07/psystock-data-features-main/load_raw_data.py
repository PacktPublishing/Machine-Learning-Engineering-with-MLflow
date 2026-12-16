import mlflow
from datetime import date
from dateutil.relativedelta import relativedelta
import pprint
import pandas_datareader
import pandas

if __name__ == "__main__":

    with mlflow.start_run(run_name="load_raw_data") as run:

        mlflow.set_tag("mlflow.runName", "load_raw_data")

        # The book downloaded the last three months of BTC-USD prices from Yahoo
        # Finance at this point. Yahoo has changed its API several times since
        # publication, which broke that download, so this step loads a stored
        # snapshot of the same kind of data instead.
        df = pandas.read_csv("./data/original_raw/data.csv", index_col="Date")

        df.to_csv("./data/raw/data.csv")
