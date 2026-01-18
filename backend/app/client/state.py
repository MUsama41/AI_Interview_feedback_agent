from typing import TypedDict, Optional, Dict

class AgentState(TypedDict):
    resume_text: Optional[str]
    jd_text: Optional[str]
    interview_text: Optional[str]
    parsed_resume: Optional[Dict]
    parsed_jd: Optional[Dict]
    interview_summary: Optional[str]
    report: Optional[str]
