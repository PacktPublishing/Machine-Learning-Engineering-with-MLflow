package ai.psystock.jclient;

import org.mlflow.tracking.MlflowClient;
import org.mlflow.tracking.MlflowContext;
import org.mlflow.api.proto.Service.RunInfo;
import org.mlflow.api.proto.Service.RunStatus;
import org.mlflow.api.proto.Service.CreateRun;


import java.io.File;
import java.io.PrintWriter;

public class Main {
    public static void main(String[] args) {

        MlflowClient mlflowClient=new MlflowClient();
        // The book used the fixed run ID "test". No tracking server has a run with that
        // ID, so the calls below stopped with RESOURCE_DOES_NOT_EXIST. A run is created
        // here and its ID is used instead.
        RunInfo runInfo = mlflowClient.createRun();
        String runId = runInfo.getRunId();
        RunStatus runStatus = RunStatus.FINISHED;
        
        MlflowContext mlflowContext = new MlflowContext();
        MlflowClient client = mlflowContext.getClient();
        
        client.logParam(runId,"alpha", "0.5");
        client.logMetric(runId,"rmse", 0.786);
        client.setTag(runId,"origin","HelloWorldFluent Java Example");

         mlflowClient.setTerminated(runId, runStatus, System.currentTimeMillis());
         System.out.println("Logged run " + runId);
    }
}
