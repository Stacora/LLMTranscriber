"""Compatibility adapter: reuse the canonical root AudioTools implementation."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from AudioTools.audio_tools import (  # noqa: E402
    convert_to_mp3,
    convert_to_mp3_flexStr,
    split_audio_with_overlap,
)

__all__ = [
    "convert_to_mp3",
    "convert_to_mp3_flexStr",
    "split_audio_with_overlap",
]
