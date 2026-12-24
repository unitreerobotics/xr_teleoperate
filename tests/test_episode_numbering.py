import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from teleop.utils.episode_writer import EpisodeWriter


class TestEpisodeNumbering(unittest.TestCase):
    def test_resume_after_four_digits(self):
        with TemporaryDirectory() as task:
            root = Path(task)
            (root / "episode_9999").mkdir()
            last = root / "episode_10000"
            last.mkdir()
            previous = last / "data.json"
            previous.write_bytes(b'{"data": []}')
            writer = EpisodeWriter(task, rerun_log=False)
            try:
                self.assertTrue(writer.create_episode())
                self.assertEqual(writer.episode_id, 10001)
            finally:
                writer.close()
            self.assertEqual(previous.read_bytes(), b'{"data": []}')
            saved = root / "episode_10001" / "data.json"
            self.assertEqual(json.loads(saved.read_text(encoding="utf-8"))["data"], [])

    def test_directory_created_after_scan_is_not_reused(self):
        with TemporaryDirectory() as task:
            root = Path(task)
            (root / "episode_0007").mkdir()
            (root / "episode_backup").mkdir()
            (root / "episode_0020.zip").touch()
            (root / "old_episode_0050").mkdir()
            writer = EpisodeWriter(task, rerun_log=False)
            try:
                other = root / "episode_0008"
                other.mkdir()
                previous = other / "data.json"
                previous.write_bytes(b"existing")
                self.assertTrue(writer.create_episode())
                self.assertEqual(writer.episode_id, 9)
            finally:
                writer.close()
            self.assertEqual(previous.read_bytes(), b"existing")
