
# GKE Node Service Account
resource "google_service_account" "gke_nodes" {
  account_id   = "library-gke-nodes"
  display_name = "Library GKE Node Service Account"
  description  = "Identity used by GKE worker nodes"
}

# Cloud Build Service Account
resource "google_service_account" "cloud_build" {
  account_id   = "library-cloud-build"
  display_name = "Library Cloud Build Service Account"
  description  = "Identity used by Cloud Build for CI operations"
}

# Cloud Deploy Execution Service Account
resource "google_service_account" "cloud_deploy" {
  account_id   = "library-cloud-deploy"
  display_name = "Library Cloud Deploy Service Account"
  description  = "Identity used to execute application deployments"
}

# Book Service Google Cloud Service Account
resource "google_service_account" "book_service" {
  account_id   = "book-service-gsa"
  display_name = "Book Service Google Cloud Service Account"
  description  = "Identity used by Book Service to access Google Cloud resources"
}


# GKE Node Service Account - Basic GKE permissions
resource "google_project_iam_member" "gke_node_permissions" {
  project = var.project_id
  role    = "roles/container.defaultNodeServiceAccount"
  member  = "serviceAccount:${google_service_account.gke_nodes.email}"
}

# GKE Node Service Account - Pull Docker images
resource "google_artifact_registry_repository_iam_member" "gke_node_artifact_reader" {
  project    = var.project_id
  location   = google_artifact_registry_repository.library_app.location
  repository = google_artifact_registry_repository.library_app.name
  role       = "roles/artifactregistry.reader"
  member     = "serviceAccount:${google_service_account.gke_nodes.email}"
}


# Cloud Build - Push images to Artifact Registry
resource "google_artifact_registry_repository_iam_member" "cloud_build_writer" {
  project    = var.project_id
  location   = google_artifact_registry_repository.library_app.location
  repository = google_artifact_registry_repository.library_app.name

  role   = "roles/artifactregistry.writer"
  member = "serviceAccount:${google_service_account.cloud_build.email}"
}

# Cloud Build - Create Cloud Deploy releases
resource "google_project_iam_member" "cloud_build_deployer" {
  project = var.project_id
  role    = "roles/clouddeploy.releaser"
  member  = "serviceAccount:${google_service_account.cloud_build.email}"
}

# Cloud Build - Write build logs
resource "google_project_iam_member" "cloud_build_logging" {
  project = var.project_id
  role    = "roles/logging.logWriter"
  member  = "serviceAccount:${google_service_account.cloud_build.email}"
}


# Cloud Deploy - Run deployment jobs
resource "google_project_iam_member" "cloud_deploy_job_runner" {
  project = var.project_id
  role    = "roles/clouddeploy.jobRunner"
  member  = "serviceAccount:${google_service_account.cloud_deploy.email}"
}

# Cloud Deploy - Deploy applications to GKE
resource "google_project_iam_member" "cloud_deploy_gke_developer" {
  project = var.project_id
  role    = "roles/container.developer"
  member  = "serviceAccount:${google_service_account.cloud_deploy.email}"
}


# Book Service - Read objects from its test bucket
resource "google_storage_bucket_iam_member" "book_storage_reader" {
  bucket = google_storage_bucket.book_service_test.name
  role   = "roles/storage.objectViewer"
  member = "serviceAccount:${google_service_account.book_service.email}"
}


# Allow Book Service Kubernetes Service Account
# to impersonate its Google Cloud Service Account

resource "google_service_account_iam_member" "book_workload_identity" {
  service_account_id = google_service_account.book_service.name

  role = "roles/iam.workloadIdentityUser"

  member = "serviceAccount:${var.project_id}.svc.id.goog[dev/book-ksa]"
}

# Cloud Build - Allow using Cloud Deploy execution service account
resource "google_service_account_iam_member" "cloud_build_deploy_act_as" {
  service_account_id = google_service_account.cloud_deploy.name

  role   = "roles/iam.serviceAccountUser"
  member = "serviceAccount:${google_service_account.cloud_build.email}"
}

# Cloud Deploy Service Agent - Use execution service account
resource "google_service_account_iam_member" "cloud_deploy_agent_act_as" {
  service_account_id = google_service_account.cloud_deploy.name

  role = "roles/iam.serviceAccountUser"

  member = "serviceAccount:service-625484093154@gcp-sa-clouddeploy.iam.gserviceaccount.com"
}

# Cloud Build - Read source archives from Cloud Storage
resource "google_project_iam_member" "cloud_build_storage_reader" {
  project = var.project_id
  role    = "roles/storage.objectViewer"
  member  = "serviceAccount:${google_service_account.cloud_build.email}"
}

# Production Book Service Google Cloud Service Account
resource "google_service_account" "book_service_prod" {
  account_id   = "book-service-gsa-prod"
  display_name = "Production Book Service Google Cloud Service Account"
  description  = "Identity used by the production Book Service"
}

# Allow Production Book Kubernetes Service Account
# to impersonate its Google Cloud Service Account
resource "google_service_account_iam_member" "book_workload_identity_prod" {
  service_account_id = google_service_account.book_service_prod.name

  role = "roles/iam.workloadIdentityUser"

  member = "serviceAccount:${var.project_id}.svc.id.goog[prod/book-ksa-prod]"
}

# Allow the GitHub Cloud Build trigger creator
# to use the custom Cloud Build service account

resource "google_service_account_iam_member" "github_trigger_act_as" {
  service_account_id = google_service_account.cloud_build.name

  role   = "roles/iam.serviceAccountUser"
  member = "user:sanjana221197@gmail.com"
}

# Custom role to allow Cloud Build to create
# the Cloud Deploy artifact bucket
resource "google_project_iam_custom_role" "cloud_build_bucket_creator" {
  role_id     = "cloudBuildBucketCreator"
  title       = "Cloud Build Bucket Creator"
  description = "Allows Cloud Build to create Cloud Deploy artifact buckets"

  permissions = [
    "storage.buckets.create",
    "storage.buckets.list"
  ]

  stage = "GA"
}

resource "google_project_iam_member" "cloud_build_bucket_creator" {
  project = var.project_id
  role    = google_project_iam_custom_role.cloud_build_bucket_creator.name
  member  = "serviceAccount:${google_service_account.cloud_build.email}"
}

# Allow Cloud Build to upload source archives
# into the Cloud Deploy artifact bucket
resource "google_storage_bucket_iam_member" "cloud_build_deploy_bucket_writer" {
  bucket = "a2c09daae6e0476384f0f286d491e0f9_clouddeploy"

  role = "roles/storage.objectCreator"

  member = "serviceAccount:${google_service_account.cloud_build.email}"
}

# Allow Cloud Build to view Cloud Deploy artifact bucket metadata
resource "google_storage_bucket_iam_member" "cloud_build_deploy_bucket_viewer" {
  bucket = "a2c09daae6e0476384f0f286d491e0f9_clouddeploy"

  role   = "roles/storage.bucketViewer"
  member = "serviceAccount:${google_service_account.cloud_build.email}"
}

