import unittest

from backend.ingest.logic import percent_change, top_mover


class PercentChangeTests(unittest.TestCase):
    def test_calculates_gain_and_loss(self):
        self.assertEqual(percent_change(100, 110), 10)
        self.assertEqual(percent_change(100, 90), -10)

    def test_rejects_zero_open_price(self):
        with self.assertRaises(ValueError):
            percent_change(0, 10)


class TopMoverTests(unittest.TestCase):
    def test_selects_largest_absolute_change_and_returns_app_shape(self):
        gain = {"T": "AAPL", "o": 100, "c": 110}
        loss = {"T": "MSFT", "o": 100, "c": 80}
        not_watched = {"T": "NVDA", "o": 100, "c": 1}

        result = top_mover([gain, loss, not_watched], ["AAPL", "MSFT"])

        self.assertEqual(
            result,
            {"ticker": "MSFT", "percent_change": -20, "close": 80},
        )

    def test_skips_bars_with_invalid_prices(self):
        bars = [
            {"T": "AAPL", "o": 0, "c": 100},
            {"T": "MSFT", "o": 100},
            {"T": "GOOGL", "o": 100, "c": 105},
        ]

        self.assertEqual(
            top_mover(bars, ["AAPL", "MSFT", "GOOGL"]),
            {"ticker": "GOOGL", "percent_change": 5, "close": 105},
        )

    def test_returns_none_when_no_watchlist_ticker_is_present(self):
        bars = [{"T": "MSFT", "o": 100, "c": 105}, {"o": 100, "c": 200}]

        self.assertIsNone(top_mover(bars, ["AAPL"]))

    def test_returns_none_for_an_empty_day(self):
        self.assertIsNone(top_mover([], ["AAPL"]))


if __name__ == "__main__":
    unittest.main()
