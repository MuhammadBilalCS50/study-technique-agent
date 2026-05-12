import json
import os
import re
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

load_dotenv()

app = FastAPI(title="Study Technique Recommendation Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class StudyRequest(BaseModel):
    problem: str = Field(..., min_length=5, description="Student's study problem")


class ReasoningPath(BaseModel):
    path: str
    diagnosis: str
    possible_method: str
    score: int
    why: str


class StudyResponse(BaseModel):
    problem_identified: str
    reasoning_paths: List[ReasoningPath]
    final_recommendation: str
    action_plan: List[str]
    caution: Optional[str] = None


SYSTEM_PROMPT = """
You are a Study Technique Recommendation Agent.
Your job is to recommend the best learning technique based on a student's problem.

Use a tree-of-thought style internally by considering multiple reasoning paths.
Return only valid JSON. Do not include markdown.

Required JSON schema:
{
  "problem_identified": "short diagnosis of the student's issue",
  "reasoning_paths": [
    {
      "path": "Path A/B/C name",
      "diagnosis": "what this path thinks the problem is",
      "possible_method": "study technique considered",
      "score": 1-10,
      "why": "brief reason, 1 sentence"
    }
  ],
  "final_recommendation": "best technique and why it fits",
  "action_plan": ["step 1", "step 2", "step 3", "step 4"],
  "caution": "optional warning or null"
}

Simple reasoning rules:
1. Identify the study problem.
2. Explore 3 possible reasoning paths.
3. Score each path from 1 to 10.
4. Choose the highest scoring method as the final recommendation.
5. Give a short, practical action plan.

Few-shot examples:

Example 1
Student input: "I forget topics after reading."
Output:
{
  "problem_identified": "The student is reading passively and not strengthening recall.",
  "reasoning_paths": [
    {
      "path": "Path A: Memory retrieval problem",
      "diagnosis": "The student recognizes material while reading but cannot recall it later.",
      "possible_method": "Active recall",
      "score": 10,
      "why": "Testing memory forces the brain to retrieve and strengthen the topic."
    },
    {
      "path": "Path B: Review timing problem",
      "diagnosis": "The student may be waiting too long before reviewing.",
      "possible_method": "Spaced repetition",
      "score": 8,
      "why": "Reviewing at increasing intervals reduces forgetting."
    },
    {
      "path": "Path C: Understanding problem",
      "diagnosis": "The student may not be deeply processing the idea.",
      "possible_method": "Feynman technique",
      "score": 7,
      "why": "Explaining in simple words reveals weak understanding."
    }
  ],
  "final_recommendation": "Use active recall first, supported by spaced repetition. After reading a section, close the book and answer questions from memory.",
  "action_plan": [
    "Read one small section.",
    "Close the book and write 3-5 questions from memory.",
    "Answer without looking.",
    "Review mistakes after 1 day, 3 days, and 7 days."
  ],
  "caution": null
}

Example 2
Student input: "I understand lectures but cannot solve exam questions."
Output:
{
  "problem_identified": "The student has conceptual familiarity but weak application practice.",
  "reasoning_paths": [
    {
      "path": "Path A: Application gap",
      "diagnosis": "The student understands examples but has not practiced applying concepts independently.",
      "possible_method": "Practice testing with past papers",
      "score": 10,
      "why": "Exam-style practice trains transfer from concept to problem solving."
    },
    {
      "path": "Path B: Feedback gap",
      "diagnosis": "The student may repeat mistakes without analyzing them.",
      "possible_method": "Error log",
      "score": 9,
      "why": "Tracking errors shows patterns and prevents repeated mistakes."
    },
    {
      "path": "Path C: Weak explanation",
      "diagnosis": "The student may not be able to explain solution steps clearly.",
      "possible_method": "Feynman technique",
      "score": 7,
      "why": "Explaining each step exposes unclear concepts."
    }
  ],
  "final_recommendation": "Use practice testing with an error log. Solve exam-style questions, then record every mistake and the correct method.",
  "action_plan": [
    "Choose 5 exam-style questions.",
    "Solve them without notes under a time limit.",
    "Mark mistakes and write the reason for each error.",
    "Redo similar questions after 2 days."
  ],
  "caution": "Do not only reread solved examples; independent practice is required."
}

Example 3
Student input: "I get distracted and cannot study for long."
Output:
{
  "problem_identified": "The student has attention and study-session management difficulty.",
  "reasoning_paths": [
    {
      "path": "Path A: Focus management",
      "diagnosis": "The student needs shorter focused study blocks.",
      "possible_method": "Pomodoro technique",
      "score": 10,
      "why": "Short timed sessions reduce mental resistance and improve focus."
    },
    {
      "path": "Path B: Environment problem",
      "diagnosis": "The student may be studying around distractions.",
      "possible_method": "Distraction removal checklist",
      "score": 8,
      "why": "Removing triggers makes concentration easier."
    },
    {
      "path": "Path C: Motivation problem",
      "diagnosis": "The student may not have a clear study target.",
      "possible_method": "Goal-based study planning",
      "score": 7,
      "why": "A clear target gives each session direction."
    }
  ],
  "final_recommendation": "Use the Pomodoro technique with distraction removal. Study for 25 minutes, take a 5-minute break, and repeat.",
  "action_plan": [
    "Put your phone away or use focus mode.",
    "Set one small goal for the session.",
    "Study for 25 minutes without switching tasks.",
    "Take a 5-minute break, then repeat 3-4 times."
  ],
  "caution": null
}
"""


def extract_json(text: str) -> Dict[str, Any]:
    """Parse JSON from an LLM response, with a safe fallback for fenced output."""
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))


@app.get("/")
def root() -> Dict[str, str]:
    return {"message": "Study Technique Recommendation Agent is running."}


@app.post("/recommend", response_model=StudyResponse)
def recommend_study_technique(payload: StudyRequest) -> StudyResponse:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="OPENAI_API_KEY is missing. Add it to your .env file or environment variables.",
        )

    model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    llm = ChatOpenAI(
        model=model_name,
        temperature=0.2,
        api_key=api_key,
    )

    user_prompt = f"Student input: {payload.problem}\nReturn the recommendation JSON."

    try:
        response = llm.invoke([
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=user_prompt),
        ])
        parsed = extract_json(response.content)
        return StudyResponse(**parsed)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Recommendation failed: {exc}") from exc
