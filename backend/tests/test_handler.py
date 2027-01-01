import os
import unittest
from datetime import datetime
from decimal import Decimal
from unittest.mock import patch
from zoneinfo import ZoneInfo

from backend.ingest import handler as handler_module


class HandlerTests(unittest.TestCase):
    def setUp(self):
        self.environment = patch.dict(
            os.environ,
            {
                "KEY_PARAM": "/stocks/massive_api_key",
                "WATCHLIST": "AAPL, MSFT",
                "TABLE_NAME": "stocks-pipeline-movers",
            },
        )
        self.environment.start()
        self.addCleanup(self.environment.stop)

        self.ssm_patcher = patch.object(handler_module.boto3, "client")
        self.ssm = self.ssm_patcher.start()
        self.addCleanup(self.ssm_patcher.stop)
        self.ssm.return_value.get_parameter.return_value = {
            "Parameter": {"Value": "test-api-key"}
        }
        self.dynamodb_patcher = patch.object(handler_module.boto3, "resource")
        self.dynamodb = self.dynamodb_patcher.start()
        self.addCleanup(self.dynamodb_patcher.stop)
        self.table = self.dynamodb.return_value.Table.return_value

    @patch("backend.ingest.handler.top_mover")
    @patch("backend.ingest.handler.fetch_day")
    def test_fetches_and_saves_winner_with_decimal_values(
        self, fetch_day, top_mover
    ):
        fetch_day.return_value = [{"T": "AAPL", "o": 100, "c": 110}]
        top_mover.return_value = {
            "ticker": "AAPL",
            "percent_change": 10.0,
            "close": 110.0,
        }
        result = handler_module.handler({"date": "2026-12-30"}, None)

        fetch_day.assert_called_once_with("2026-12-30", "test-api-key")
        self.ssm.return_value.get_parameter.assert_called_once_with(
            Name="/stocks/massive_api_key",
            WithDecryption=True,
        )
        top_mover.assert_called_once_with(
            fetch_day.return_value,
            ["AAPL", "MSFT"],
        )
        self.dynamodb.return_value.Table.assert_called_once_with(
            "stocks-pipeline-movers"
        )
        self.table.put_item.assert_called_once_with(
            Item={
                "pk": "MOVER",
                "date": "2026-12-30",
                "ticker": "AAPL",
                "percent_change": Decimal("10.0"),
                "close": Decimal("110.0"),
            }
        )
        self.assertEqual(
            result,
            {
                "pk": "MOVER",
                "date": "2026-12-30",
                "ticker": "AAPL",
                "percent_change": 10.0,
                "close": 110.0,
            },
        )

    @patch("backend.ingest.handler.top_mover", return_value=None)
    @patch("backend.ingest.handler.fetch_day", return_value=[])
    def test_returns_without_writing_when_there_is_no_winner(
        self, fetch_day, top_mover
    ):
        result = handler_module.handler({"date": "2026-12-25"}, None)

        self.assertIsNone(result)
        fetch_day.assert_called_once_with("2026-12-25", "test-api-key")
        top_mover.assert_called_once_with([], ["AAPL", "MSFT"])
        self.dynamodb.assert_not_called()

    @patch("backend.ingest.handler.datetime")
    @patch("backend.ingest.handler.top_mover", return_value=None)
    @patch("backend.ingest.handler.fetch_day", return_value=[])
    def test_defaults_to_yesterday_in_new_york(
        self, fetch_day, top_mover, mocked_datetime
    ):
        mocked_datetime.now.return_value = datetime(
            2027, 1, 1, 1, tzinfo=ZoneInfo("America/New_York")
        )

        handler_module.handler({}, None)

        fetch_day.assert_called_once_with("2026-12-31", "test-api-key")
        top_mover.assert_called_once_with([], ["AAPL", "MSFT"])


if __name__ == "__main__":
    unittest.main()
