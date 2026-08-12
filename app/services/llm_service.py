import json
import os
import httpx

class LLMService:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            print("❌ [CRITICAL ERROR]: GEMINI_API_KEY отсутствует!")

    async def process_message(self, user_text: str, current_context: dict) -> dict:
        prompt = f"""
Ты — вежливый AI-консультант компании "1КРЕДИТ".
Твоя задача — проконсультировать клиента и собрать данные для оформления авто в залог.

ТЕКУЩИЕ СОБРАННЫЕ ДАННЫЕ О КЛИЕНТЕ:
{json.dumps(current_context, ensure_ascii=False, indent=2)}

НОВОЕ СООБЩЕНИЕ КЛИЕНТА:
"{user_text}"

ИНСТРУКЦИИ И ЛОГИКА ДИАЛОГА:
1. Проанализируй сообщение пользователя и извлеки любые доступные параметры:
   - client_name: имя клиента (если представился)
   - city: город (например, "Алматы")
   - car_mark: марка авто (например, "Toyota")
   - car_model: модель авто (например, "Camry")
   - car_year: год выпуска (число, например, 2018)
   - steering_wheel: расположение руля ("левый" или "правый")
   - desired_amount: желаемая сумма кредита

2. Логика ответа (bot_reply):
   - Если client_name равно null в ТЕКУЩИХ СОБРАННЫХ ДАННЫХ и пользователь НЕ назвал своё имя в новом сообщении:
     Поздоровайся и спроси, как к нему можно обращаться (узнай имя). Никаких других вопросов про авто пока не задавай!
   - Если client_name уже известно (или пользователь его только что назвал):
     Обратись к клиенту по имени и спроси следующий не зафиксированный параметр (город, марка/модель авто и т.д.).

ВЕРНИ ОТВЕТ СТРОГО В ФОРМАТЕ JSON:
{{
  "extracted_data": {{
    "client_name": string_или_null,
    "city": string_или_null,
    "car_mark": string_или_null,
    "car_model": string_или_null,
    "car_year": integer_или_null,
    "steering_wheel": string_или_null,
    "desired_amount": string_или_null
  }},
  "bot_reply": "Текст ответа пользователю"
}}
"""

        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "response_mime_type": "application/json",
                "temperature": 0.2
            }
        }

        candidate_models = [
            "gemini-flash-latest",
            "gemini-2.5-flash-lite",
            "gemini-pro-latest"
        ]

        async with httpx.AsyncClient(timeout=30.0) as client:
            for model_id in candidate_models:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_id}:generateContent?key={self.api_key}"
                try:
                    response = await client.post(url, json=payload)
                    if response.status_code == 200:
                        result_data = response.json()
                        raw_text = result_data["candidates"][0]["content"]["parts"][0]["text"]
                        print(f"✅ [REST SUCCESS - {model_id}]:", raw_text)
                        return json.loads(raw_text)
                    else:
                        print(f"⚠️ [TRY {model_id}] Status: {response.status_code}, Body: {response.text}")
                except Exception as err:
                    print(f"⚠️ [TRY {model_id} FAILED]: {err}")

        return {
            "extracted_data": {},
            "bot_reply": "Здравствуйте! Подскажите, пожалуйста, как я могу к вам обращаться?"
        }