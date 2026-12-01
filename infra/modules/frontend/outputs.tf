output "website_url" {
  value = aws_s3_bucket_website_configuration.frontend.website_endpoint
}

output "s3_bucket_name" {
  value = aws_s3_bucket.frontend.bucket
}
