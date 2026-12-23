# Cloud Run Functions – Invoice Processing

## Purpose

I am using this example to understand how event-driven functions work in Google Cloud.

The use case is simple. A customer uploads an invoice PDF to a Cloud Storage bucket. Once the upload is completed, the function is triggered automatically and receives the details of the uploaded file.

The function can then process the invoice based on the logic written in the Python code.

The function is deployed once. Eventarc routes every matching upload event to the deployed function. There is no need to deploy it again whenever a new invoice is uploaded.

## Scope

This implementation covers:

- Creating a Cloud Storage bucket to store invoice PDFs.
- Writing a Python function to receive Cloud Storage events.
- Configuring Eventarc to trigger the function when a new file is uploaded.
- Reading the bucket name and file name from the event data.
- Logging the uploaded file details in Cloud Logging.
- Deploying the function from source using Cloud Build.
- Using Artifact Registry to store the generated container image.
- Setting up GitHub Actions with Workload Identity Federation (WIF) for secure deployment.
- Checking function execution and logs.

For the first version, the function will only receive the uploaded file details and write them to the logs. PDF extraction and invoice validation can be added later.

## Expected workflow

1. Customer uploads an invoice PDF.
2. Cloud Storage stores the uploaded file.
3. Cloud Storage generates an object-finalized event.
4. Eventarc routes the event to the Cloud Run Function.
5. The function receives the bucket and file name.
6. The function executes the invoice-processing logic.
7. Execution details are available in Cloud Logging.

## Google Cloud services used

| Service | Purpose |
|---|---|
| Cloud Storage | Stores uploaded invoice files. |
| Eventarc | Routes storage events to the function. |
| Cloud Run Functions | Executes the Python function. |
| Cloud Build | Builds the function source during deployment. |
| Artifact Registry | Stores the built container image. |
| GitHub Actions | Automates function deployment. |
| Workload Identity Federation | Provides secure GitHub-to-GCP authentication. |
| Cloud Logging | Stores function execution logs. |
| Cloud Monitoring | Monitors function metrics. |

## Not included in this version

- Extracting invoice details using OCR or AI.
- Validating invoice totals and supplier details.
- Saving extracted data to a database.
- Sending email notifications.
- Building a customer-facing upload application.

This is a learning implementation. The architecture should only be described as deployed after it has been tested in a Google Cloud project.