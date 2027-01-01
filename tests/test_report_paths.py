import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from m3u_inspector import main


class ReportPathTests(unittest.TestCase):
    def test_reject_collisions_before_writing_either_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            playlist = Path(tmp) / "local.m3u"
            report = Path(tmp) / "report"
            data = b"#EXTM3U\n#EXTINF:3,Test\nhttps://example.test/item\n"
            for options in (["--json", playlist], ["--json", report, "--csv", playlist],
                            ["--json", report, "--csv", report]):
                with self.subTest(options=options):
                    playlist.write_bytes(data)
                    argv = ["inspector", str(playlist), *map(str, options)]
                    with patch("sys.argv", argv), contextlib.redirect_stderr(io.StringIO()):
                        self.assertEqual(main(), 2)
                    self.assertEqual(playlist.read_bytes(), data)
                    self.assertFalse(report.exists())

    def test_distinct_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            playlist = Path(tmp) / "local.m3u"
            playlist.write_text("#EXTM3U\n#EXTINF:3,Test\nhttps://example.test/item\n", encoding="utf-8")
            reports = [Path(tmp) / name for name in ("out.json", "out.csv")]
            argv = ["inspector", str(playlist), "--json", str(reports[0]), "--csv", str(reports[1])]
            with patch("sys.argv", argv):
                self.assertEqual(main(), 0)
            self.assertTrue(all(path.stat().st_size for path in reports))
