# Cloud Run Jobs – Implementation Steps

I will first build and test the Python batch application locally. After that, I will deploy the container to Cloud Run Jobs and configure Cloud Scheduler.

## Step 1 – Prepare the application

Create a project folder:

```text
invoice-reconciliation/
├── app/
│   ├── main.py
│   └── database.py
├── requirements.txt
└── Dockerfile
```

The application will perform the following operations:

1. Connect to the invoice database.
2. Fetch invoice records for the current processing date.
3. Check invoice amounts and payment status.
4. Identify unpaid or mismatched invoices.
5. Generate a CSV report.
6. Save the report to Cloud Storage.
7. Exit after processing is completed.

The Python application should run as a normal batch program. It does not need a web server or an HTTP endpoint.

## Step 2 – Write the batch-processing logic

Create `main.py`.

The basic flow will look like this:

```python
from database import get_invoice_records

def main():

    print("Starting daily invoice reconciliation")

    invoices = get_invoice_records()

    unpaid_invoices = []
    mismatched_invoices = []

    for invoice in invoices:

        if invoice["payment_status"] == "UNPAID":
            unpaid_invoices.append(invoice)

        if invoice["invoice_amount"] != invoice["paid_amount"]:
            mismatched_invoices.append(invoice)

    print("Total invoices:", len(invoices))
    print("Unpaid invoices:", len(unpaid_invoices))
    print("Mismatched invoices:", len(mismatched_invoices))

    # Generate CSV report
    # Upload report to Cloud Storage

    print("Invoice reconciliation completed")


if __name__ == "__main__":
    main()
```

This is the basic processing flow. Database connection, report generation and Cloud Storage upload will be implemented separately.

## Step 3 – Create the Docker image

Create a Dockerfile to package the Python application and its dependencies.

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY app/ .

CMD ["python", "main.py"]
```

Test the container locally before deploying it.

The container should start the batch application, complete the processing and exit.

## Step 4 – Create an Artifact Registry repository

1. Open Google Cloud Console.
2. Navigate to Artifact Registry.
3. Create a Docker repository.
4. Select the required region.
5. Configure authentication for Docker.
6. Build and push the image.

Example image name:

```text
REGION-docker.pkg.dev/PROJECT_ID/invoice-repo/invoice-reconciliation:v1
```

For the automated workflow, GitHub Actions can build and push this image using Workload Identity Federation.

## Step 5 – Create the Cloud Run Job

1. Open Cloud Run.
2. Navigate to Jobs.
3. Click Create Job.
4. Enter the job name: `daily-invoice-reconciliation`.
5. Select the container image from Artifact Registry.
6. Configure CPU and memory.
7. Configure the task timeout and retry settings.
8. Select a runtime service account.
9. Add the required environment variables and secrets.
10. Create the job.

The runtime service account should have permission to read invoice records and upload reports to the Cloud Storage bucket.

## Step 6 – Execute the job manually

Before scheduling it, test the job manually.

```bash
gcloud run jobs execute daily-invoice-reconciliation \
  --region=YOUR_REGION \
  --wait
```

Check the execution result and logs.

Verify that:

- The database connection works.
- Invoice records are fetched correctly.
- Unpaid and mismatched invoices are identified.
- The CSV report is generated.
- The report is uploaded to Cloud Storage.
- The container exits after completing the task.

## Step 7 – Configure Cloud Scheduler

Once the job works manually, configure Cloud Scheduler to execute it every day.

1. Open Cloud Scheduler.
2. Click Create Job.
3. Enter the scheduler name: `daily-invoice-scheduler`.
4. Select a suitable region.
5. Set the schedule to:

```text
0 23 * * *
```

This means the job runs every day at 11 PM.

6. Select the timezone `Asia/Abu_Dhabi`.
7. Configure the Cloud Run Job as the target using the Cloud Run Jobs scheduler trigger.
8. Select a service account that has permission to execute the Cloud Run Job.
9. Create the scheduler.

Cloud Scheduler can execute a Cloud Run Job directly. It does not need a Cloud Run Service in between.

## Step 8 – Configure IAM permissions

There are two different service-account responsibilities:

**Cloud Scheduler service account**

- Needs permission to execute the Cloud Run Job.
- Grant the Cloud Run Invoker role (`roles/run.invoker`) on the job.

**Cloud Run Job runtime service account**

- Needs permission to read invoice records from the database.
- Needs permission to create report files in Cloud Storage.
- Needs access to any required secrets.

Keep these permissions separate and grant only what each identity needs.

## Step 9 – Configure GitHub Actions

Once the application and job are working, automate image deployment.

The pipeline will be:

1. Developer pushes code to GitHub.
2. GitHub Actions starts.
3. GitHub authenticates to GCP using OIDC and Workload Identity Federation.
4. Docker builds the image.
5. The image is pushed to Artifact Registry.
6. Cloud Run Job is updated to use the new image.

The scheduled execution remains configured in Cloud Scheduler. Updating the job image does not mean the batch task runs immediately.

## Step 10 – Monitoring and verification

Use Cloud Logging to inspect application logs and errors.

Use Cloud Run Job execution history and Cloud Monitoring to check execution status, duration and resource usage.

Final checks:

- Job executes successfully when started manually.
- Invoice records are processed correctly.
- Report is saved in Cloud Storage.
- Job terminates after completion.
- Cloud Scheduler starts the job at the configured time.
- GitHub Actions can update the job image.

## Things to consider later

- Avoid processing the same invoice twice.
- Handle database connection failures.
- Configure appropriate retries.
- Check what happens when a previous execution is still running.
- Add email notification when reconciliation is completed or fails.

The main point is that Cloud Run Jobs are suitable for tasks that need to run, complete their work and stop. They do not need to stay available to receive requests.