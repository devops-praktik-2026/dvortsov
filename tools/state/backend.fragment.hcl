# Вставить ВНУТРЬ существующего terraform {} в main.tf.
# Это OpenTofu >= 1.10, не универсальный конфиг для старых Terraform.
backend "s3" {
  bucket                      = "praktikum-state"
  key                         = "stand/terraform.tfstate"
  region                      = "us-east-1"
  endpoints                   = { s3 = "http://127.0.0.1:9000" }
  use_path_style              = true
  use_lockfile                = true
  skip_credentials_validation = true
  skip_region_validation      = true
  skip_requesting_account_id  = true
  skip_s3_checksum            = true
}
