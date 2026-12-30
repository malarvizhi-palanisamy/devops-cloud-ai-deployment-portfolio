# Cloud Build GitHub Push Trigger
resource "google_cloudbuild_trigger" "library_trigger" {
  project     = var.project_id
  name        = "library-management-trigger"
  description = "Build and deploy library microservices from GitHub"
  location    = var.region

  repository_event_config {
    repository = "projects/devops-project1-512907/locations/us-central1/connections/github-library-connection/repositories/malarvizhi-palanisamy-devops-cloud-ai-deployment-portfolio"

    push {
      branch = "^main$"
    }
  }

  # Build configuration path relative to GitHub repository root
  filename = "Google cloud services/GKE/library-management-gke/cloudbuild.yaml"

  # Reuse existing Cloud Build service account
  service_account = google_service_account.cloud_build.id

  # Trigger only for changes within this GKE project
  included_files = [
    "Google cloud services/GKE/library-management-gke/**"
  ]
}