# AI Voice Chatbot

A prototype voice assistant: it turns speech into text, generates a reply and reads it aloud.

## How it works

1. **Whisper** turns the recording into text.
2. **DialoGPT** writes a reply.
3. **Coqui TTS** turns the reply into speech.

The interface is built with Streamlit. The models run on your own computer, so no API key is needed.

## Run it

You need Python 3.10 and FFmpeg. The first start downloads several large models.

```bash
git clone https://github.com/sidhartthhhhh/ai-voice-chatbot.git
cd ai-voice-chatbot
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

This is an experiment, and browser recording is still unfinished.
