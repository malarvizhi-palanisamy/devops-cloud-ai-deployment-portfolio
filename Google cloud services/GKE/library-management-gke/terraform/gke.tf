# GKE Standard cluster
resource "google_container_cluster" "library_gke" {
  name     = "library-management-gke"
  location = var.zone

  network    = google_compute_network.main.id
  subnetwork = google_compute_subnetwork.gke.id

  networking_mode = "VPC_NATIVE"

  # Use a separately managed node pool
  remove_default_node_pool = true
  initial_node_count       = 1

  # GKE Pod and Service IP ranges
  ip_allocation_policy {
    cluster_secondary_range_name  = "gke-pods"
    services_secondary_range_name = "gke-services"
  }

  # Enable Workload Identity
  workload_identity_config {
    workload_pool = "${var.project_id}.svc.id.goog"
  }

  deletion_protection = false

  depends_on = [
    google_project_service.required_apis
  ]
}

# GKE worker node pool
resource "google_container_node_pool" "library_nodes" {
  name     = "library-management-node-pool"
  location = var.zone
  cluster  = google_container_cluster.library_gke.name

  node_count = 1

  autoscaling {
    min_node_count = 1
    max_node_count = 2
  }

  node_config {
    machine_type    = "e2-medium"
    disk_type       = "pd-standard"
    disk_size_gb    = 30
    service_account = google_service_account.gke_nodes.email

    oauth_scopes = [
      "https://www.googleapis.com/auth/cloud-platform"
    ]

    workload_metadata_config {
      mode = "GKE_METADATA"
    }
  }
  depends_on = [
    google_project_iam_member.gke_node_permissions,
    google_artifact_registry_repository_iam_member.gke_node_artifact_reader
  ]
}