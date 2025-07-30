import streamlit as st
from streamlit_webrtc import webrtc_streamer, AudioProcessorBase, ClientSettings
import av
import numpy as np
import soundfile as sf
import io
import os
import tempfile
import openai
import whisper
from gtts import gTTS
import uuid

# Set page config
st.set_page_config(page_title="AI Voice Chatbot", layout="centered")
st.title("🎤 AI Voice Chatbot")

# Initialize Whisper model
@st.cache_resource
def load_whisper_model():
    return whisper.load_model("base")

model = load_whisper_model()

def transcribe_audio(audio_path):
    try:
        result = model.transcribe(audio_path)
        return result["text"]
    except Exception as e:
        st.error(f"Error during transcription: {e}")
        return ""

def generate_tts_audio(text):
    try:
        tts = gTTS(text)
        temp_audio_path = os.path.join(tempfile.gettempdir(), f"tts_{uuid.uuid4()}.mp3")
        tts.save(temp_audio_path)
        return temp_audio_path
    except Exception as e:
        st.error(f"TTS generation failed: {e}")
        return None

class AudioProcessor(AudioProcessorBase):
    def __init__(self):
        self.audio_buffer = []
        self.sample_rate = None

    def recv(self, frame: av.AudioFrame) -> av.AudioFrame:
        audio = frame.to_ndarray().flatten()
        self.audio_buffer.extend(audio)
        self.sample_rate = frame.sample_rate
        return frame

    def get_audio_bytes(self):
        data = np.array(self.audio_buffer).astype(np.float32)
        with io.BytesIO() as buffer:
            sf.write(buffer, data, samplerate=self.sample_rate, format="WAV")
            return buffer.getvalue()

# Session state variables
if "audio_data" not in st.session_state:
    st.session_state.audio_data = None
if "reset" not in st.session_state:
    st.session_state.reset = False
if "user_text" not in st.session_state:
    st.session_state.user_text = ""

# UI Controls
ctx = webrtc_streamer(
    key="send_audio",
    mode="SENDONLY",
    in_audio_enabled=True,
    client_settings=ClientSettings(media_stream_constraints={"audio": True, "video": False}),
    audio_processor_factory=AudioProcessor,
)

if ctx.audio_processor:
    if st.button("✅ Submit Voice"):
        with st.spinner("💾 Saving audio..."):
            audio_bytes = ctx.audio_processor.get_audio_bytes()
            temp_audio_path = os.path.join(tempfile.gettempdir(), f"recording_{uuid.uuid4()}.wav")
            with open(temp_audio_path, "wb") as f:
                f.write(audio_bytes)
            st.session_state.audio_data = temp_audio_path

        with st.spinner("🔤 Transcribing audio..."):
            st.session_state.user_text = transcribe_audio(temp_audio_path)

        if st.session_state.user_text:
            st.success("🗣️ You said:")
            st.write(st.session_state.user_text)

            with st.spinner("🧠 Generating response..."):
                response_text = f"You said: {st.session_state.user_text}"
                tts_audio_path = generate_tts_audio(response_text)
                if tts_audio_path:
                    st.audio(tts_audio_path)
        else:
            st.warning("⚠️ Could not understand audio. Please try again.")

    if st.button("🔄 Reset"):
        st.session_state.audio_data = None
        st.session_state.user_text = ""
        st.session_state.reset = True
        st.experimental_rerun()