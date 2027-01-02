module "ingestion" {
  source         = "./modules/ingestion"
  project        = var.project
  table_name     = module.storage.table_name
  table_arn      = module.storage.table_arn
  source_dir     = "${path.root}/../backend/ingest"
  key_param_name = "/stocks-pipeline/massive_api_key"
  watchlist      = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA"]
}
