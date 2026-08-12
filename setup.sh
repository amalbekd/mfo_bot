#!/bin/bash

echo "🚀 Начинаем сборку структуры проекта 1КРЕДИТ AI Agent..."

# 1. Создаем структуру директорий
mkdir -p app/api/v1 app/core app/db app/services app/schemas data

# 2. Создаем файл зависимостей pyproject.toml
cat << 'EOC' > pyproject.toml
[project]
name = "1kredit-ai-bot"
version = "0.1.0"
description = "WhatsApp AI Agent for 1KREDIT MFO"
readme = "README.md"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.110.0",
    "uvicorn>=0.28.0",
    "pydantic>=2.6.0",
    "google-generativeai>=0.4.0",
    "httpx>=0.27.0",
    "pandas>=2.2.0",
    "openpyxl>=3.1.2",
    "python-dotenv>=1.0.1",
]
EOC

# 3. Переменные окружения (.env)
cat << 'EOC' > .env
PROJECT_NAME="1KREDIT AI Agent"
ENV="development"

# GREEN-API
GREEN_API_INSTANCE_ID="1101000000"
GREEN_API_TOKEN="d75b3b6631214eb3b6a1234567890abcdef"
MANAGER_PHONE="77011234567@c.us"

# Gemini API Key (получить в Google AI Studio)
GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
EOC

# 4. Файл init в пакетах
touch app/__init__.py app/api/__init__.py app/api/v1/__init__.py app/core/__init__.py app/services/__init__.py app/schemas/__init__.py

# 5. Модуль FAQ (data/faq.json)
cat << 'EOC' > data/faq.json
[
  {
    "category": "rates",
    "topic": "процентная ставка и условия",
    "keywords": ["ставка", "процент", "под какой процент", "канша процент"],
    "answer_ru": "Ставка рассчитывается индивидуально и составляет от 2% в месяц (ГЭСВ от 24%). Точные условия рассчитываются после оценки авто.",
    "answer_kk": "Сыйақы мөлшерлемесі жеке есептеледі және айына 2%-дан басталады. Нақты шарттар автокөлікті бағалағаннан кейін белгілі болады."
  },
  {
    "category": "documents",
    "topic": "необходимые документы",
    "keywords": ["документы", "документтер", "что нужно", "не керек", "удостоверение", "техпаспорт"],
    "answer_ru": "Для оформления понадобятся только удостоверение личности и техпаспорт на автомобиль (СРТС).",
    "answer_kk": "Рәсімдеу үшін тек жеке куәлік пен автокөліктің тіркеу куәлігі (техпаспорт) қажет."
  },
  {
    "category": "car_keeping",
    "topic": "остается ли авто у клиента",
    "keywords": ["машина остается", "авто у меня", "айдап журемин бе", "залокта калама"],
    "answer_ru": "Да, автомобиль остаётся в вашем пользовании, вы продолжаете на нём ездить.",
    "answer_kk": "Иә, автокөлік өзіңізде қалады, сіз оны әрі қарай жүргізе аласыз."
  },
  {
    "category": "working_hours",
    "topic": "график работы и адреса",
    "keywords": ["режим работы", "адрес", "мекенжай", "кашанга дейин", "график"],
    "answer_ru": "Наши филиалы работают с понедельника по субботу с 09:00 до 19:00.",
    "answer_kk": "Бөлімшелеріміз дүйсенбіден сенбіге дейін сағат 09:00-ден 19:00-ге дейін жұмыс істейді."
  }
]
EOC

# 6. app/services/faq_service.py
cat << 'EOC' > app/services/faq_service.py
import json
import os

class FAQService:
    def __init__(self, faq_file_path: str = "data/faq.json"):
        self.faq_file_path = faq_file_path
        self.faq_data = []
        self.load_faq()

    def load_faq(self):
        if os.path.exists(self.faq_file_path):
            with open(self.faq_file_path, "r", encoding="utf-8") as f:
                self.faq_data = json.load(f)

    def get_faq_context_for_llm(self) -> str:
        context = "БАЗА ЗНАНИЙ (FAQ):\n"
        for item in self.faq_data:
            context += f"- Тема: {item['topic']}\n  Ответ (RU): {item['answer_ru']}\n  Ответ (KK): {item['answer_kk']}\n"
        return context
EOC

# 7. app/services/pledge_policy.py
cat << 'EOC' > app/services/pledge_policy.py
import pandas as pd
import os
from typing import Tuple

class PledgePolicyService:
    def __init__(self, excel_path: str = "data/pledge_policy.xlsx"):
        self.excel_path = excel_path
        self.load_policy()

    def load_policy(self):
        if os.path.exists(self.excel_path):
            try:
                self.df_cars = pd.read_excel(self.excel_path, sheet_name="Cars")
                self.df_cities = pd.read_excel(self.excel_path, sheet_name="Cities")
                return
            except Exception as e:
                print(f"Ошибка чтения Excel: {e}")
        
        # Резервные дефолтные правила
        self.df_cars = pd.DataFrame([
            {"mark": "Toyota", "model": "Camry", "min_year": 2005},
            {"mark": "Hyundai", "model": "Accent", "min_year": 2010},
            {"mark": "Kia", "model": "Rio", "min_year": 2010}
        ])
        self.df_cities = pd.DataFrame([{"city": "Алматы"}, {"city": "Астана"}, {"city": "Шымкент"}])

    def check_car(self, city: str, mark: str, model: str, year: int, steering: str) -> Tuple[bool, str]:
        allowed_cities = [c.lower() for c in self.df_cities['city'].tolist()]
        if city.lower() not in allowed_cities:
            return False, "Регион не входит в залоговую политику"

        if "прав" in steering.lower() or "right" in steering.lower():
            return False, "Праворульные авто не принимаются"

        match = self.df_cars[
            (self.df_cars['mark'].str.lower() == mark.lower()) & 
            (self.df_cars['model'].str.lower() == model.lower())
        ]

        if match.empty:
            return False, "Марка или модель отсутствует в залоговой политике"

        min_year = match.iloc[0]['min_year']
        if year < min_year:
            return False, f"Год выпуска ниже допустимого ({min_year})"

        return True, "Успешно"
EOC

# 8. app/services/llm_service.py
cat << 'EOC' > app/services/llm_service.py
import google.generativeai as genai
import json
import os
from app.services.faq_service import FAQService

faq_service = FAQService()

genai.configure(api_key=os.getenv("GEMINI_API_KEY", ""))

SYSTEM_INSTRUCTION = f"""
Ты — AI Agent МФО «1КРЕДИТ» (Казахстан). Разговаривай вежливо, коротко (1-3 предложения), без юридических терминов.

{faq_service.get_faq_context_for_llm()}

ПРАВИЛА:
1. Никогда не обещай кредит и не используй слово "одобрено". Используй только "предварительно", "после проверки/осмотра".
2. Понимай казахский, русский, суржик и транслит. Отвечай на языке клиента.
3. Ошибки клиента не исправляй.
4. Твоя цель при заявке — собрать данные: Имя, Город, Марку авто, Модель авто, Год выпуска, Расположение руля (левый/правый), Желаемую сумму.
5. Задавай СТРОГО ПО ОДНОМУ вопросу за раз для отсутствующих данных.
6. Если вопрос из БАЗЫ ЗНАНИЙ (FAQ) — бери ответ СТРОГО из нее.

Верни JSON:
{{
    "user_language": "ru" | "kk",
    "extracted_data": {{
        "client_name": string | null,
        "city": string | null,
        "car_mark": string | null,
        "car_model": string | null,
        "car_year": integer | null,
        "steering_wheel": "left" | "right" | null,
        "desired_amount": string | null
    }},
    "bot_reply": "Текст ответа клиенту"
}}
"""

class LLMService:
    def __init__(self):
        self.model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            generation_config={"response_mime_type": "application/json"}
        )

    async def process_message(self, user_message: str, current_context: dict) -> dict:
        prompt = f"""
        System: {SYSTEM_INSTRUCTION}
        Контекст собранных ранее данных: {json.dumps(current_context, ensure_ascii=False)}
        Сообщение клиента: "{user_message}"
        """
        try:
            response = self.model.generate_content(prompt)
            return json.loads(response.text)
        except Exception as e:
            print(f"LLM Error: {e}")
            return {
                "user_language": "ru",
                "extracted_data": {},
                "bot_reply": "Здравствуйте! Чем я могу вам помочь по микрокредитам под залог авто?"
            }
EOC

# 9. main.py
cat << 'EOC' > main.py
from fastapi import FastAPI, Request, BackgroundTasks
import httpx
import os
from dotenv import load_dotenv

load_dotenv()

from app.services.llm_service import LLMService
from app.services.pledge_policy import PledgePolicyService

app = FastAPI(title="1KREDIT AI Agent API")

llm_service = LLMService()
policy_service = PledgePolicyService()

sessions = {}

GREEN_INSTANCE = os.getenv("GREEN_API_INSTANCE_ID")
GREEN_TOKEN = os.getenv("GREEN_API_TOKEN")
MANAGER_PHONE = os.getenv("MANAGER_PHONE")

async def send_whatsapp_message(chat_id: str, text: str):
    url = f"https://api.green-api.com/waInstance{GREEN_INSTANCE}/sendMessage/{GREEN_TOKEN}"
    payload = {"chatId": chat_id, "message": text}
    async with httpx.AsyncClient() as client:
        await client.post(url, json=payload)

@app.post("/webhook/green-api")
async def receive_webhook(request: Request, background_tasks: BackgroundTasks):
    data = await request.json()
    
    if data.get("typeWebhook") != "incomingMessageReceived":
        return {"status": "ignored"}

    message_data = data.get("messageData", {})
    if message_data.get("typeMessage") != "textMessage":
        return {"status": "non_text_message"}

    sender_id = data.get("senderData", {}).get("chatId")
    sender_phone = data.get("senderData", {}).get("sender", "").replace("@c.us", "")
    user_text = message_data.get("textMessageData", {}).get("textMessage", "")

    if sender_id not in sessions:
        sessions[sender_id] = {
            "client_name": None, "city": None, "car_mark": None, 
            "car_model": None, "car_year": None, "steering_wheel": None, 
            "desired_amount": None
        }

    llm_result = await llm_service.process_message(user_text, sessions[sender_id])
    
    extracted = llm_result.get("extracted_data", {})
    for k, v in extracted.items():
        if v is not None:
            sessions[sender_id][k] = v

    ctx = sessions[sender_id]
    required_fields = ["city", "car_mark", "car_model", "car_year", "steering_wheel"]
    all_collected = all(ctx[field] is not None for field in required_fields)

    if all_collected:
        is_passed, reason = policy_service.check_car(
            city=ctx["city"],
            mark=ctx["car_mark"],
            model=ctx["car_model"],
            year=int(ctx["car_year"]),
            steering=ctx["steering_wheel"]
        )

        if is_passed:
            bot_reply = "По указанным параметрам автомобиль предварительно соответствует требованиям. Ваше обращение передано менеджеру. В ближайшее время с Вами свяжутся."
            manager_msg = (
                f"🚨 *НОВОЕ ОБРАЩЕНИЕ (1КРЕДИТ)*\n\n"
                f"Имя: {ctx.get('client_name') or 'Не указано'}\n"
                f"Телефон: +{sender_phone}\n"
                f"Город: {ctx['city']}\n"
                f"Марка: {ctx['car_mark']}\n"
                f"Модель: {ctx['car_model']}\n"
                f"Год: {ctx['car_year']}\n"
                f"Руль: {ctx['steering_wheel']}\n"
                f"Желаемая сумма: {ctx.get('desired_amount') or 'Не указана'}\n"
                f"Исходное сообщение: {user_text}"
            )
            background_tasks.add_task(send_whatsapp_message, MANAGER_PHONE, manager_msg)
        else:
            bot_reply = "К сожалению, по указанным параметрам оформление микрокредита невозможно."
            
        sessions[sender_id] = {k: None for k in sessions[sender_id]}
    else:
        bot_reply = llm_result.get("bot_reply")

    background_tasks.add_task(send_whatsapp_message, sender_id, bot_reply)
    return {"status": "ok"}
EOC

# 10. Генератор файла Залоговой политики в Excel (generate_policy.py)
cat << 'EOC' > generate_policy.py
import pandas as pd

df_cars = pd.DataFrame([
    {"mark": "Toyota", "model": "Camry", "min_year": 2005},
    {"mark": "Toyota", "model": "Corolla", "min_year": 2005},
    {"mark": "Hyundai", "model": "Accent", "min_year": 2010},
    {"mark": "Hyundai", "model": "Elantra", "min_year": 2010},
    {"mark": "Kia", "model": "Rio", "min_year": 2010},
])

df_cities = pd.DataFrame([
    {"city": "Алматы"},
    {"city": "Астана"},
    {"city": "Шымкент"}
])

with pd.ExcelWriter("data/pledge_policy.xlsx", engine="openpyxl") as writer:
    df_cars.to_excel(writer, sheet_name="Cars", index=False)
    df_cities.to_excel(writer, sheet_name="Cities", index=False)

print("✅ Файл data/pledge_policy.xlsx сгенерирован!")
EOC

echo "✅ Структура проекта полностью сформирована!"
