from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import os
import shutil
from .client.utils import filter_speakers, pdf_to_markdown, convert_video_to_wav, SpeechToText
from .client.graph import graph

app = FastAPI(title="ATS Interview Feedback API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

stt_service = None

@app.post("/analyze")
async def analyze_interview(
    resume: UploadFile = File(...),
    jd: UploadFile = File(...),
    video: UploadFile = File(...)
):
    os.makedirs("uploads", exist_ok=True)
    resume_path = f"uploads/{resume.filename}"
    jd_path = f"uploads/{jd.filename}"
    video_path = f"uploads/{video.filename}"

    with open(resume_path, "wb") as f:
        shutil.copyfileobj(resume.file, f)
    with open(jd_path, "wb") as f:
        shutil.copyfileobj(jd.file, f)
    with open(video_path, "wb") as f:
        shutil.copyfileobj(video.file, f)

    resume_text = pdf_to_markdown(resume_path)
    jd_text = pdf_to_markdown(jd_path)
    
    wav_path = "uploads/temp.wav"
    convert_video_to_wav(video_path, wav_path)
    
    global stt_service
    if stt_service is None:
        stt_service = SpeechToText()
    
    transcript_data = stt_service.transcribe(wav_path)
    filtered_text = " ".join(filter_speakers(transcript_data, ["SPEAKER_01"]))

    initial_state = {
        "resume_text": resume_text,
        "jd_text": jd_text,
        "interview_text": filtered_text,
        "parsed_resume": {},
        "parsed_jd": {},
        "interview_summary": "",
        "report": ""
    }

    result = graph.invoke(initial_state)
    return {"report": result["report"]}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
