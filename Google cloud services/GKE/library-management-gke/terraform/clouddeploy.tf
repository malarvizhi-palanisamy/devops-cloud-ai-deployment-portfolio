# Cloud Deploy - Development Target
resource "google_clouddeploy_target" "dev" {
  project     = var.project_id
  location    = var.region
  name        = "library-dev"
  description = "Development deployment target"

  gke {
    cluster = google_container_cluster.library_gke.id
  }

  require_approval = false

  execution_configs {
    usages = ["RENDER", "DEPLOY"]

    service_account = google_service_account.cloud_deploy.email
  }
}

# Cloud Deploy - Production Target
resource "google_clouddeploy_target" "prod" {
  project     = var.project_id
  location    = var.region
  name        = "library-prod"
  description = "Production deployment target"

  gke {
    cluster = google_container_cluster.library_gke.id
  }

  require_approval = true

  execution_configs {
    usages = ["RENDER", "DEPLOY"]

    service_account = google_service_account.cloud_deploy.email
  }
}

# Cloud Deploy - Delivery Pipeline
resource "google_clouddeploy_delivery_pipeline" "library" {
  project     = var.project_id
  location    = var.region
  name        = "library-management-pipeline"
  description = "Library Management deployment pipeline"

  serial_pipeline {
    stages {
      target_id = google_clouddeploy_target.dev.name
      profiles  = ["dev"]
    }

    stages {
      target_id = google_clouddeploy_target.prod.name
      profiles  = ["prod"]
    }
  }
}