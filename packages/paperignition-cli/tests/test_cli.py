import io
import os
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from paperignition_cli.cli import main


class TestPaperIgnitionCli(unittest.TestCase):
    @patch("paperignition_cli.cli.PaperIgnitionClient")
    def test_daily_list_all(self, client_class):
        client_class.return_value.get_all_papers_by_date.return_value = {
            "date": "2026-07-20",
            "total": 0,
            "papers": [],
        }
        argv = ["paperignition", "daily-list", "2026-07-20", "--page-size", "50", "--all"]

        with patch.dict(os.environ, {"PI_API_KEY": "secret"}), patch.object(sys, "argv", argv):
            with redirect_stdout(io.StringIO()):
                main()

        client_class.return_value.get_all_papers_by_date.assert_called_once_with("2026-07-20", 50)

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


if __name__ == "__main__":
    unittest.main()
