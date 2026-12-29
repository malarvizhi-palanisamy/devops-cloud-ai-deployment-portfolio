# Custom VPC network
resource "google_compute_network" "main" {
  name                    = "library-management-vpc"
  auto_create_subnetworks = false
}

# GKE subnet
resource "google_compute_subnetwork" "gke" {
  name          = "library-management-subnet"
  region        = var.region
  network       = google_compute_network.main.id
  ip_cidr_range = "10.10.0.0/20"

  # Secondary range for GKE Pods
  secondary_ip_range {
    range_name    = "gke-pods"
    ip_cidr_range = "10.20.0.0/16"
  }

  # Secondary range for GKE Services
  secondary_ip_range {
    range_name    = "gke-services"
    ip_cidr_range = "10.30.0.0/20"
  }
}