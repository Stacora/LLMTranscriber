import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from pydub.generators import Sine

from backend.services.pipeline import (
    convert_audio,
    process_audio,
    split_audio,
    summarize_transcript,
    transcribe_segments,
)


class PipelineTests(unittest.TestCase):
    def _write_wav(self, path: Path, duration_ms: int = 2500) -> Path:
        tone = Sine(440).to_audio_segment(duration=duration_ms)
        tone.export(path, format="wav")
        return path

    def _mock_client(self, texts):
        client = Mock()
        client.audio.transcriptions.create.side_effect = [
            SimpleNamespace(text=text) for text in texts
        ]
        client.responses.create.return_value = SimpleNamespace(
            output_text="# Reunion\n- acuerdo"
        )
        return client

    def test_independent_steps_and_full_pipeline_with_mocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            wav_path = self._write_wav(tmp_dir / "reunion.wav", duration_ms=2500)
            out_dir = tmp_dir / "converted"

            mp3_path = convert_audio(wav_path, out_dir=out_dir)
            parts = split_audio(mp3_path, chunk_ms=1000, overlap_ms=0)
            self.assertGreaterEqual(len(parts), 2)

            client = self._mock_client(["a ", "b ", "c "][: len(parts)])
            transcript, segments = transcribe_segments(parts, model=client)
            summary = summarize_transcript(transcript, model=client)

            self.assertEqual(len(segments), len(parts))
            self.assertEqual(set(segments), {f"part{i}" for i in range(1, len(parts) + 1)})
            self.assertTrue(transcript)
            self.assertEqual(summary, "# Reunion\n- acuerdo")

            pipeline_client = self._mock_client(["a ", "b ", "c "][: len(parts)])
            result = process_audio(
                wav_path,
                out_dir=out_dir,
                transcriptions_dir=tmp_dir / "Transcriptions",
                summaries_dir=tmp_dir / "Resumenes",
                chunk_ms=1000,
                overlap_ms=0,
                model=pipeline_client,
                save_outputs=True,
            )

            self.assertEqual(result["source"], str(wav_path))
            self.assertTrue(Path(result["mp3_path"]).exists())
            self.assertEqual(len(result["parts"]), len(parts))
            self.assertEqual(len(result["segments"]), len(parts))
            self.assertTrue(result["transcript"])
            self.assertEqual(result["summary"], "# Reunion\n- acuerdo")
            self.assertTrue(Path(result["transcription_path"]).exists())
            self.assertTrue(Path(result["summary_path"]).exists())


if __name__ == "__main__":
    unittest.main()
