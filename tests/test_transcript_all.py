import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from LLMFeatures.LLMFeatures import transcript_all


class TranscriptAllTests(unittest.TestCase):
    def _touch(self, directory: Path, name: str) -> Path:
        path = directory / name
        path.write_bytes(b"fake-audio")
        return path

    def test_each_segment_keeps_its_own_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            parts = [
                self._touch(tmp_dir, "meeting.part0.mp3"),
                self._touch(tmp_dir, "meeting.part1.mp3"),
                self._touch(tmp_dir, "meeting.part2.mp3"),
            ]

            responses = [
                SimpleNamespace(text="uno "),
                SimpleNamespace(text="dos "),
                SimpleNamespace(text="tres"),
            ]
            client = Mock()
            client.audio.transcriptions.create.side_effect = responses

            whole_script, transcripts = transcript_all(parts, client)

            self.assertEqual(whole_script, "uno dos tres")
            self.assertEqual(list(transcripts.keys()), ["part1", "part2", "part3"])
            self.assertEqual(transcripts["part1"]["path"], parts[0])
            self.assertEqual(transcripts["part2"]["path"], parts[1])
            self.assertEqual(transcripts["part3"]["path"], parts[2])
            self.assertEqual(transcripts["part1"]["transcript"], "uno ")
            self.assertEqual(transcripts["part2"]["transcript"], "dos ")
            self.assertEqual(transcripts["part3"]["transcript"], "tres")
            self.assertEqual(client.audio.transcriptions.create.call_count, 3)

    def test_single_segment_keeps_part1_key_and_return_shape(self):
        with tempfile.TemporaryDirectory() as tmp:
            part = self._touch(Path(tmp), "meeting.part0.mp3")
            client = Mock()
            client.audio.transcriptions.create.return_value = SimpleNamespace(text="hola")

            whole_script, transcripts = transcript_all([part], client)

            self.assertEqual(whole_script, "hola")
            self.assertEqual(set(transcripts.keys()), {"part1"})
            self.assertEqual(transcripts["part1"]["transcript"], "hola")
            self.assertIn("path", transcripts["part1"])


if __name__ == "__main__":
    unittest.main()
