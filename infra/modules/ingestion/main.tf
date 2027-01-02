data "aws_caller_identity" "current" {}
data "aws_region" "current" {}

locals {
  name      = "${var.project}-ingest"
  param_arn = "arn:aws:ssm:${data.aws_region.current.region}:${data.aws_caller_identity.current.account_id}:parameter${var.key_param_name}"
}

data "archive_file" "code" {
  type        = "zip"
  source_dir  = var.source_dir
  output_path = "${path.root}/.build/ingest.zip"
  excludes    = ["__pycache__"]
}

resource "aws_iam_role" "ingest" {
  name = local.name
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "lambda.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "logs" {
  role       = aws_iam_role.ingest.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

resource "aws_cloudwatch_log_group" "ingest" {
  name              = "/aws/lambda/${local.name}"
  retention_in_days = 14
}

resource "aws_iam_role_policy" "ingest" {
  name = local.name
  role = aws_iam_role.ingest.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = "dynamodb:PutItem"
        Resource = var.table_arn
      },
      {
        Effect   = "Allow"
        Action   = "ssm:GetParameter"
        Resource = local.param_arn
      }
    ]
  })
}

resource "aws_lambda_function" "ingest" {
  function_name = local.name
  role          = aws_iam_role.ingest.arn
  runtime       = "python3.14"
  handler       = "handler.handler"

  filename         = data.archive_file.code.output_path
  source_code_hash = data.archive_file.code.output_base64sha256
  timeout          = 120
  memory_size      = 256

  environment {
    variables = {
      TABLE_NAME = var.table_name
      KEY_PARAM  = var.key_param_name
      WATCHLIST  = join(",", var.watchlist)
    }
  }

  depends_on = [
    aws_cloudwatch_log_group.ingest,
    aws_iam_role_policy.ingest,
    aws_iam_role_policy_attachment.logs,
  ]
}