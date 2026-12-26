"""Central configuration for models, paths, and environment variables.

External service clients are created lazily. Importing this module does not
call OpenAI or load credentials into a live client.
"""

from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
AUDIOS_DIR = PROJECT_ROOT / "Audios"
CONVERTED_DIR = AUDIOS_DIR / "converted"
TRANSCRIPTIONS_DIR = PROJECT_ROOT / "Transcriptions"
SUMMARIES_DIR = PROJECT_ROOT / "Resumenes"

DEFAULT_TRANSCRIBE_MODEL = "whisper-1"
DEFAULT_SUMMARY_MODEL = "gpt-4o-mini"
DEFAULT_CHUNK_MS = 20 * 60 * 1000
DEFAULT_OVERLAP_MS = 2000

_ENV_LOADED = False
_OPENAI_CLIENT = None


def load_environment() -> None:
    """Load `.env` from the project root, then `backend/.env` if present."""
    global _ENV_LOADED
    if _ENV_LOADED:
        return

    from dotenv import load_dotenv

    load_dotenv(PROJECT_ROOT / ".env", override=True)
    backend_env = PROJECT_ROOT / "backend" / ".env"
    if backend_env.exists():
        load_dotenv(backend_env, override=False)
    _ENV_LOADED = True


def get_openai_api_key() -> str | None:
    load_environment()
    return os.getenv("OPENAI_API_KEY")


def get_transcribe_model() -> str:
    load_environment()
    return os.getenv("OPENAI_TRANSCRIBE_MODEL", DEFAULT_TRANSCRIBE_MODEL)


def get_summary_model() -> str:
    load_environment()
    return os.getenv("OPENAI_SUMMARY_MODEL", DEFAULT_SUMMARY_MODEL)


def get_openai_client():
    """Return a shared OpenAI client, creating it on first use."""
    global _OPENAI_CLIENT
    if _OPENAI_CLIENT is None:
        from openai import OpenAI

        _OPENAI_CLIENT = OpenAI(api_key=get_openai_api_key())
    return _OPENAI_CLIENT


def reset_runtime_state() -> None:
    """Clear cached client and env flag. Used by tests."""
    global _ENV_LOADED, _OPENAI_CLIENT
    _ENV_LOADED = False
    _OPENAI_CLIENT = None
