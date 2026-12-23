# Cloud Run Jobs – Daily Invoice Reconciliation

## Purpose

I am using this example to understand how Cloud Run Jobs work for batch processing.

The use case is a company that receives invoices throughout the day. Instead of processing all the invoices individually as they arrive, the company runs a batch process at the end of the day.

The job connects to the invoice database, checks the invoice and payment details, identifies unpaid or mismatched invoices and generates a daily reconciliation report.

Cloud Scheduler starts the job every day at 11 PM. Once the processing is completed, the job exits. There is no need to keep a container running throughout the day.

## Scope

This implementation covers:

- Creating a Python batch-processing application.
- Containerizing the application using Docker.
- Pushing the container image to Artifact Registry.
- Creating a Cloud Run Job using the container image.
- Connecting the job to the invoice database.
- Fetching invoice records for the selected day.
- Checking invoice amounts and payment status.
- Identifying unpaid and mismatched invoices.
- Generating a daily reconciliation report.
- Saving the report in Cloud Storage.
- Configuring Cloud Scheduler to execute the job every day at 11 PM.
- Checking execution status and logs.

## Expected workflow

1. Invoices are stored in the database throughout the day.
2. Cloud Scheduler triggers the Cloud Run Job at 11 PM.
3. Cloud Run starts the container and executes the batch application.
4. The application fetches the day's invoice records.
5. It checks payment status and invoice amounts.
6. A reconciliation report is generated.
7. The report is saved in Cloud Storage.
8. The job completes and stops.

## Google Cloud services used

| Service | Purpose |
|---|---|
| Cloud Run Jobs | Runs the batch-processing container. |
| Cloud Scheduler | Starts the job at a scheduled time. |
| Artifact Registry | Stores the Docker image. |
| Cloud Storage | Stores the generated report. |
| Cloud Logging | Stores execution logs. |
| Cloud Monitoring | Helps monitor job executions and failures. |
| IAM | Controls access to the database and Google Cloud resources. |
| Cloud Build / GitHub Actions | Builds and deploys the container image. |
| Workload Identity Federation | Provides secure authentication from GitHub Actions to GCP. |

## Not included in this version

- Real payment gateway integration.
- Automatic payment processing.
- Sending reports by email.
- Dashboard for viewing reconciliation results.
- AI-based invoice extraction.

For the first version, I will use sample invoice records in a database and generate a CSV reconciliation report.

## Expected result

A reconciliation report should be generated every day at the scheduled time. The job should process the available records, save the report and finish its execution.

This is a learning implementation, not a completed production deployment.
