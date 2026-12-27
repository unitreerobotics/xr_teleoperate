import json
import tempfile
import unittest
from pathlib import Path
from threading import Event

from teleop.utils.episode_writer import EpisodeWriter


class EpisodeCloseTests(unittest.TestCase):
    def test_failed_background_save_is_reported_without_retry(self):
        with tempfile.TemporaryDirectory() as root:
            writer = EpisodeWriter(root, rerun_log=False)
            done = Event()
            attempts = []

            def fail():
                attempts.append(1)
                done.set()
                raise OSError("write failed")

            try:
                self.assertTrue(writer.create_episode())
                writer._save_episode = fail
                writer.save_episode()
                self.assertTrue(done.wait(5))
                # Make sure the worker has finished handling the save attempt.
                writer.stop_worker = True
                writer.worker_thread.join(5)
                self.assertFalse(writer.worker_thread.is_alive())
                with self.assertRaises(RuntimeError) as error:
                    writer.is_ready()
                self.assertIsInstance(error.exception.__cause__, OSError)
                with self.assertRaises(RuntimeError):
                    writer.create_episode()
                with self.assertRaises(RuntimeError):
                    writer.close()
                self.assertEqual(len(attempts), 1)
            finally:
                writer.stop_worker = True
                writer.worker_thread.join(5)

    def test_close_drains_samples_and_finishes_once(self):
        with tempfile.TemporaryDirectory() as root:
            writer = EpisodeWriter(root, rerun_log=False)
            self.assertTrue(writer.create_episode())
            for i in range(20):
                writer.add_item({}, states={"sample": i})
            writer.close()
            writer.close()
            self.assertFalse(writer.worker_thread.is_alive())
            data = json.loads(Path(writer.json_path).read_text(encoding="utf-8"))["data"]
            self.assertEqual([item["states"]["sample"] for item in data], list(range(20)))
