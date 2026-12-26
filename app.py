import json

import streamlit as st
import streamlit.components.v1 as components
from pathlib import Path
from AudioTools.audio_tools import convert_to_mp3_flexStr, split_audio_buffer_with_overlap
from LLMFeatures.LLMFeatures import transcript_all
from backend.core.config import (
    DEFAULT_CHUNK_MS,
    DEFAULT_OVERLAP_MS,
    get_openai_client,
    get_summary_model,
)
from io import BytesIO

st.set_page_config(page_title="Summarize meetings", layout="wide")
st.markdown("# Summarize meetings")

if "mp3_bytes" not in st.session_state:
    st.session_state.mp3_bytes = None
if "mp3_name" not in st.session_state:
    st.session_state.mp3_name = None
if "transcript" not in st.session_state:
    st.session_state.transcript = None
if "show_transcript_dialog" not in st.session_state:
    st.session_state.show_transcript_dialog = False
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []

col1_setings, col2_output = st.columns([3, 7], gap="medium", vertical_alignment="top")

with col1_setings:
    with st.container(border=True):
        st.subheader("Audio source")
        audio_filename = st.file_uploader(label = "Upload audio file:")

        if st.button("Convert to MP3", width="stretch"):
            if audio_filename is None:
                st.warning("Upload an audio file first.")
            else:
                out_dir = Path("Audios/converted") ## Here the audios will be saved
                filename = audio_filename.name

                with st.spinner("Converting to mp3...", show_time = True):
                    audio, audio_path = convert_to_mp3_flexStr(input_audio = audio_filename,
                                   out_dir = out_dir,
                                   filename = filename)
                    buffer = BytesIO()
                    audio.export(buffer, format = "mp3", bitrate = "64k")
                    buffer.seek(0)
                    st.session_state.mp3_bytes = buffer.getvalue()
                    st.session_state.mp3_name = audio_path.name
                    st.session_state.transcript = None

                st.download_button(label = "Download MP3",
                                   data = st.session_state.mp3_bytes,
                                   file_name = audio_path.name,
                                   mime = "audio/mpeg",
                                   icon = ":material/download:",
                                   width = "stretch")
        elif st.session_state.mp3_bytes is not None:
            st.download_button(label = "Download MP3",
                               data = st.session_state.mp3_bytes,
                               file_name = st.session_state.mp3_name or "audio.mp3",
                               mime = "audio/mpeg",
                               icon = ":material/download:",
                               width = "stretch")


@st.dialog("Full transcription")
def show_transcript_dialog():
    transcript = st.session_state.transcript or ""
    st.text_area("Transcription", value=transcript, height=320, disabled=True)
    components.html(
        f"""
        <button onclick='navigator.clipboard.writeText({json.dumps(transcript)})'
                style="padding: 0.4rem 0.8rem; cursor: pointer;">
            copy
        </button>
        """,
        height=50,
    )


with col2_output:
    with st.container(border=True):
        st.subheader("Transcription")
        transcribe_disabled = audio_filename is None
        if st.button("Transcribe audio", disabled=transcribe_disabled, width="stretch"):
            with st.spinner("Transcribing audio...", show_time=True):
                if st.session_state.mp3_bytes is None:
                    out_dir = Path("Audios/converted")
                    audio_filename.seek(0)
                    audio, audio_path = convert_to_mp3_flexStr(
                        input_audio=audio_filename,
                        out_dir=out_dir,
                        filename=audio_filename.name,
                    )
                    buffer = BytesIO()
                    audio.export(buffer, format="mp3", bitrate="64k")
                    buffer.seek(0)
                    st.session_state.mp3_bytes = buffer.getvalue()
                    st.session_state.mp3_name = audio_path.name

                mp3_buffer = BytesIO(st.session_state.mp3_bytes)
                mp3_buffer.name = st.session_state.mp3_name or "audio.mp3"
                parts = split_audio_buffer_with_overlap(
                    mp3_buffer,
                    chunk_ms=DEFAULT_CHUNK_MS,
                    overlap_ms=DEFAULT_OVERLAP_MS,
                )
                transcript, _segments = transcript_all(parts, get_openai_client())
                st.session_state.transcript = transcript

        if st.session_state.transcript:
            preview = st.session_state.transcript[:200] + "..."
            with st.container(border=True):
                st.write(preview)
                if st.button("see more", width="stretch"):
                    show_transcript_dialog()
        else:
            st.caption("No transcription yet.")


def _chat_reply() -> str:
    """Ask the same OpenAI client used by the app, with a chat-capable model."""
    transcript = st.session_state.transcript
    system_prompt = (
        "Eres un asistente que ayuda a entender reuniones a partir de su transcripción. "
        "Responde de forma clara y concisa. No inventes información."
    )
    if transcript:
        system_prompt += f"\n\nTranscripción de la reunión:\n{transcript}"
    else:
        system_prompt += "\n\nTodavía no hay una transcripción cargada."

    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(st.session_state.chat_messages)

    response = get_openai_client().chat.completions.create(
        model=get_summary_model(),
        messages=messages,
    )
    return response.choices[0].message.content.strip()


st.divider()
with st.container(border=True):
    st.subheader("Chat")
    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    user_message = st.chat_input("Write a message")
    if user_message:
        st.session_state.chat_messages.append({"role": "user", "content": user_message})
        with st.spinner("Thinking..."):
            assistant_message = _chat_reply()
        st.session_state.chat_messages.append(
            {"role": "assistant", "content": assistant_message}
        )
        st.rerun()
