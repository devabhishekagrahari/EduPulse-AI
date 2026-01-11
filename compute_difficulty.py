import requests
import re
import json

# ---------- CONFIG ----------
API_URL = "https://edupulse-nim5.onrender.com/api/questions"
TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6IjY5MmE4ZjczOGM1NGM3ZjVlZDIxYTU4NCIsImlhdCI6MTc2ODEwODkxOSwiZXhwIjoxNzY4MTEyNTE5fQ.w1dWUmkgT-hk_77GRTMTN9NL4ZwwSxcGHuA_kbXnQKc"
OUTPUT_FILE = "questions_with_difficulty.json"
# ----------------------------

headers = {
    "Authorization": f"Bearer {TOKEN}"
}

response = requests.get(API_URL, headers=headers)
response.raise_for_status()

questions = response.json()

base_map = {"Easy": 1, "Medium": 2, "Hard": 3}
type_adjustment = {
    "True/False": -0.5,
    "MCQ": 0,
    "Short Answer": 0.5
}

def compute_difficulty(q):
    score = base_map.get(q.get("difficulty"), 2)

    score += type_adjustment.get(q.get("type", ""), 0)

    text = q.get("questionText", "").lower()

    if re.search(r"\bdefine\b|\bwhat is\b", text):
        score -= 0.5
    if re.search(r"\bwhy\b|\banalyze\b|\bcompare\b", text):
        score += 0.5
    if re.search(r"\bderive\b|\bprove\b|\bjustify\b", text):
        score += 1

    return round(min(3, max(1, score)))

for q in questions:
    q["difficulty_numeric"] = compute_difficulty(q)

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(questions, f, indent=2)

print(f"✅ Saved {len(questions)} questions with difficulty_numeric")
