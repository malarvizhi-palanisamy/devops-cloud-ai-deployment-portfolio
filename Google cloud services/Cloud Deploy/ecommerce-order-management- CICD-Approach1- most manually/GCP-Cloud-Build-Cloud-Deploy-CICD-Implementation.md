# GCP Cloud Build & Cloud Deploy – CI/CD Implementation

## 1. Project Overview

This project demonstrates an end-to-end CI/CD pipeline using Google Cloud services.

**Technologies used:**
- GitHub – Source code management
- Google Cloud Build – Continuous Integration (CI)
- Artifact Registry – Docker image storage
- Google Cloud Deploy – Continuous Deployment (CD)
- Cloud Run – Application deployment platform
- Skaffold – Rendering and deployment configuration

### Overall CI/CD Workflow

```text
Developer
   |
   v
GitHub (Push Code)
   |
   v
Cloud Build Trigger
   |
   v
Cloud Build
(Build Docker Image)
   |
   v
Artifact Registry
(Store Docker Image)
   |
   v
Cloud Deploy
(Create Release)
   |
   v
Skaffold
(Render Deployment Configuration)
   |
   v
Dev Environment
   |
   v
Stage Environment (Approval)
   |
   v
Prod Environment (Approval)
   |
   v
Cloud Run Services
```

---

# Part 1: CI – Continuous Integration (Google Cloud Build)

## 2. Purpose

Cloud Build automates the application build process whenever new code is pushed to GitHub.

It builds the Docker image and pushes it to Artifact Registry.

## 3. Implementation Steps

1. Push the application source code to GitHub.

2. Create a Docker repository in Artifact Registry to store container images.

3. Connect the GitHub repository to Google Cloud Build.
   - Create a repository connection.
   - Select the respective GitHub repository.

4. Create a Cloud Build trigger.
   - Select the connected GitHub repository.
   - Configure the trigger event as **Push to a branch**.
   - Configure the required branch and build configuration.

5. Configure IAM permissions for the Cloud Build service account.
   - Grant Artifact Registry Writer (`roles/artifactregistry.writer`) permission.
   - This allows Cloud Build to push Docker images to Artifact Registry.

6. Push new code to GitHub.

7. Cloud Build automatically:
   - Starts the build.
   - Executes the Docker build process.
   - Creates the container image.
   - Pushes the image to Artifact Registry.

**CI Result:** A new Docker image is available in Artifact Registry.

---

# Part 2: CD – Continuous Deployment (Google Cloud Deploy)

## 4. Purpose

Google Cloud Deploy manages the application deployment process across multiple environments.

In this project, the application is deployed through three environments:

- Dev
- Stage
- Prod

Cloud Deploy uses Skaffold configuration to render and deploy the application.

## 5. Deployment Configuration Files

Create the following directory structure in the root project folder:

```text
root/
│
├── deployment/
│   ├── clouddeploy.yaml
│   ├── service.yaml
│   ├── service-dev.yaml
│   ├── service-stage.yaml
│   └── service-prod.yaml
│
└── skaffold.yaml
```

### Purpose of Each File

| File | Purpose |
|---|---|
| clouddeploy.yaml | Defines the Cloud Deploy delivery pipeline and targets (Dev, Stage, Prod). |
| service.yaml | Base Cloud Run service configuration. |
| service-dev.yaml | Cloud Run configuration for Dev. |
| service-stage.yaml | Cloud Run configuration for Stage. |
| service-prod.yaml | Cloud Run configuration for Prod. |
| skaffold.yaml | Defines how to render and deploy the application using the selected manifests. |

**Note:** Environment-specific service files are one way to organize deployment configurations. A single service configuration with environment-specific values is also possible.

## 6. Create a Delivery Pipeline in Cloud Deploy

The delivery pipeline can be created manually through the Google Cloud Console or declaratively using `clouddeploy.yaml`.

Implementation steps:

1. Open Google Cloud Deploy.
2. Create a delivery pipeline.
3. Configure three targets:
   - Dev
   - Stage
   - Prod
4. Select Cloud Run as the deployment platform.
5. Enable the **Require approval** option for Stage and Prod.
6. Save the delivery pipeline.

## 7. Configure IAM Permissions

Grant the required IAM permissions to the respective service accounts.

| Service account | Required permission |
|---|---|
| Cloud Deploy execution service account | Artifact Registry Reader |
| Cloud Deploy execution service account | Required Cloud Run deployment permissions |
| Cloud Deploy execution service account | Service Account User on the Cloud Run runtime service account, when required |

Important roles:

- `roles/artifactregistry.reader` – Allows access to pull container images.
- `roles/run.admin` – Allows Cloud Run service administration.
- `roles/iam.serviceAccountUser` – Allows the deployment identity to act as the runtime service account, when required.

The exact permissions depend on the deployment configuration and the identities used.

## 8. Create a Release in Cloud Deploy

A release represents a version of the application prepared for deployment.

Implementation steps:

1. Open the Cloud Deploy delivery pipeline.
2. Select **Create Release**.
3. Provide a release name.
4. Select the source directory containing `skaffold.yaml` and the deployment manifests.
5. Select the Docker image from Artifact Registry.
6. Configure image substitution/mapping to match the image alias defined in Skaffold or the manifests.
7. Create the release.

### What happens during release creation?

1. Cloud Deploy reads the Skaffold configuration.
2. Skaffold identifies the deployment manifests.
3. Rendering prepares the final deployment configuration.
4. Cloud Deploy stores the rendered configuration as a release artifact.
5. The release becomes available for deployment.

**Important:**

- Release = Application version prepared for deployment.
- Rendering = Preparing the final deployment configuration.
- Rollout = Deploying a release to a particular target.

## 9. Deploy the Release to Different Environments

### Step 1: Deploy to Dev

1. Open the delivery pipeline.
2. Select the release.
3. Promote the release to Dev.
4. Cloud Deploy creates a rollout.
5. Wait for the rollout to complete successfully.
6. Open the Cloud Run service URL.
7. Verify that the application is working correctly.

### Step 2: Promote to Stage

1. Open the delivery pipeline.
2. Select the release.
3. Promote the release from Dev to Stage.
4. Since Stage requires approval, the rollout waits for manual approval.
5. Review the deployment.
6. Approve the rollout.
7. Verify the Stage Cloud Run service URL.

### Step 3: Promote to Prod

1. Promote the release from Stage to Prod.
2. Since Prod requires approval, the rollout waits for manual approval.
3. Review the deployment.
4. Approve the rollout.
5. Verify the production Cloud Run service URL.

**CD Result:** The same application release is deployed across Dev, Stage and Prod environments with controlled approvals.

---

# Part 3: Issues Faced and Resolved

## 10. Issue: Dev Rollout Failed Due to Incorrect Deployment Configuration

### Problem

When I initially deployed my application using Google Cloud Deploy, the Dev rollout failed because the release was using an unexpected Skaffold configuration and manifest instead of my intended source files.

The rendered manifest did not specify the application's listening port. As a result, Cloud Run used its default port 8080, whereas my FastAPI application was listening on port 8000.

### How I Identified the Issue

1. Checked the Cloud Run logs.
2. Inspected the Cloud Deploy release artifacts.
3. Checked the rendered deployment manifest.
4. Identified the mismatch in the release source directory and image mapping.

### Resolution

1. Corrected the release source directory.
2. Fixed the image mapping.
3. Updated the Cloud Run service configuration with the correct application port (8000).
4. Created a new release.
5. Verified the newly rendered manifest.
6. Promoted the corrected release.

### Result

The Dev deployment was successful, and the application became accessible through the Cloud Run service URL.

---

# Part 4: Important Concepts and Definitions

## 11. CI/CD Concepts

| Concept | Simple Explanation |
|---|---|
| Cloud Build | Builds the Docker image automatically. |
| Artifact Registry | Stores Docker images. |
| Cloud Deploy | Manages application deployments across environments. |
| Delivery Pipeline | Defines the deployment flow between environments. |
| Target | Represents an environment such as Dev, Stage or Prod. |
| Release | A version of the application prepared for deployment. |
| Rollout | The actual deployment of a release to a target. |
| Approval | Manual permission required before a rollout proceeds. |
| Skaffold | Tool that manages rendering and deployment configuration. |
| Manifest | A configuration file describing the resources to deploy. |
| Rendering | Preparing the final deployment configuration. |

## 12. Important Differences

### Build vs Render vs Deploy

- **Build:** Creates the Docker image.
- **Render:** Prepares the final deployment configuration.
- **Deploy:** Applies the configuration to the target environment.

### Cloud Build vs Cloud Deploy

| Cloud Build | Cloud Deploy |
|---|---|
| Handles CI. | Handles CD. |
| Builds Docker images. | Manages application releases and rollouts. |
| Pushes images to Artifact Registry. | Deploys images to target environments. |
| Uses build triggers. | Uses delivery pipelines and targets. |

### Release vs Rollout

- **Release:** A version of the application prepared for deployment.
- **Rollout:** Deploys that release to a specific environment.

One release can have multiple rollouts across different environments.

---

# 13. Final Summary

The complete CI/CD implementation works as follows:

1. Developer pushes code to GitHub.
2. Cloud Build trigger automatically starts the build.
3. Cloud Build creates the Docker image.
4. Artifact Registry stores the image.
5. Cloud Deploy creates a release using the deployment configuration.
6. Skaffold renders the deployment manifests.
7. Cloud Deploy deploys the release to Dev.
8. After successful verification, the release is promoted to Stage.
9. Manual approval is obtained for Stage.
10. The release is promoted to Prod after manual approval.
11. Verify the application through the respective Cloud Run service URLs.

**Final takeaway:**

Cloud Build automates the application build and image publishing process, whereas Cloud Deploy manages controlled application releases and deployments across multiple environments.
