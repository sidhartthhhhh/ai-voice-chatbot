import whisper
from gtts import gTTS
from pydub import AudioSegment
import os
import uuid

model = whisper.load_model("base")  # or use "small" or "medium" if needed

def transcribe(audio_path):
    result = model.transcribe(audio_path)
    return result["text"]

def synthesize_response(text, out_path="response.mp3"):
    tts = gTTS(text)
    tts.save(out_path)
    return out_path
