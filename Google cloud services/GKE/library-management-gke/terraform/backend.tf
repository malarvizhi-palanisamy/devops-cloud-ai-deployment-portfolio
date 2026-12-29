terraform {
  backend "gcs" {
    bucket = "devops-project1-512907-tfstate"
    prefix = "library-management-gke/state"
  }
}