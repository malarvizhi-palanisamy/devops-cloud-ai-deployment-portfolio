resource "google_artifact_registry_repository" "library_app" {
  location      = var.region
  repository_id = "library-management"
  description   = "Docker images for Library Management microservices"
  format        = "DOCKER"

  depends_on = [
    google_project_service.required_apis
  ]
}