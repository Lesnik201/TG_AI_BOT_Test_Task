# Telegram AI Bot with PostgreSQL & MCP

Бот для Telegram, использующий LLM (через Ollama) для анализа данных видео из PostgreSQL через протокол MCP.

## Требования

- Docker & Docker Compose
- Ollama (работающий локально на `:11434`)
- Python 3.12+ (для локальной разработки)

## Установка

### 1. Клонируйте репозиторий

```bash
git clone https://github.com/Lesnik201/TG_AI_BOT_Test_Task.git
cd TestTask_Tg_AI_Bot
```

### 2. Создайте файл `.env` на основе `.env.example`

```bash
cp .env.example .env
```

### 3. Заполните переменные окружения в `.env`

```
BOT_TOKEN=your_telegram_bot_token_here
ADMIN_ID=your_admin_user_id_here
DB_HOST=localhost          # для Docker Compose
DB_PORT=5432
DB_NAME=postgres
DB_USER=postgres
DB_PASSWORD=your_secure_password_here
```

### 4. Запустите контейнеры

```bash
docker compose up --build
```

## Разработка

### Локально (без Docker)

```bash
# Создайте виртуальное окружение
python -m venv venv
source venv/bin/activate  # или venv\Scripts\activate на Windows

# Установите зависимости
pip install -r requirements.txt

# Убедитесь, что Ollama запущена локально (localhost:11434)
ollama run llama3.1

# Запустите бота (в другом терминале)
python -m app.main
```

## Лицензия

MIT
