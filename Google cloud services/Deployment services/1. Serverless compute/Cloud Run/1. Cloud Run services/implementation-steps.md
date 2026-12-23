# Cloud Run Services – Implementation Steps

This guide describes how to implement the GitHub Actions → Artifact Registry → Cloud Run deployment pipeline with Workload Identity Federation, monitoring, email alerting and Cloud Storage log export.

> **Important:** This is an implementation guide. Mark the project as completed in the portfolio only after the deployment and validation steps have been performed successfully.

## 1. Prerequisites

- A Google Cloud project with billing enabled.
- Permission to enable APIs, create service accounts and IAM bindings, create Artifact Registry repositories, deploy Cloud Run services, configure Monitoring alert policies, create Logging sinks and create Cloud Storage buckets.
- A GitHub repository containing the application source code and a Dockerfile.
- An HTTP application that listens on `0.0.0.0` and the port supplied through the `PORT` environment variable.
- Google Cloud CLI installed and authenticated for the initial one-time setup.

Use your own values for the following placeholders:

```bash
PROJECT_ID="your-project-id"
REGION="us-central1"
REPOSITORY="app-images"
SERVICE_NAME="my-cloud-run-app"
IMAGE_NAME="my-cloud-run-app"

GITHUB_OWNER="your-github-owner-or-organization"
GITHUB_REPO="your-repository-name"

POOL_ID="github-pool"
PROVIDER_ID="github-provider"
DEPLOY_SA="github-deployer"
RUNTIME_SA="cloud-run-runtime"
```

Set the active project:

```bash
gcloud config set project "$PROJECT_ID"
```

## 2. Enable the required Google Cloud APIs

```bash
gcloud services enable \
  run.googleapis.com \
  artifactregistry.googleapis.com \
  iam.googleapis.com \
  iamcredentials.googleapis.com \
  sts.googleapis.com \
  logging.googleapis.com \
  monitoring.googleapis.com \
  storage.googleapis.com \
  cloudresourcemanager.googleapis.com \
  --project="$PROJECT_ID"
```

## 3. Create an Artifact Registry repository

Create a regional Docker repository for the container images:

```bash
gcloud artifacts repositories create "$REPOSITORY" \
  --repository-format=docker \
  --location="$REGION" \
  --description="Docker images for Cloud Run deployments" \
  --project="$PROJECT_ID"
```

The image URI format is:

```text
REGION-docker.pkg.dev/PROJECT_ID/REPOSITORY/IMAGE_NAME:TAG
```

Use a unique tag such as the Git commit SHA rather than relying only on `latest`.

## 4. Create deployment and runtime service accounts

Use separate service accounts for deployment and application runtime:

```bash
gcloud iam service-accounts create "$DEPLOY_SA" \
  --project="$PROJECT_ID"

gcloud iam service-accounts create "$RUNTIME_SA" \
  --project="$PROJECT_ID"

DEPLOY_SA_EMAIL="$DEPLOY_SA@$PROJECT_ID.iam.gserviceaccount.com"
RUNTIME_SA_EMAIL="$RUNTIME_SA@$PROJECT_ID.iam.gserviceaccount.com"
```

The GitHub deployment identity needs permission to deploy Cloud Run and publish images. The runtime identity is used by the application after it starts.

Example starting role bindings (review and scope these permissions according to your environment):

```bash
gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:$DEPLOY_SA_EMAIL" \
  --role="roles/run.admin"

gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:$DEPLOY_SA_EMAIL" \
  --role="roles/artifactregistry.writer"

gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:$DEPLOY_SA_EMAIL" \
  --role="roles/iam.serviceAccountUser"
```

For a tighter production setup, grant Artifact Registry permissions at repository level where supported and review whether the deployer needs project-level Cloud Run Admin. The deployer must be allowed to attach the runtime service account to the Cloud Run service.

## 5. Configure Workload Identity Federation for GitHub OIDC

GitHub Actions uses OIDC to obtain an identity token. Google Cloud Workload Identity Federation validates that token and allows the workflow to obtain short-lived Google Cloud credentials.

### 5.1 Create a Workload Identity Pool

```bash
gcloud iam workload-identity-pools create "$POOL_ID" \
  --project="$PROJECT_ID" \
  --location="global" \
  --display-name="GitHub Actions Pool"
```

Get the pool resource name:

```bash
POOL_NAME=$(gcloud iam workload-identity-pools describe "$POOL_ID" \
  --project="$PROJECT_ID" \
  --location="global" \
  --format="value(name)")
```

### 5.2 Create the GitHub OIDC provider

```bash
gcloud iam workload-identity-pools providers create-oidc "$PROVIDER_ID" \
  --project="$PROJECT_ID" \
  --location="global" \
  --workload-identity-pool="$POOL_ID" \
  --display-name="GitHub OIDC Provider" \
  --issuer-uri="https://token.actions.githubusercontent.com" \
  --attribute-mapping="google.subject=assertion.sub,attribute.repository=assertion.repository,attribute.ref=assertion.ref" \
  --attribute-condition="assertion.repository == '$GITHUB_OWNER/$GITHUB_REPO'"
```

The attribute condition restricts trust to the specified GitHub repository. For production, consider restricting the trusted branch or GitHub environment as well.

### 5.3 Allow the GitHub identity to impersonate the deployment service account

```bash
gcloud iam service-accounts add-iam-policy-binding "$DEPLOY_SA_EMAIL" \
  --project="$PROJECT_ID" \
  --role="roles/iam.workloadIdentityUser" \
  --member="principalSet://iam.googleapis.com/$POOL_NAME/attribute.repository/$GITHUB_OWNER/$GITHUB_REPO"
```

Get the full provider resource name:

```bash
gcloud iam workload-identity-pools providers describe "$PROVIDER_ID" \
  --project="$PROJECT_ID" \
  --location="global" \
  --workload-identity-pool="$POOL_ID" \
  --format="value(name)"
```

Save this complete resource name for the GitHub Actions configuration. It includes the **Google Cloud project number**, not the project ID.

## 6. Prepare the application and Dockerfile

Example Dockerfile for a Python FastAPI application:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PORT=8080

CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT}"]
```

Adapt the base image, dependencies and startup command to your application. Do not copy passwords, API keys or service-account files into the Docker image.

## 7. Configure GitHub Actions variables

In the GitHub repository, navigate to:

**Settings → Secrets and variables → Actions → Variables**

Add these repository variables:

| Variable | Value |
|---|---|
| `GCP_PROJECT_ID` | Google Cloud project ID |
| `GCP_REGION` | Cloud Run and Artifact Registry region |
| `GCP_WIF_PROVIDER` | Full Workload Identity Provider resource name |
| `GCP_DEPLOY_SERVICE_ACCOUNT` | Deployment service-account email |
| `AR_REPOSITORY` | Artifact Registry repository name |
| `CLOUD_RUN_SERVICE` | Cloud Run service name |

These values are identifiers, not private keys. Do not create or store a service-account JSON key for this workflow.

## 8. Create the GitHub Actions workflow

Create this file in the repository:

```text
.github/workflows/deploy-cloud-run.yml
```

Example workflow:

```yaml
name: Build and deploy to Cloud Run

on:
  push:
    branches: ["main"]

permissions:
  contents: read
  id-token: write

env:
  REGION: ${{ vars.GCP_REGION }}
  PROJECT_ID: ${{ vars.GCP_PROJECT_ID }}
  REPOSITORY: ${{ vars.AR_REPOSITORY }}
  SERVICE: ${{ vars.CLOUD_RUN_SERVICE }}
  IMAGE: my-cloud-run-app

jobs:
  deploy:
    runs-on: ubuntu-latest

    steps:
      - name: Check out source
        uses: actions/checkout@v4

      - name: Authenticate to Google Cloud using WIF
        uses: google-github-actions/auth@v2
        with:
          workload_identity_provider: ${{ vars.GCP_WIF_PROVIDER }}
          service_account: ${{ vars.GCP_DEPLOY_SERVICE_ACCOUNT }}

      - name: Set up gcloud
        uses: google-github-actions/setup-gcloud@v2

      - name: Configure Docker for Artifact Registry
        run: |
          gcloud auth configure-docker \
            ${{ vars.GCP_REGION }}-docker.pkg.dev --quiet

      - name: Build and push image
        run: |
          IMAGE_URI="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPOSITORY}/${IMAGE}:${GITHUB_SHA}"
          docker build -t "$IMAGE_URI" .
          docker push "$IMAGE_URI"
          echo "IMAGE_URI=$IMAGE_URI" >> "$GITHUB_ENV"

      - name: Deploy to Cloud Run
        run: |
          gcloud run deploy "$SERVICE" \
            --image="$IMAGE_URI" \
            --region="$REGION" \
            --project="$PROJECT_ID" \
            --platform=managed \
            --service-account="${{ vars.GCP_RUNTIME_SERVICE_ACCOUNT }}" \
            --allow-unauthenticated
```

If using the workflow above, also add `GCP_RUNTIME_SERVICE_ACCOUNT` as a repository variable with the runtime service-account email.

Use `--allow-unauthenticated` only if the application is intended to be publicly accessible. For a private service, configure authenticated invocation instead.

For production workflows, pin third-party GitHub Actions to reviewed commit SHAs and consider protected GitHub environments with approval requirements.

## 9. Verify the Cloud Run deployment

1. Push a code change to the configured GitHub branch.
2. Open the repository's **Actions** tab.
3. Confirm that the workflow authenticates using WIF, builds the Docker image, pushes it to Artifact Registry and deploys it.
4. Open Artifact Registry and confirm that the image tagged with the Git commit SHA exists.
5. Open Cloud Run and confirm that the latest revision is ready and receiving traffic.
6. Open the Cloud Run URL and test the application's endpoints.
7. Review the service configuration, including runtime service account, CPU, memory, concurrency, minimum and maximum instances, timeout and ingress settings.

## 10. Export Cloud Run logs to Cloud Storage

Cloud Run application logs written to `stdout` and `stderr` are integrated with Cloud Logging.

### 10.1 Create a Cloud Storage bucket

Choose a bucket name that is globally unique:

```bash
gcloud storage buckets create gs://YOUR_LOG_BUCKET \
  --location=YOUR_BUCKET_LOCATION \
  --project="$PROJECT_ID"
```

### 10.2 Create a Cloud Logging sink

Example filter for a specific Cloud Run service:

```bash
gcloud logging sinks create cloud-run-to-gcs \
  storage.googleapis.com/YOUR_LOG_BUCKET \
  --log-filter='resource.type="cloud_run_revision" AND resource.labels.service_name="YOUR_SERVICE_NAME"' \
  --project="$PROJECT_ID"
```

The command returns a sink writer identity. Grant that exact writer identity permission to create objects in the destination bucket (commonly `roles/storage.objectCreator` at bucket level).

Then:

1. Generate application traffic.
2. Open Logging → Log Router and inspect the sink.
3. Confirm that the filter matches the intended Cloud Run logs.
4. Wait for the managed export delivery.
5. Verify that log objects appear in the Cloud Storage bucket.

Cloud Logging exports are delivered on a managed schedule; this is not a real-time log file stream.

## 11. Configure Cloud Monitoring CPU alerting and email notifications

1. Open **Monitoring → Alerting → Edit notification channels** in Google Cloud Console.
2. Create an Email notification channel and verify the recipient address.
3. Open **Metrics Explorer**.
4. Find and confirm the Cloud Run CPU utilization metric available for the deployed service and selected resource type.
5. Create an alert policy using that metric.
6. Filter the policy to the intended Cloud Run service or revision where appropriate.
7. Configure the threshold, aggregation window and evaluation duration based on the workload's normal CPU behaviour.
8. Attach the verified email notification channel.
9. Save the policy and inspect its status.
10. Test the alert using a controlled workload or a suitable test policy, then verify that the email notification is received.

The exact metric and aggregation options should be confirmed in Metrics Explorer for the deployed resource. Do not assume one threshold is suitable for every application.

**Important:** CPU alerting and log export are independent. Cloud Monitoring sends the email when the alert policy condition is met. The Cloud Logging sink exports matching log entries to Cloud Storage independently of the alert.

## 12. End-to-end validation checklist

- [ ] A push to the selected GitHub branch starts the workflow.
- [ ] GitHub Actions obtains short-lived Google credentials through OIDC and WIF.
- [ ] No service-account JSON key is stored in GitHub.
- [ ] The Docker image is pushed to the intended Artifact Registry repository.
- [ ] A new Cloud Run revision becomes ready.
- [ ] The application URL and endpoints respond as expected.
- [ ] Application logs are visible in Cloud Logging.
- [ ] The Cloud Logging sink has the correct filter and destination.
- [ ] The sink writer identity can write to the Cloud Storage bucket.
- [ ] Exported log objects appear in Cloud Storage after the delivery interval.
- [ ] The Monitoring alert policy uses the intended CPU metric and threshold.
- [ ] The email notification channel is verified and receives a test alert.

## 13. Security and operational recommendations

- Use separate deployment and runtime service accounts.
- Apply least-privilege IAM permissions.
- Restrict the WIF provider to the intended GitHub repository and trusted branch/environment.
- Do not store long-lived service-account keys in GitHub.
- Store application secrets in Secret Manager and grant access only to the runtime identity that needs them.
- Avoid logging passwords, tokens, personal information or other sensitive data.
- Configure Cloud Storage bucket access, retention and lifecycle policies.
- Review Cloud Run scaling, CPU, memory and concurrency settings.
- Review costs for Cloud Run, Artifact Registry, Cloud Storage and Monitoring.

## 14. Troubleshooting

| Issue | What to check |
|---|---|
| WIF authentication fails | Provider resource name, project number, issuer URI, attribute mapping/condition, GitHub repository claim, `id-token: write` permission and service-account impersonation binding |
| Artifact Registry push is denied | Deployment service-account permissions and correct regional Docker hostname |
| Cloud Run deployment is denied | Cloud Run deployment permissions and permission to attach the runtime service account |
| Cloud Run revision fails to start | Container logs, startup command, listening address, `PORT` variable, memory and CPU |
| Email alert does not arrive | Alert condition, verified notification channel, policy configuration and incident status |
| No objects appear in Cloud Storage | Sink filter, destination, sink writer permissions, matching log entries and export delivery delay |

## 15. Evidence to add to the GitHub project

After successful implementation, capture and add evidence for:

- Successful GitHub Actions workflow run.
- Container image and tag in Artifact Registry.
- Healthy Cloud Run service and revision.
- Application logs in Cloud Logging.
- CPU alert policy and verified email notification.
- Cloud Logging sink configuration.
- Exported log objects in Cloud Storage.

Only describe the pipeline as implemented after these checks have been completed.
