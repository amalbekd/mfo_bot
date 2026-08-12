import os
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, Request, BackgroundTasks
from fastapi.responses import HTMLResponse

load_dotenv()

from app.services.llm_service import LLMService
from app.services.pledge_policy import PledgePolicyService

app = FastAPI(title="1KREDIT AI Agent API")

llm_service = LLMService()
policy_service = PledgePolicyService()

# Глобальное хранилище контекста сессий
sessions = {}

GREEN_INSTANCE = os.getenv("GREEN_API_INSTANCE_ID")
GREEN_TOKEN = os.getenv("GREEN_API_TOKEN")
MANAGER_PHONE = os.getenv("MANAGER_PHONE")


async def send_whatsapp_message(chat_id: str, text: str):
    # Отправляем в WhatsApp только если заданы валидные учетные данные GREEN-API
    if not GREEN_INSTANCE or not GREEN_TOKEN or "your_" in GREEN_INSTANCE:
        return
        
    url = f"https://api.green-api.com/waInstance{GREEN_INSTANCE}/sendMessage/{GREEN_TOKEN}"
    payload = {"chatId": chat_id, "message": text}
    try:
        async with httpx.AsyncClient() as client:
            await client.post(url, json=payload)
    except Exception as e:
        print(f"Ошибка отправки в GREEN-API: {e}")


@app.post("/webhook/green-api")
async def receive_webhook(request: Request, background_tasks: BackgroundTasks):
    data = await request.json()
    
    if data.get("typeWebhook") != "incomingMessageReceived":
        return {"status": "ignored", "reply": "Событие проигнорировано (не входящее сообщение)"}

    message_data = data.get("messageData", {})
    if message_data.get("typeMessage") != "textMessage":
        return {"status": "non_text_message", "reply": "Принимаются только текстовые сообщения"}

    sender_id = data.get("senderData", {}).get("chatId", "test_user@c.us")
    sender_phone = data.get("senderData", {}).get("sender", "").replace("@c.us", "")
    user_text = message_data.get("textMessageData", {}).get("textMessage", "")

    # 1. Инициализация сессии
    if sender_id not in sessions:
        sessions[sender_id] = {
            "client_name": None, "city": None, "car_mark": None, 
            "car_model": None, "car_year": None, "steering_wheel": None, 
            "desired_amount": None
        }

    print(f"\n================ [NEW MESSAGE] ================")
    print(f"User Text: '{user_text}'")
    print(f"BEFORE Context: {sessions[sender_id]}")

    # 2. Передача текущего контекста в LLM
    llm_result = await llm_service.process_message(user_text, sessions[sender_id])
    
    # 3. Обновление контекста полученными от ИИ данными
    extracted = llm_result.get("extracted_data", {})
    if isinstance(extracted, dict):
        for k, v in extracted.items():
            if v and str(v).lower() not in ["none", "null", ""]:
                sessions[sender_id][k] = v

    print(f"AFTER Context:  {sessions[sender_id]}")
    print(f"LLM Bot Reply: {llm_result.get('bot_reply')}")
    print(f"===============================================\n")

    ctx = sessions[sender_id]
    required_fields = ["city", "car_mark", "car_model", "car_year", "steering_wheel"]
    all_collected = all(ctx[field] is not None for field in required_fields)

    # 4. Проверка условий политики залога при полном сборе данных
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
            if MANAGER_PHONE:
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
            bot_reply = f"К сожалению, по указанным параметрам оформление микрокредита невозможно. Причина: {reason}"
            
        # Сброс контекста после завершения проверки
        sessions[sender_id] = {k: None for k in sessions[sender_id]}
    else:
        bot_reply = llm_result.get("bot_reply")

    # Фоновая отправка в WhatsApp
    background_tasks.add_task(send_whatsapp_message, sender_id, bot_reply)

    return {"status": "ok", "reply": bot_reply}


@app.get("/chat", response_class=HTMLResponse)
async def get_chat_page():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Чат с 1КРЕДИТ AI Agent</title>
        <meta charset="utf-8">
        <style>
            body { font-family: Arial, sans-serif; max-width: 600px; margin: 30px auto; background: #f0f2f5; }
            #chatbox { background: white; height: 420px; border-radius: 8px; padding: 15px; overflow-y: scroll; border: 1px solid #ccc; display: flex; flex-direction: column; gap: 10px; }
            .msg { max-width: 80%; padding: 10px 14px; border-radius: 8px; font-size: 14px; line-height: 1.4; white-space: pre-wrap; }
            .user { background: #dcf8c6; align-self: flex-end; }
            .bot { background: #e9e9eb; align-self: flex-start; }
            .input-area { display: flex; margin-top: 10px; gap: 10px; }
            input { flex: 1; padding: 12px; border-radius: 6px; border: 1px solid #ccc; outline: none; font-size: 14px; }
            button { padding: 12px 24px; background: #075e54; color: white; border: none; border-radius: 6px; cursor: pointer; font-weight: bold; }
            button:hover { background: #054c44; }
        </style>
    </head>
    <body>
        <h2>1КРЕДИТ — AI Консультант</h2>
        <div id="chatbox"></div>
        <div class="input-area">
            <input type="text" id="userInput" placeholder="Напишите сообщение..." onkeydown="if(event.key==='Enter') sendMessage()">
            <button onclick="sendMessage()">Отправить</button>
        </div>

        <script>
            async function sendMessage() {
                const input = document.getElementById('userInput');
                const text = input.value.trim();
                if (!text) return;

                const chatbox = document.getElementById('chatbox');
                chatbox.innerHTML += `<div class="msg user">${text}</div>`;
                input.value = '';
                chatbox.scrollTop = chatbox.scrollHeight;

                const payload = {
                    typeWebhook: "incomingMessageReceived",
                    senderData: { chatId: "77070000000@c.us", sender: "77070000000@c.us", senderName: "Клиент" },
                    messageData: { typeMessage: "textMessage", textMessageData: { textMessage: text } }
                };

                try {
                    const res = await fetch('/webhook/green-api', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(payload)
                    });
                    const data = await res.json();
                    const reply = data.reply || "Ответ от бота не получен";
                    chatbox.innerHTML += `<div class="msg bot">${reply}</div>`;
                    chatbox.scrollTop = chatbox.scrollHeight;
                } catch (e) {
                    chatbox.innerHTML += `<div class="msg bot" style="color:red">Ошибка подключения к серверу</div>`;
                }
            }
        </script>
    </body>
    </html>
    """