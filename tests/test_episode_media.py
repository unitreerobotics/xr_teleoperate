from queue import Queue
import unittest

import numpy as np

from teleop.utils.episode_writer import EpisodeWriter


class EpisodeMediaTest(unittest.TestCase):
    def test_reusing_media_maps_keeps_queued_frames_independent(self):
        # Delay consumption deterministically without starting a writer thread.
        writer = EpisodeWriter.__new__(EpisodeWriter)
        writer.item_id = -1
        writer.item_data_queue = Queue()
        frame = np.zeros((3, 4, 3), dtype=np.uint8)
        depth = np.zeros((3, 4), dtype=np.uint8)
        sound = np.arange(8, dtype=np.int16)
        colors, depths, audios = {"left": frame}, {"depth": depth}, {"mic": sound}

        writer.add_item(colors, depths=depths, audios=audios)
        colors["left"] = frame.copy()
        depths.clear()
        audios["mic"] = sound.copy()
        writer.add_item(colors, depths=depths, audios=audios)
        first, second = writer.item_data_queue.get(), writer.item_data_queue.get()

        self.assertIs(first["colors"]["left"], frame)
        self.assertIs(first["depths"]["depth"], depth)
        self.assertIs(first["audios"]["mic"], sound)
        self.assertEqual(second["depths"], {})
        # The worker replaces media values with relative paths.
        second["colors"]["left"] = "colors/frame.jpg"
        self.assertIsInstance(colors["left"], np.ndarray)

    def test_absent_media_remains_null(self):
        writer = EpisodeWriter.__new__(EpisodeWriter)
        writer.item_id = -1
        writer.item_data_queue = Queue()
        writer.add_item({})
        item = writer.item_data_queue.get()
        self.assertIsNone(item["depths"])
        self.assertIsNone(item["audios"])
