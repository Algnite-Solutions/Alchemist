import unittest
from unittest.mock import Mock, call, patch

from paperignition_cli.client import PaperIgnitionClient


def response(payload):
    result = Mock()
    result.json.return_value = payload
    return result


class TestPaperIgnitionClient(unittest.TestCase):
    def setUp(self):
        self.client = PaperIgnitionClient("https://example.test", "secret")

    @patch("paperignition_cli.client.httpx.post")
    def test_semantic_search_sends_utc_date_filter(self, post):
        post.return_value = response({"results": []})

        self.client.find_similar(
            "memory",
            published_from="2026-07-20",
            published_to="2026-07-21",
        )

        payload = post.call_args.kwargs["json"]
        self.assertEqual(
            payload["filters"]["include"]["published_date"],
            ["2026-07-20 00:00:00+00:00", "2026-07-21 23:59:59.999999+00:00"],
        )

    @patch("paperignition_cli.client.httpx.post")
    def test_bm25_search_accepts_as_of_upper_bound(self, post):
        post.return_value = response({"results": []})

        self.client.find_similar_bm25("memory", published_to="2026-07-20")

        date_range = post.call_args.kwargs["json"]["filters"]["include"]["published_date"]
        self.assertEqual(date_range[1], "2026-07-20 23:59:59.999999+00:00")

    def test_rejects_reversed_date_range(self):
        with self.assertRaisesRegex(ValueError, "must not be later"):
            self.client.find_similar("memory", published_from="2026-07-21", published_to="2026-07-20")

    @patch("paperignition_cli.client.httpx.get")
    def test_daily_list_sends_cursor(self, get):
        get.return_value = response({"date": "2026-07-20", "total": 0, "papers": [], "next_cursor": None})

        self.client.get_papers_by_date("2026-07-20", limit=25, cursor="next-page")

        self.assertEqual(
            get.call_args.kwargs["params"],
            {"published_date": "2026-07-20", "limit": 25, "cursor": "next-page"},
        )

    @patch("paperignition_cli.client.httpx.get")
    def test_daily_list_fetches_all_pages(self, get):
        get.side_effect = [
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

        result = self.client.get_all_papers_by_date("2026-07-20", page_size=2)

        self.assertEqual([paper["doc_id"] for paper in result["papers"]], ["a", "b", "c"])
        self.assertEqual(result["pages_fetched"], 2)
        self.assertEqual(
            get.call_args_list,
            [
                call(
                    "https://example.test/api/papers/by-date",
                    params={"published_date": "2026-07-20", "limit": 2},
                    headers=self.client._headers,
                    timeout=30.0,
                ),
                call(
                    "https://example.test/api/papers/by-date",
                    params={"published_date": "2026-07-20", "limit": 2, "cursor": "page-2"},
                    headers=self.client._headers,
                    timeout=30.0,
                ),
            ],
        )


if __name__ == "__main__":
    unittest.main()
