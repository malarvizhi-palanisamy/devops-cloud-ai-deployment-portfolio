# Cloud Run Functions – Implementation Steps

I will first deploy and test the function manually. Once the event trigger works, I will configure GitHub Actions to automate future deployments.

## Step 1 – Prepare the Google Cloud project

1. Create or select a Google Cloud project.
2. Enable billing.
3. Select a region for the function.
4. Enable the required APIs:
   - Cloud Functions API
   - Cloud Run API
   - Eventarc API
   - Cloud Build API
   - Artifact Registry API
   - Cloud Storage API

Cloud Run Functions and the supporting services may incur charges depending on usage.

## Step 2 – Create a Cloud Storage bucket

1. Create a bucket to store invoice PDFs.
2. Choose a globally unique bucket name.
3. Select a suitable bucket location.
4. Keep the bucket private.

Example bucket name:

`company-invoice-uploads`

Whenever a new invoice is uploaded, Cloud Storage generates an event.

## Step 3 – Create the Python function

Create a project folder with the following files:

```text
invoice-function/
├── main.py
└── requirements.txt
```

In `main.py`:

```python
import functions_framework

@functions_framework.cloud_event
def process_invoice(cloud_event):

    data = cloud_event.data

    bucket_name = data["bucket"]
    file_name = data["name"]

    print("New invoice uploaded")
    print("Bucket:", bucket_name)
    print("File:", file_name)

    # Add invoice processing logic here later
```

In `requirements.txt`:

```text
functions-framework
```

The function receives the event information from Cloud Storage. For this example, it reads the bucket name and uploaded file name.

## Step 4 – Deploy the function

For the initial deployment, use the Google Cloud CLI.

```bash
gcloud functions deploy process-invoice \
  --gen2 \
  --runtime=python312 \
  --region=YOUR_REGION \
  --source=. \
  --entry-point=process_invoice \
  --trigger-bucket=YOUR_BUCKET_NAME
```

Replace the region and bucket name with your actual values.

During deployment:

- Cloud Build builds the function source.
- Artifact Registry stores the generated container image.
- Cloud Run Functions deploys the function.
- The Cloud Storage event trigger is configured.

Make sure the required service accounts and permissions are configured.

## Step 5 – Test the event trigger

1. Open the Cloud Storage bucket.
2. Upload a sample invoice PDF.
3. Open Cloud Logging.
4. Check the function execution logs.
5. Verify that the bucket name and uploaded file name appear.

Upload another invoice and check the logs again.

The same deployed function should execute for the second upload. There is no need to deploy it again.

## Step 6 – Configure GitHub Actions

After the manual deployment works, push the function source code to GitHub.

Configure Workload Identity Federation between GitHub Actions and Google Cloud.

The setup includes:

1. Create a Workload Identity Pool.
2. Create a provider for GitHub.
3. Restrict the provider to the intended GitHub repository.
4. Create a deployment service account.
5. Allow the GitHub identity to impersonate the deployment service account.
6. Grant the deployment account the required deployment and build permissions.

Do not store a service-account JSON key in GitHub.

Create a GitHub Actions workflow that performs these tasks:

1. Check out the repository.
2. Authenticate to Google Cloud using GitHub OIDC and WIF.
3. Set up the Google Cloud CLI.
4. Deploy the function using the `gcloud functions deploy` command.

When the deployment command runs, Cloud Build builds the source and Artifact Registry stores the generated image. A separate Docker build-and-push step is not required for this source-deployment approach.

## Step 7 – Check logs and monitoring

- Use Cloud Logging to check function execution details and errors.
- Use Cloud Monitoring to review available metrics.
- Check the function after uploading multiple test files.

## Step 8 – Final verification

- Uploading a PDF should trigger the function.
- The function should receive the correct bucket and file name.
- Uploading another PDF should invoke the same deployed function.
- Logs should be available in Cloud Logging.
- GitHub Actions should be able to deploy using WIF.
- No service-account JSON key should be stored in the repository.

## Next improvement

Currently, the function only reads the uploaded file details and writes them to the logs.

In the next version, I can add PDF text extraction, invoice validation and database storage.

One thing to remember: event delivery can be retried, so the same event may reach the function more than once. Before adding database updates or other actions, I should handle duplicate events safely.