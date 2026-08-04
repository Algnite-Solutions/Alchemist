import io
import os
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

import httpx

from paperignition_cli.cli import main


class TestPaperIgnitionCli(unittest.TestCase):
    @patch("paperignition_cli.cli.PaperIgnitionClient")
    def test_daily_list_fetches_complete_manifest(self, client_class):
        client_class.return_value.get_all_papers_by_date.return_value = {
            "date": "2026-07-20",
            "total": 0,
            "papers": [],
        }
        argv = ["paperignition", "daily-list", "2026-07-20"]

        with patch.dict(os.environ, {"PI_API_KEY": "secret"}), patch.object(sys, "argv", argv):
            with redirect_stdout(io.StringIO()):
                main()

        client_class.return_value.get_all_papers_by_date.assert_called_once_with("2026-07-20")

    @patch("paperignition_cli.cli.PaperIgnitionClient")
    def test_search_as_of_date(self, client_class):
        client_class.return_value.find_similar.return_value = {"results": []}
        argv = ["paperignition", "search", "memory", "--as-of-date", "2026-07-20"]

        with patch.dict(os.environ, {"PI_API_KEY": "secret"}), patch.object(sys, "argv", argv):
            with redirect_stdout(io.StringIO()):
                main()

        client_class.return_value.find_similar.assert_called_once_with(
            "memory",
            10,
            0.1,
            published_from=None,
            published_to="2026-07-20",
        )

    @patch("paperignition_cli.cli.PaperIgnitionClient")
    def test_transport_failure_is_reported_after_retries(self, client_class):
        client_class.return_value.find_similar.side_effect = httpx.ReadTimeout("timed out")
        argv = ["paperignition", "search", "memory"]
        stderr = io.StringIO()

        with patch.dict(os.environ, {"PI_API_KEY": "secret"}), patch.object(sys, "argv", argv):
            with redirect_stderr(stderr), self.assertRaises(SystemExit) as exit_context:
                main()

        self.assertEqual(exit_context.exception.code, 1)
        self.assertIn("Network request failed after retries", stderr.getvalue())
        client_class.return_value.close.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
