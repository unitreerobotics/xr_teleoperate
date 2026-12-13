import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import cv2
import numpy as np

from teleop.utils.episode_writer import EpisodeWriter
from teleop.utils.rerun_visualizer import RerunEpisodeReader


class EpisodeWriterTest(TestCase):
    def test_failed_images_do_not_leave_dangling_references(self):
        image = np.full((8, 8, 3), 100, dtype=np.uint8)
        imwrite = cv2.imwrite

        def write_image(path, pixels):
            if Path(path).stem.endswith("_missing"):
                return False
            return imwrite(path, pixels)

        for failed_modality in ("colors", "depths"):
            with self.subTest(failed_modality=failed_modality), TemporaryDirectory() as root:
                with patch.object(cv2, "imwrite", side_effect=write_image):
                    writer = EpisodeWriter(root, rerun_log=False)
                    try:
                        self.assertTrue(writer.create_episode())
                        streams = {"colors": {"front": image}, "depths": {"front": image}}
                        streams[failed_modality]["missing"] = image
                        writer.add_item(**streams, states={"sample": 0}, audios={})
                        writer.add_item(colors={"front": image}, depths={}, states={"sample": 1}, audios={})
                    finally:
                        writer.close()

                episode = Path(writer.episode_dir)
                rows = json.loads((episode / "data.json").read_text(encoding="utf-8"))["data"]
                self.assertEqual([row["idx"] for row in rows], [0, 1])
                self.assertEqual([row["states"]["sample"] for row in rows], [0, 1])
                for stream in ("colors", "depths"):
                    self.assertEqual(set(rows[0][stream]), {"front"})
                    self.assertTrue((episode / rows[0][stream]["front"]).is_file())
                self.assertEqual(rows[1]["depths"], {})
                replay = RerunEpisodeReader(root).return_episode_data(writer.episode_id)
                np.testing.assert_array_equal(replay[0]["colors"]["front"], image)
                np.testing.assert_array_equal(replay[0]["depths"]["front"], image)
                np.testing.assert_array_equal(replay[1]["colors"]["front"], image)
