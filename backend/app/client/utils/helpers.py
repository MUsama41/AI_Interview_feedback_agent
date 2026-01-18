import os
import json
import re
from pdf2markdown4llm import PDF2Markdown4LLM
from PyPDF2 import PdfReader
from pyannote.audio import Pipeline
from pydub import AudioSegment
from faster_whisper import WhisperModel
from ..config import FilePaths, ModelConfig

def read_file(filepath):
    try:
        _, ext = os.path.splitext(filepath)
        ext = ext.lower()
        if ext == ".json":
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        elif ext in [".txt", ".md"]:
            with open(filepath, "r", encoding="utf-8") as f:
                return f.read()
        return None
    except Exception:
        return None

def save_temp_file(content=None, filename="temp_file", output_dir=".", as_json=False):
    try:
        os.makedirs(output_dir, exist_ok=True)
        path = os.path.join(output_dir, filename)
        if as_json:
            if not filename.endswith(".json"):
                path += ".json"
            with open(path, "w", encoding="utf-8") as f:
                json.dump(content, f, indent=4)
        else:
            with open(path, "wb") as f:
                f.write(content)
        return path
    except Exception:
        return ""

class SpeechToText:
    def __init__(self):
        self.model = WhisperModel(ModelConfig.stt_modelname, device=ModelConfig.stt_device)
        self.diarization_pipeline = Pipeline.from_pretrained(
            ModelConfig.diarization_model,
            use_auth_token=ModelConfig.hf_token
        )

    def transcribe(self, audio_file):
        diarization = self.diarization_pipeline(audio_file)
        audio = AudioSegment.from_file(audio_file)
        transcript = []
        for turn, _, speaker in diarization.itertracks(yield_label=True):
            start_ms, end_ms = int(turn.start * 1000), int(turn.end * 1000)
            segment = audio[start_ms:end_ms]
            segment.export("temp_seg.wav", format="wav")
            segments, _ = self.model.transcribe("temp_seg.wav")
            text = " ".join([s.text for s in segments])
            transcript.append({"speaker": speaker, "text": text})
        os.remove("temp_seg.wav")
        return transcript

def filter_speakers(data, speaker_ids):
    sentences = []
    for item in data:
        if item.get("speaker") in speaker_ids:
            text = item.get("text", "")
            parts = re.split(r'(?<=[.!?])\s+', text.strip())
            sentences.extend([s for s in parts if s])
    return sentences

def pdf_to_markdown(file_path):
    try:
        converter = PDF2Markdown4LLM()
        return converter.convert(file_path)
    except Exception:
        return ""

def convert_video_to_wav(video_path, output_path):
    try:
        audio = AudioSegment.from_file(video_path, format="mp4")
        audio.export(output_path, format="wav")
        return output_path
    except Exception:
        return ""
