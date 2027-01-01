resource "aws_dynamodb_table" "movers" {
  name         = "${var.project}-movers"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "pk"
  range_key    = "date"

  attribute {
    name = "pk"
    type = "S"
  }

  attribute {
    name = "date"
    type = "S"
  }
}