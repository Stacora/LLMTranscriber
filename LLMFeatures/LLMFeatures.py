"""Canonical transcription and conversational-summary helpers.

These functions can be used from Python without Streamlit or FastAPI.
The OpenAI client is injected by the caller; this module does not create it.
"""

from __future__ import annotations

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from backend.core.config import get_summary_model, get_transcribe_model

SUMMARY_SYSTEM_PROMPT = (
    "Eres un asistente que organiza transcripciones en Markdown claro. "
    "Devuelve solo el texto final en Markdown, sin comentarios adicionales."
)

SUMMARY_USER_PROMPT_TEMPLATE = (
    "Organiza este transcript en secciones con encabezados y viñetas estilo slack cuando aplique."
    "Integra una sección que indique que tareas se establecieron, y que tareas quedaron pendientes, si se aplica."
    "También menciona quienes son responsables de dichas tareas de la siguiente forma: participante -> Tarea"
    "Integra una seccion que indique los siguientes pasos"
    "No inventes información.\n\n"
    "Transcript:\n{raw_transcript}"
)


## Transcrition Function
def handle_audio_input(audio, model):
    """Transcribe audio input using Whisper"""
    if audio is None:
        return ""

    try:
        close_after = False
        if hasattr(audio, "read"):
            audio_file = audio
            audio_file.seek(0)
            if not getattr(audio_file, "name", None):
                audio_file.name = "audio.mp3"
        else:
            audio_file = open(audio, "rb")
            close_after = True

        try:
            transcript = model.audio.transcriptions.create(
                model=get_transcribe_model(),
                file=audio_file
            )
            return transcript.text
        finally:
            if close_after:
                audio_file.close()
    except Exception as e:
        return f"Error transcribing audio: {str(e)}"


def _segment_key(index: int) -> str:
    """Return a stable 1-based key so a single segment still uses part1."""
    return f"part{index}"


## Transcript all scripts
def transcript_all(listAudios, model):
    transcripts = {}
    whole_script = ''
    for index, audio_path in enumerate(listAudios, start=1):
        transcript_text = handle_audio_input(audio_path, model)
        transcripts[_segment_key(index)] = {
            'path': audio_path,
            'transcript': transcript_text,
        }
        whole_script += transcript_text

    return whole_script, transcripts


def organize_transcript(raw_transcript, model):
    """Organize a transcript into the conversational Markdown summary used by notebook 02."""
    organized_response = model.responses.create(
        model=get_summary_model(),
        input=[
            {
                "role": "system",
                "content": SUMMARY_SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": SUMMARY_USER_PROMPT_TEMPLATE.format(
                    raw_transcript=raw_transcript
                ),
            },
        ],
    )
    return organized_response.output_text.strip()
