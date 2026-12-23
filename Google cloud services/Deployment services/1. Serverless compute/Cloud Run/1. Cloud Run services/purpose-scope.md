# Cloud Run Services – Purpose and Scope

## 1. Purpose

This implementation demonstrates how to build, publish and deploy a containerized application to **Google Cloud Run** through an automated CI/CD pipeline.

The application source code is maintained in GitHub. GitHub Actions builds the container image, authenticates to Google Cloud using **GitHub OpenID Connect (OIDC) and Workload Identity Federation (WIF)**, pushes the image to Artifact Registry and deploys it to a Cloud Run service.

After deployment, Cloud Logging collects application logs and Cloud Monitoring observes application metrics. A CPU-utilization alert policy sends an email notification when the configured threshold is exceeded. A Cloud Logging sink exports selected log entries to a Cloud Storage bucket.

## 2. Suitable applications and use cases

Cloud Run Services are suitable for containerized applications that respond to HTTP requests and can run in a managed, autoscaling environment.

| Application type | Purpose | Example use cases |
|---|---|---|
| Web applications | Host containerized web applications and web frontends | Business portals, customer dashboards, internal tools |
| REST APIs | Provide HTTP endpoints for frontend applications and other systems | User APIs, product APIs, integration APIs |
| Microservices | Run independently deployable and scalable application services | Order service, payment service, notification service |
| Backend services | Host containerized application logic without managing VM operating systems or Kubernetes clusters | Authentication APIs, document-processing APIs, application backends |

### When Cloud Run Services are a good fit

- The application can be packaged into a container.
- The application handles HTTP requests.
- The workload benefits from managed infrastructure and automatic scaling.
- The application is designed to be stateless, or stores persistent state in external services.
- Separate application components need independent deployment and scaling.

> A single Cloud Run service can run a modular monolithic application. Multiple Cloud Run services can be used for microservices when each service has a clear responsibility and can be deployed independently.

## 3. Scope of this implementation

This architecture covers:

1. Maintaining application source code in a GitHub repository.
2. Creating a Docker image using GitHub Actions.
3. Connecting GitHub Actions to Google Cloud using GitHub OIDC and Workload Identity Federation.
4. Avoiding long-lived service-account JSON keys in GitHub.
5. Publishing versioned container images to Artifact Registry.
6. Deploying the container image to a Cloud Run service.
7. Collecting application and platform logs in Cloud Logging.
8. Monitoring Cloud Run CPU utilization using Cloud Monitoring.
9. Sending an email notification when a configured CPU alert condition is met.
10. Exporting selected Cloud Logging entries to Cloud Storage using a Log Router sink.

### Out of scope

- Designing the internal business logic of a production application.
- Building a complete multi-environment promotion strategy.
- Implementing a full microservices domain or service-to-service API design.
- Building a real-time log streaming or custom log analytics platform.

## 4. Architecture flow

![Cloud Run Services architecture](architecture.png)

**CI/CD flow**

Application code → GitHub repository → GitHub Actions → GitHub OIDC / Workload Identity Federation → Artifact Registry → Cloud Run service.

**Monitoring and alerting flow**

Cloud Run metrics → Cloud Monitoring alert policy → Email notification channel.

**Log retention flow**

Cloud Run application logs → Cloud Logging → Log Router sink → Cloud Storage bucket.

## 5. Services and their purpose

| Service / component | Purpose in this architecture |
|---|---|
| GitHub | Hosts the application source code, Dockerfile and workflow configuration. |
| GitHub Actions | Automates the build, image publishing and deployment workflow. |
| GitHub OpenID Connect (OIDC) | Provides a short-lived identity token to the GitHub Actions workflow. |
| Workload Identity Federation (WIF) | Establishes trust with GitHub OIDC and provides short-lived Google Cloud credentials without storing a service-account key. |
| IAM | Controls which identities can build, publish images and deploy the Cloud Run service. |
| Artifact Registry | Stores versioned Docker container images. |
| Cloud Run Services | Runs the containerized web application, REST API or microservice as a managed service. |
| Cloud Logging | Collects application logs and relevant platform logs. |
| Cloud Monitoring | Collects metrics and evaluates alert policies. |
| Email notification channel | Sends email when the configured monitoring alert policy is triggered. |
| Cloud Logging Log Router sink | Filters and routes selected log entries to a supported destination. |
| Cloud Storage | Stores exported log objects for retention and later analysis. |

## 6. Important design considerations

- **WIF trust restrictions:** Restrict the identity provider to the intended GitHub repository. For production, also restrict the trusted branch or protected GitHub environment where appropriate.
- **Separate identities:** Use a deployment service account for GitHub Actions and a separate runtime service account for the Cloud Run application.
- **Least privilege:** Grant only the permissions required to build, push and deploy. Avoid broad project-level permissions where narrower resource-level permissions are possible.
- **Container behaviour:** The application must listen on the port provided through the `PORT` environment variable and bind to `0.0.0.0`.
- **Stateless design:** Do not rely on a Cloud Run container's local writable filesystem for durable application data.
- **CPU alerting:** Confirm the relevant Cloud Run CPU metric in Metrics Explorer before configuring the alert. Select a suitable threshold, aggregation window and evaluation duration based on the workload.
- **Log export:** Cloud Logging routes matching entries to Cloud Storage through a sink. Export delivery is managed and is not a real-time file-streaming mechanism.
- **Independent paths:** CPU alerting and log export are separate monitoring paths. A CPU threshold breach does not itself trigger the log sink.
- **Cost and retention:** Review Cloud Run, Artifact Registry, Cloud Storage and Monitoring costs, and configure suitable bucket retention or lifecycle policies.

## 7. Expected outcome

A repeatable GitHub-to-Cloud-Run deployment workflow with keyless GitHub-to-Google authentication, versioned container images, application logging, CPU threshold email alerting and selected log export to Cloud Storage.
