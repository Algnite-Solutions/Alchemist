import unittest
from unittest.mock import Mock, call, patch

import httpx

from paperignition_cli.client import PaperIgnitionClient


def response(payload, status_code=200, headers=None):
    return httpx.Response(
        status_code,
        json=payload,
        headers=headers,
        request=httpx.Request("GET", "https://example.test"),
    )


class TestPaperIgnitionClient(unittest.TestCase):
    def setUp(self):
        self.client = PaperIgnitionClient("https://example.test", "secret")
        self.request = Mock()
        self.client._client.request = self.request
        self.addCleanup(self.client.close)

    def test_semantic_search_sends_utc_date_filter(self):
        self.request.return_value = response({"results": []})

        self.client.find_similar(
            "memory",
            published_from="2026-07-20",
            published_to="2026-07-21",
        )

        payload = self.request.call_args.kwargs["json"]
        self.assertEqual(
            payload["filters"]["include"]["published_date"],
            ["2026-07-20 00:00:00+00:00", "2026-07-21 23:59:59.999999+00:00"],
        )

    def test_bm25_search_accepts_as_of_upper_bound(self):
        self.request.return_value = response({"results": []})

        self.client.find_similar_bm25("memory", published_to="2026-07-20")

        date_range = self.request.call_args.kwargs["json"]["filters"]["include"]["published_date"]
        self.assertEqual(date_range[1], "2026-07-20 23:59:59.999999+00:00")

    def test_rejects_reversed_date_range(self):
        with self.assertRaisesRegex(ValueError, "must not be later"):
            self.client.find_similar("memory", published_from="2026-07-21", published_to="2026-07-20")

    def test_internal_daily_page_sends_cursor(self):
        self.request.return_value = response(
            {"date": "2026-07-20", "total": 0, "papers": [], "next_cursor": None}
        )

        self.client._get_papers_by_date_page("2026-07-20", cursor="next-page")

        self.assertEqual(
            self.request.call_args.kwargs["params"],
            {"published_date": "2026-07-20", "limit": 100, "cursor": "next-page"},
        )

    def test_daily_list_fetches_all_pages(self):
        self.request.side_effect = [
            response(
                {
                    "date": "2026-07-20",
                    "timezone": "UTC",
                    "total": 3,
                    "papers": [{"doc_id": "a"}, {"doc_id": "b"}],
                    "next_cursor": "page-2",
                }
            ),
            response(
                {
                    "date": "2026-07-20",
                    "timezone": "UTC",
                    "total": 3,
                    "papers": [{"doc_id": "c"}],
                    "next_cursor": None,
                }
            ),
        ]

        result = self.client.get_all_papers_by_date("2026-07-20")

        self.assertEqual([paper["doc_id"] for paper in result["papers"]], ["a", "b", "c"])
        self.assertEqual(
            self.request.call_args_list,
            [
                call(
                    "GET",
                    "https://example.test/api/papers/by-date",
                    params={"published_date": "2026-07-20", "limit": 100},
                    timeout=30.0,
                ),
                call(
                    "GET",
                    "https://example.test/api/papers/by-date",
                    params={"published_date": "2026-07-20", "limit": 100, "cursor": "page-2"},
                    timeout=30.0,
                ),
            ],
        )

    @patch("paperignition_cli.client.time.sleep")
    def test_retries_transport_error(self, sleep):
        self.request.side_effect = [
            httpx.ConnectError("temporary failure"),
            response({"results": []}),
        ]

        result = self.client.find_similar("memory")

        self.assertEqual(result, {"results": []})
        self.assertEqual(self.request.call_count, 2)
        sleep.assert_called_once()

    @patch("paperignition_cli.client.time.sleep")
    def test_daily_page_retries_same_cursor_after_503(self, sleep):
        self.request.side_effect = [
            response({"detail": "unavailable"}, status_code=503),
            response({"date": "2026-07-20", "total": 0, "papers": [], "next_cursor": None}),
        ]

        self.client._get_papers_by_date_page("2026-07-20", cursor="same-cursor")

        self.assertEqual(self.request.call_count, 2)
        self.assertEqual(
            self.request.call_args_list[0].kwargs["params"],
            self.request.call_args_list[1].kwargs["params"],
        )
        sleep.assert_called_once()

    @patch("paperignition_cli.client.time.sleep")
    def test_429_honors_short_retry_after(self, sleep):
        self.request.side_effect = [
            response({"detail": "slow down"}, status_code=429, headers={"Retry-After": "2"}),
            response({"results": []}),
        ]

        self.client.find_similar("memory")

        sleep.assert_called_once_with(2.0)

    @patch("paperignition_cli.client.time.sleep")
    def test_long_retry_after_fails_without_waiting(self, sleep):
        self.request.return_value = response(
            {"detail": "slow down"},
            status_code=429,
            headers={"Retry-After": "120"},
        )

        with self.assertRaises(httpx.HTTPStatusError):
            self.client.find_similar("memory")

        self.assertEqual(self.request.call_count, 1)
        sleep.assert_not_called()


if __name__ == "__main__":
    unittest.main()
