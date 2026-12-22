import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from teleop.utils import episode_writer


class TestEpisodeWriter(unittest.TestCase):
    def test_timestamps_preserve_irregular_sample_intervals(self):
        with tempfile.TemporaryDirectory() as task_dir:
            writer = episode_writer.EpisodeWriter(task_dir, rerun_log=False)
            try:
                self.assertTrue(writer.create_episode())
                with patch.object(episode_writer, "time") as clock:
                    for arrival in (10.0, 10.03125, 10.5625):
                        clock.perf_counter.return_value = arrival
                        writer.add_item(colors={})
            finally:
                writer.close()

            episode = json.loads(Path(writer.json_path).read_text(encoding="utf-8"))
            self.assertEqual(
                [item["timestamp"] for item in episode["data"]],
                [0.0, 0.03125, 0.5625],
            )
