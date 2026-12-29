
# Test bucket for GKE Workload Identity
resource "google_storage_bucket" "book_service_test" {
  name     = "${var.project_id}-book-wif-test"
  location = var.region

  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"

  force_destroy = false

  depends_on = [
    google_project_service.required_apis
  ]
}
