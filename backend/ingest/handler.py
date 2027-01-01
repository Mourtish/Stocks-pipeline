import logging
import os
from datetime import datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

import boto3

if __package__:
    from .client import fetch_day
    from .logic import top_mover
else:
    from client import fetch_day
    from logic import top_mover

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(event: dict, _context: object) -> dict | None:
    _ = _context
    date = event.get("date")
    if not date:
        yesterday = datetime.now(ZoneInfo("America/New_York")).date() - timedelta(
            days=1
        )
        date = yesterday.isoformat()

    ssm = boto3.client("ssm")
    parameter = ssm.get_parameter(
        Name=os.environ["KEY_PARAM"],
        WithDecryption=True,
    )
    api_key = parameter["Parameter"]["Value"]

    bars = fetch_day(date, api_key)
    watchlist = [
        ticker.strip()
        for ticker in os.environ["WATCHLIST"].split(",")
        if ticker.strip()
    ]
    winner = top_mover(bars, watchlist)
    if winner is None:
        logger.info("No watchlist stock data for %s; nothing to save", date)
        return None

    item = {
        "pk": "MOVER",
        "date": date,
        "ticker": winner["ticker"],
        "percent_change": Decimal(str(winner["percent_change"])),
        "close": Decimal(str(winner["close"])),
    }

    table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])
    table.put_item(Item=item)

    result = {
        **item,
        "percent_change": float(item["percent_change"]),
        "close": float(item["close"]),
    }
    logger.info("Saved daily mover: %s", result)
    return result
