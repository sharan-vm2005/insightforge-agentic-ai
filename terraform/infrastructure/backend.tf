terraform {
  backend "s3" {
    key          = "insightforge/infrastructure/terraform.tfstate"
    encrypt      = true
    use_lockfile = true
  }
}