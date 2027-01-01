output "table_name" {
  value = aws_dynamodb_table.movers.name
}

output "table_arn" {
  value = aws_dynamodb_table.movers.arn
}
