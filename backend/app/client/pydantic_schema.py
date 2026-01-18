from pydantic import BaseModel
from typing import List, Optional, Dict

class InterviewResponse(BaseModel):
    speaker: str
    text: str

class AnalysisReport(BaseModel):
    strong_points: List[str]
    weak_points: List[str]
    suggestions: List[str]
    final_decision: str

class GraphState(BaseModel):
    resume_text: Optional[str] = None
    jd_text: Optional[str] = None
    interview_text: Optional[str] = None
    parsed_resume: Optional[Dict] = None
    parsed_jd: Optional[Dict] = None
    interview_summary: Optional[str] = None
    report: Optional[str] = None
