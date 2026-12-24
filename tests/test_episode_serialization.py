import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from teleop.utils.episode_writer import EpisodeWriter


class EpisodeSerializationTest(unittest.TestCase):
    def test_unserializable_sample_does_not_corrupt_other_rows(self):
        with TemporaryDirectory() as task_dir:
            writer = EpisodeWriter(task_dir, rerun_log=False)
            try:
                self.assertTrue(writer.create_episode())
                writer.add_item(colors={}, states={"value": 1})
                writer.add_item(colors={}, states={"value": np.int64(2)})
                writer.add_item(colors={}, states={"value": 3})
                writer.add_item(colors={}, states={"value": np.int64(4)})
            finally:
                writer.close()

            data = json.loads(Path(writer.json_path).read_text(encoding="utf-8"))
            self.assertEqual([row["states"]["value"] for row in data["data"]], [1, 3])
