from fastapi import FastAPI
from pydantic import BaseModel
import json
import os

app = FastAPI(title="NGALP Feedback API (Local Data)")

# ---------- LOAD QUESTIONS ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "..", "data", "questions_with_difficulty.json")

with open(DATA_PATH, "r", encoding="utf-8") as f:
    QUESTIONS = json.load(f)
# -----------------------------------

class FeedbackRequest(BaseModel):
    questionId: str
    studentAnswer: str

@app.post("/ai/feedback")
def generate_feedback(req: FeedbackRequest):
    # 1️⃣ Find question
    question = next((q for q in QUESTIONS if q["_id"] == req.questionId), None)
    if not question:
        return {"error": "Question not found"}

    correct_answer = question["correctAnswer"]
    chapter = question["chapter"]
    difficulty_numeric = question.get("difficulty_numeric", 2)

    # 2️⃣ Simple correctness check (V1 baseline)
    is_correct = req.studentAnswer.strip().lower() in correct_answer.lower()

    # 3️⃣ Feedback generation (answer-grounded)
    if is_correct:
        feedback = "Your answer is correct and matches the expected concept."
        confidence = "high"
    else:
        feedback = (
            "Your answer is not fully correct. "
            f"The correct explanation is: {correct_answer}"
        )
        confidence = "low" if difficulty_numeric >= 2 else "medium"

    return {
        "questionId": req.questionId,
        "isCorrect": is_correct,
        "feedback": feedback,
        "revise": chapter,
        "confidence": confidence
    }
