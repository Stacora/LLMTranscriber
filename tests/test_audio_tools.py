import tempfile
import unittest
from pathlib import Path

from pydub import AudioSegment
from pydub.generators import Sine

from AudioTools.audio_tools import convert_to_mp3, split_audio_with_overlap


class AudioToolsTests(unittest.TestCase):
    def _write_wav(self, path: Path, duration_ms: int = 2500) -> Path:
        tone = Sine(440).to_audio_segment(duration=duration_ms)
        tone.export(path, format="wav")
        return path

    def test_convert_wav_to_mp3(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            wav_path = self._write_wav(tmp_dir / "sample.wav", duration_ms=800)
            out_dir = tmp_dir / "converted"

            mp3_path = convert_to_mp3(wav_path, out_dir)

            self.assertTrue(mp3_path.exists())
            self.assertEqual(mp3_path.suffix, ".mp3")
            converted = AudioSegment.from_file(mp3_path)
            self.assertGreater(len(converted), 0)

    def test_split_audio_creates_multiple_parts(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            wav_path = self._write_wav(tmp_dir / "sample.wav", duration_ms=2500)
            mp3_path = convert_to_mp3(wav_path, tmp_dir)

            parts = split_audio_with_overlap(
                input_path=str(mp3_path),
                chunk_ms=1000,
                overlap_ms=0,
            )

            self.assertGreaterEqual(len(parts), 2)
            for part in parts:
                self.assertTrue(Path(part).exists())
                self.assertIn(".part", Path(part).name)


if __name__ == "__main__":
    unittest.main()
