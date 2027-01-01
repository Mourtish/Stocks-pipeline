# Stocks Serverless Pipeline

Finds the tech stock on a watchlist that moved the most each day, using real market data.

Watchlist: AAPL, MSFT, GOOGL, AMZN, TSLA, NVDA

## Status
- [x] Real data from the Massive API
- [x] Top mover logic with unit tests
- [x] Terraform backend
- [ ] Ingestion (EventBridge, Lambda, DynamoDB)
- [ ] API (`GET /movers`)
- [ ] Website on S3

## Run the tests
```bash
python -m unittest -v
```

## Terraform setup
State is stored in a private, versioned S3 bucket. That bucket is created once
with the AWS CLI, because Terraform needs it before it can run.

```bash
cd infra
terraform init -backend-config="bucket=<YOUR_STATE_BUCKET>"
terraform plan
```

## Trade-offs and challenges
- One market-wide API call instead of one per stock, to stay under 5 calls per minute.
- Deployed to us-east-2 because the AWS account blocks other regions.
