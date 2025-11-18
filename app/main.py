# app/main.py
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict

# Импортируем наши модули
from .questions import QUESTIONS
from .engine import calculate_profile

app = FastAPI(title="Naranjo Typology Service")

# Разрешаем запросы (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Модель данных, которую мы ждем от пользователя
class UserTestSubmission(BaseModel):
    # Словарь: ID вопроса -> Ответ (0.0, 0.5 или 1.0)
    answers: Dict[int, float]

# API 1: Получить список вопросов
@app.get("/api/questions")
def get_questions():
    # Отдаем фронтенду только текст и ID (скрываем веса, чтобы не подглядывали)
    return [{"id": q["id"], "text": q["text"]} for q in QUESTIONS]

# API 2: Отправить ответы и получить результат
@app.post("/api/submit")
def submit_test(submission: UserTestSubmission):
    result = calculate_profile(submission.answers)
    return result

# Подключаем папку static для HTML/CSS файлов
# Важно: это должно быть в конце файла
app.mount("/", StaticFiles(directory="static", html=True), name="static")