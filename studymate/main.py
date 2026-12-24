import os
import random
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

load_dotenv()
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None

app = FastAPI(title="StudyMate AI API", version="1.0.0",
              description="LLM-powered study assistant built with FastAPI.")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"],
                   allow_headers=["*"])

class AskRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=8000)
    mode: Literal["Explain simply", "Summarize", "Give examples", "Create quiz"] = "Explain simply"
    level: Literal["Beginner", "Intermediate", "Advanced"] = "Beginner"

class AskResponse(BaseModel):
    answer: str
    mode: str
    model: str

class QuizRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=8000)
    num_questions: int = Field(5, ge=5, le=10)
    level: Literal["Beginner", "Intermediate", "Advanced"] = "Beginner"

class Question(BaseModel):
    question: str
    options: list[str]
    correct_index: int
    explanation: str

class Quiz(BaseModel):
    title: str
    questions: list[Question]

@app.get("/")
def home():
    return {"message": "StudyMate AI API is running", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok", "llm_configured": client is not None, "model": MODEL}

@app.post("/ask", response_model=AskResponse)
def ask_ai(req: AskRequest):
    if client is None:
        raise HTTPException(status_code=503, detail="GEMINI_API_KEY is missing. Add it to your .env file.")
    tasks = {
        "Explain simply": """Teach the idea from zero. Use these headings: In one line, How it works
(short numbered steps), An everyday analogy (only one), Key takeaway.
Do not give a list of applications or examples.""",
        "Summarize": """Condense only. If the user pasted text, use only facts from that text.
Give a one-sentence overview, then 5-7 short bullets. Add no examples or analogies.""",
        "Give examples": """Define the idea in two sentences at most. Then give 4 clearly different,
specific, real-world examples, each with a heading, the situation, and how the idea applies.
For maths or programming topics, include worked examples or runnable code.""",
        "Create quiz": "Create five multiple-choice questions with four options each and an answer key."
    }
    depth = {
        "Beginner": "Use plain words, define every technical term, assume no background.",
        "Intermediate": "Assume the basics. Use correct terms and explain the reasons behind them.",
        "Advanced": "Be rigorous: mechanisms, edge cases, limitations and trade-offs."
    }
    system = f"""You are StudyMate, an accurate academic tutor.
{depth[req.level]}
{tasks[req.mode]}
Check facts, calculations and code before answering. Never invent facts, sources or numbers.
If you are unsure or the question is ambiguous, say so plainly."""
    prompt = req.question
    try:
        result = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(system_instruction=system, max_output_tokens=8192)
        )
        answer = (result.text or "").strip()
        if not answer:
            raise HTTPException(status_code=502, detail="The model returned an empty answer.")
        return AskResponse(answer=answer, mode=req.mode, model=MODEL)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Gemini request failed: {exc}")

@app.post("/quiz", response_model=Quiz)
def make_quiz(req: QuizRequest):
    if client is None:
        raise HTTPException(status_code=503, detail="GEMINI_API_KEY is missing. Add it to your .env file.")
    prompt = f"""Write exactly {req.num_questions} multiple-choice questions for a {req.level} student.
Each has exactly 4 distinct options, one correct answer (correct_index is 0-3) and a
one or two sentence explanation. Never refer to options by letter or position.
Give the quiz a short title. Do not invent facts.
Topic or source text:
{req.topic}"""
    try:
        result = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json", response_schema=Quiz,
                max_output_tokens=8192)
        )
        quiz = Quiz.model_validate_json(result.text or "")
        valid = [q for q in quiz.questions
                 if len(set(q.options)) == 4 and 0 <= q.correct_index < 4]
        if len(valid) < req.num_questions:
            raise ValueError("The model returned an incomplete quiz. Please try again.")
        quiz.questions = valid[:req.num_questions]
        for q in quiz.questions:  # shuffle so the answer position is not predictable
            correct = q.options[q.correct_index]
            random.shuffle(q.options)
            q.correct_index = q.options.index(correct)
        return quiz
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Quiz generation failed: {exc}")

@app.get("/models")
def models():
    return {"provider": "Google Gemini", "model": MODEL}
