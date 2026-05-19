import whisper
import os 

os.environ["PATH"] += os.pathsep + r"C:\Users\USER-6\Downloads\ffmpeg\bin"

# Load Whisper Model
model = whisper.load_model("base")


def transcribe_audio(audio_path):

    result = model.transcribe(audio_path)

    return result