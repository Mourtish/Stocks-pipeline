import io
import json
import unittest
import urllib.error
from unittest.mock import call, patch

from backend.ingest.client import BASE_URL, fetch_day


class FetchDayTests(unittest.TestCase):
    @patch("backend.ingest.client.urllib.request.urlopen")
    def test_returns_results_and_sends_authorization_header(self, urlopen):
        expected = [{"T": "AAPL", "o": 100, "c": 101}]
        urlopen.return_value = io.BytesIO(json.dumps({"results": expected}).encode())

        result = fetch_day("2026-12-30", "test-key")

        request = urlopen.call_args.args[0]
        self.assertEqual(result, expected)
        self.assertEqual(
            request.full_url,
            f"{BASE_URL}/2026-12-30?adjusted=true",
        )
        self.assertEqual(request.get_header("Authorization"), "Bearer test-key")
        self.assertEqual(urlopen.call_args.kwargs["timeout"], 20)

    @patch("backend.ingest.client.urllib.request.urlopen")
    def test_returns_empty_list_when_results_are_absent(self, urlopen):
        urlopen.return_value = io.BytesIO(b"{}")

        self.assertEqual(fetch_day("2026-12-25", "test-key"), [])

    @patch("backend.ingest.client.time.sleep")
    @patch("backend.ingest.client.urllib.request.urlopen")
    def test_retries_rate_limit_and_server_errors_with_backoff(
        self, urlopen, sleep
    ):
        rate_limit = urllib.error.HTTPError(
            "url", 429, "Too Many Requests", {}, None
        )
        server_error = urllib.error.HTTPError(
            "url", 503, "Service Unavailable", {}, None
        )
        self.addCleanup(rate_limit.close)
        self.addCleanup(server_error.close)
        response = io.BytesIO(b'{"results":[]}')
        urlopen.side_effect = [rate_limit, server_error, response]

        self.assertEqual(fetch_day("2026-12-30", "test-key"), [])
        self.assertEqual(sleep.call_args_list, [call(1), call(2)])

    @patch("backend.ingest.client.time.sleep")
    @patch("backend.ingest.client.urllib.request.urlopen")
    def test_does_not_retry_other_client_errors(self, urlopen, sleep):
        error = urllib.error.HTTPError("url", 401, "Unauthorized", {}, None)
        self.addCleanup(error.close)
        urlopen.side_effect = error

        with self.assertRaises(urllib.error.HTTPError) as raised:
            fetch_day("2026-12-30", "test-key")

        self.assertIs(raised.exception, error)
        urlopen.assert_called_once()
        sleep.assert_not_called()

    @patch("backend.ingest.client.time.sleep")
    @patch("backend.ingest.client.urllib.request.urlopen")
    def test_reraises_after_the_final_retry(self, urlopen, sleep):
        error = urllib.error.HTTPError(
            "url", 500, "Internal Server Error", {}, None
        )
        self.addCleanup(error.close)
        urlopen.side_effect = error

        with self.assertRaises(urllib.error.HTTPError) as raised:
            fetch_day("2026-12-30", "test-key", attempts=2)

        self.assertIs(raised.exception, error)
        self.assertEqual(urlopen.call_count, 2)
        sleep.assert_called_once_with(1)

    def test_rejects_zero_attempts(self):
        with self.assertRaises(ValueError):
            fetch_day("2026-12-30", "test-key", attempts=0)


if __name__ == "__main__":
    unittest.main()
