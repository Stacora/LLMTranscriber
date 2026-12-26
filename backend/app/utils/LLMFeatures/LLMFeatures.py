"""Compatibility adapter: reuse the canonical root LLMFeatures implementation."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from LLMFeatures.LLMFeatures import (  # noqa: E402
    handle_audio_input,
    organize_transcript,
    transcript_all,
)

__all__ = [
    "handle_audio_input",
    "organize_transcript",
    "transcript_all",
]
