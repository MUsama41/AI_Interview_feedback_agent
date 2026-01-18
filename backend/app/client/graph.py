from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from .state import AgentState
from .config import ModelConfig
from .prompts import RESUME_PROMPT, JD_PROMPT, INTERVIEW_PROMPT, ANALYSIS_PROMPT
import json

def get_llm():
    return ChatGroq(groq_api_key=ModelConfig.groq_api_key, model_name=ModelConfig.llm_name)

def parse_resume_node(state: AgentState):
    llm = get_llm()
    response = llm.invoke(RESUME_PROMPT.format(text=state["resume_text"]))
    try:
        state["parsed_resume"] = json.loads(response.content)
    except:
        state["parsed_resume"] = {"raw": response.content}
    return state

def parse_jd_node(state: AgentState):
    llm = get_llm()
    response = llm.invoke(JD_PROMPT.format(text=state["jd_text"]))
    try:
        state["parsed_jd"] = json.loads(response.content)
    except:
        state["parsed_jd"] = {"raw": response.content}
    return state

def summarize_interview_node(state: AgentState):
    llm = get_llm()
    response = llm.invoke(INTERVIEW_PROMPT.format(text=state["interview_text"]))
    state["interview_summary"] = response.content
    return state

def analyze_candidate_node(state: AgentState):
    llm = get_llm()
    response = llm.invoke(ANALYSIS_PROMPT.format(
        resume=json.dumps(state["parsed_resume"]),
        jd=json.dumps(state["parsed_jd"]),
        interview=state["interview_summary"]
    ))
    state["report"] = response.content
    return state

def create_graph():
    workflow = StateGraph(AgentState)
    workflow.add_node("parse_resume", parse_resume_node)
    workflow.add_node("parse_jd", parse_jd_node)
    workflow.add_node("summarize_interview", summarize_interview_node)
    workflow.add_node("analyze_candidate", analyze_candidate_node)

    workflow.set_entry_point("parse_resume")
    workflow.add_edge("parse_resume", "parse_jd")
    workflow.add_edge("parse_jd", "summarize_interview")
    workflow.add_edge("summarize_interview", "analyze_candidate")
    workflow.add_edge("analyze_candidate", END)

    return workflow.compile()

graph = create_graph()
