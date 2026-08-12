# 1КРЕДИТ — AI Консультант (WhatsApp & Web Bot)

Умный AI-ассистент на базе Google Gemini для автоматического сбора данных у клиентов по услуге автозалога (город, марка и модель авто, год выпуска, сумма и имя клиента).

---

## 🔒 Безопасность и настройки окружения (.env)

Файл `.env` содержит ваши приватные API-ключи и **никогда не должен попадать в Git**.

### Как настроить:

1. Создайте файл `.env` в корне проекта на основе шаблона:
   ```bash
   cp .env.example .env
Откройте созданный файл .env и подставьте свои реальные значения:

Фрагмент кода
# =================================================================
# ПЕРЕМЕННЫЕ ОКРУЖЕНИЯ ДЛЯ 1КРЕДИТ BOT
# =================================================================

# API Ключ Google Gemini
# Получить ключ можно в консоли: [https://aistudio.google.com/](https://aistudio.google.com/)
GEMINI_API_KEY=your_actual_gemini_api_key_here

# Данные подключения Green API для работы с WhatsApp
# Получить в личном кабинете: [https://green-api.com/](https://green-api.com/)
GREEN_API_INSTANCE_ID=7101234567
GREEN_API_TOKEN=1a2b3c4d5e6f7g8h9i0j
Для выгрузки кода в GitHub используется файл шаблона .env.example без реальных ключей:

Фрагмент кода
# =================================================================
# ПЕРЕМЕННЫЕ ОКРУЖЕНИЯ ДЛЯ 1КРЕДИТ BOT (ШАБЛОН)
# Инструкция: Создайте файл .env и скопируйте туда эти строки, 
# подставив свои реальные ключи вместо значений по умолчанию.
# =================================================================

GEMINI_API_KEY=your_gemini_api_key_here
GREEN_API_INSTANCE_ID=your_instance_id
GREEN_API_TOKEN=your_token
🚀 Быстрый старт
1. Клонирование репозитория
Bash
git clone [https://github.com/ваш_логин/1kredit-bot.git](https://github.com/ваш_логин/1kredit-bot.git)
cd 1kredit-bot
2. Настройка .gitignore
Убедитесь, что файл .gitignore содержит следующие строки, чтобы не передавать ключи в репозиторий:

Фрагмент кода
.env
.env.*
*.env
venv/
.venv/
__pycache__/
🐳 Запуск через Docker (Рекомендуемый способ)
Сборка и запуск контейнера:

Bash
docker compose up -d --build
Просмотр логов в реальном времени:

Bash
docker logs kredit1_ai_agent -f
Остановка сервисов:

Bash
docker compose down
💻 Локальный запуск (Без Docker)
Создание и активация виртуального окружения:

Bash
python3 -m venv venv
source venv/bin/activate  # Для macOS/Linux
# или venv\Scripts\activate  # Для Windows
Установка зависимостей:

Bash
pip install -r requirements.txt
Запуск веб-сервера:

Bash
uvicorn app.main:app --reload --port 8000
Приложение будет доступно по адресу: http://localhost:8000

🛠 Технологический стек
Python 3.12+

FastAPI / Uvicorn — веб-фреймворк и обработка вебхуков

Google Gemini REST API (gemini-flash-latest) — извлечение параметров и ведение диалога

Green API — интеграция с WhatsApp

HTTPX — асинхронные HTTP-запросы к API

Docker & Docker Compose — контейнеризация