"""Compatibility wrapper around the centralized project configuration.

Existing backend entry points import `core.config`. This module keeps those
imports working and exposes `openai_client` lazily so importing config does
not create an API client.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.core.config import (  # noqa: E402
    DEFAULT_SUMMARY_MODEL,
    DEFAULT_TRANSCRIBE_MODEL,
    get_openai_api_key,
    get_openai_client,
    get_summary_model,
    get_transcribe_model,
    load_environment,
)

AUDIO_MODEL = DEFAULT_TRANSCRIBE_MODEL
SUMMARY_MODEL = DEFAULT_SUMMARY_MODEL


def __getattr__(name: str):
    if name == "openai_client":
        return get_openai_client()
    if name == "openai_api_key":
        return get_openai_api_key()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
