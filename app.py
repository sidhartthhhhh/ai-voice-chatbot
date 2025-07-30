import streamlit as st
from streamlit_webrtc import webrtc_streamer, WebRtcMode
import av
import whisper
import torch
from io import BytesIO
import tempfile
import os

from chatbot import get_bot_response
from modules.memory import get_memory
from TTS.api import TTS

# --- Initialization ---
st.set_page_config(page_title="Voice Chatbot", layout="centered")
st.title("🎙️ Voice Chatbot with Whisper, DialoGPT, and TTS")

# Global state
if "recording" not in st.session_state:
    st.session_state.recording = False
if "audio_bytes" not in st.session_state:
    st.session_state.audio_bytes = None
if "user_input" not in st.session_state:
    st.session_state.user_input = ""
if "bot_response" not in st.session_state:
    st.session_state.bot_response = ""
if "chat_history" not in st.session_state:
    st.session_state.chat_history = None
if "memory" not in st.session_state:
    st.session_state.memory = get_memory()

# Whisper model
whisper_model = whisper.load_model("base")

# TTS
tts = TTS(model_name="tts_models/en/ljspeech/tacotron2-DDC", progress_bar=False, gpu=torch.cuda.is_available())

# Audio Processor
class AudioProcessor:
    def recv(self, frame: av.AudioFrame) -> av.AudioFrame:
        audio = frame.to_ndarray().flatten()
        st.session_state.audio_bytes = audio.tobytes()
        return frame

# UI layout
col1, col2, col3 = st.columns([1, 1, 1])
with col1:
    if st.button("🔴 Record"):
        st.session_state.recording = True
with col2:
    if st.button("✅ Submit"):
        st.session_state.recording = False
with col3:
    if st.button("🔄 Reset"):
        st.session_state.audio_bytes = None
        st.session_state.user_input = ""
        st.session_state.bot_response = ""
        st.session_state.chat_history = None
        st.session_state.memory = get_memory()
        st.success("Conversation reset!")

# Audio recording UI
if st.session_state.recording:
    webrtc_ctx = webrtc_streamer(
    key="audio",
    mode=WebRtcMode.SENDONLY,
    audio_receiver_size=1024,
    client_settings=ClientSettings(
        media_stream_constraints={"audio": True, "video": False},
        rtc_configuration={"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]},
    ),
)

    st.warning("Recording... Click Submit when done.")

# Once audio is recorded and Submit is clicked
if st.session_state.audio_bytes and not st.session_state.recording:
    st.subheader("🔊 Processing Audio...")
    with st.spinner("Transcribing..."):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            tmp.write(st.session_state.audio_bytes)
            tmp_path = tmp.name

        # Transcribe with Whisper
        try:
            result = whisper_model.transcribe(tmp_path)
            st.session_state.user_input = result["text"]
            os.remove(tmp_path)
        except Exception as e:
            st.error(f"Transcription failed: {e}")
            st.stop()

    st.success(f"You said: **{st.session_state.user_input}**")

    # Get bot response
    with st.spinner("Generating response..."):
        bot_response, updated_history = get_bot_response(
            st.session_state.chat_history,
            st.session_state.user_input
        )
        st.session_state.chat_history = updated_history
        st.session_state.bot_response = bot_response

        # Store in memory
        memory = st.session_state.memory
        memory.chat_memory.add_user_message(st.session_state.user_input)
        memory.chat_memory.add_ai_message(bot_response)

    st.markdown(f"🤖 Bot says: **{bot_response}**")

    # Speak response
    with st.spinner("Speaking..."):
        try:
            tts_audio = tts.tts(bot_response)
            tts_file = BytesIO()
            tts.save_wav(tts_audio, tts_file)
            st.audio(tts_file.getvalue(), format="audio/wav")
        except Exception as e:
            st.error(f"TTS failed: {e}")
