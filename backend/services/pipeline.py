"""Independent processing pipeline for conversion, transcription, and summary.

This module orchestrates the canonical AudioTools and LLMFeatures functions.
It does not depend on Streamlit or FastAPI, and it does not create API clients
at import time.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Union
import io

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from AudioTools.audio_tools import (  # noqa: E402
    convert_to_mp3,
    convert_to_mp3_flexStr,
    split_audio_with_overlap,
)
from LLMFeatures.LLMFeatures import organize_transcript, transcript_all  # noqa: E402
from backend.core.config import (  # noqa: E402
    CONVERTED_DIR,
    DEFAULT_CHUNK_MS,
    DEFAULT_OVERLAP_MS,
    SUMMARIES_DIR,
    TRANSCRIPTIONS_DIR,
    get_openai_client,
)


def convert_audio(
    input_audio: Union[Path, io.BytesIO, Any],
    out_dir: Path | None = None,
    filename: str | None = None,
) -> Path:
    """Convert an audio file or upload-like object to MP3."""
    destination = Path(out_dir) if out_dir is not None else CONVERTED_DIR
    if isinstance(input_audio, Path):
        return convert_to_mp3(input_path=input_audio, out_dir=destination)
    return convert_to_mp3_flexStr(
        input_audio=input_audio,
        out_dir=destination,
        filename=filename,
    )


def split_audio(
    input_path: Path | str,
    chunk_ms: int = DEFAULT_CHUNK_MS,
    overlap_ms: int = DEFAULT_OVERLAP_MS,
) -> list[Path]:
    """Split an MP3 into overlapping chunks using the existing AudioTools algorithm."""
    return split_audio_with_overlap(
        input_path=str(input_path),
        chunk_ms=chunk_ms,
        overlap_ms=overlap_ms,
    )


def transcribe_segments(list_audios, model=None):
    """Transcribe audio segments and return concatenated text plus per-segment data."""
    client = model if model is not None else get_openai_client()
    return transcript_all(list_audios, client)


def summarize_transcript(raw_transcript: str, model=None) -> str:
    """Generate the conversational Markdown summary from a transcript."""
    client = model if model is not None else get_openai_client()
    return organize_transcript(raw_transcript, client)


def _write_text(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def process_audio(
    input_audio: Union[Path, str, io.BytesIO, Any],
    *,
    filename: str | None = None,
    out_dir: Path | None = None,
    transcriptions_dir: Path | None = None,
    summaries_dir: Path | None = None,
    chunk_ms: int = DEFAULT_CHUNK_MS,
    overlap_ms: int = DEFAULT_OVERLAP_MS,
    model=None,
    save_outputs: bool = False,
) -> dict[str, Any]:
    """Run the full pipeline and return a structured result for later UI use."""
    source_path = Path(input_audio) if isinstance(input_audio, (str, Path)) else None
    if source_path is not None:
        mp3_path = convert_audio(source_path, out_dir=out_dir)
        stem = source_path.stem
    else:
        if not filename:
            raise ValueError("filename is required when input_audio is not a path")
        mp3_path = convert_audio(input_audio, out_dir=out_dir, filename=filename)
        stem = Path(filename).stem

    parts = split_audio(mp3_path, chunk_ms=chunk_ms, overlap_ms=overlap_ms)
    client = model if model is not None else get_openai_client()
    transcript, segments = transcribe_segments(parts, model=client)
    summary = summarize_transcript(transcript, model=client)

    transcription_path = None
    summary_path = None
    if save_outputs:
        transcription_dir = Path(transcriptions_dir) if transcriptions_dir else TRANSCRIPTIONS_DIR
        summary_dir = Path(summaries_dir) if summaries_dir else SUMMARIES_DIR
        transcription_path = _write_text(
            transcription_dir / f"{stem}_Transcription.txt",
            transcript,
        )
        summary_path = _write_text(
            summary_dir / f"{stem}_Resumen.txt",
            summary,
        )

    return {
        "source": str(source_path) if source_path is not None else filename,
        "mp3_path": mp3_path,
        "parts": parts,
        "transcript": transcript,
        "segments": segments,
        "summary": summary,
        "transcription_path": transcription_path,
        "summary_path": summary_path,
    }
