terraform {
  backend "s3" {
    key          = "insightforge/runtime/terraform.tfstate"
    encrypt      = true
    use_lockfile = true
  }
}