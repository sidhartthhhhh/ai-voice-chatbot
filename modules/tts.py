from TTS.api import TTS
import tempfile

# Load model once
tts_model = TTS(model_name="tts_models/en/ljspeech/tacotron2-DDC", progress_bar=False, gpu=False)

def text_to_speech(text):
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        tts_model.tts_to_file(text=text, file_path=f.name)
        return f.name
