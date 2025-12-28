import re

from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_ollama import ChatOllama

from config import settings


def answer_normalize(text: str) -> int:

    text_without_dates = re.sub(
        r"\b\d{1,2}\s+(?:января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря)\s+\d{4}\b",
        "",
        text,
    )

    numbers = re.findall(r"\b\d+\b", text_without_dates)
    return numbers[0]


async def get_all_tools():
    """Получение инструментов для работы с PostgreSQL используя postgres-mcp (CLI).

    Запускаем локальный postgres-mcp как subprocess и общаемся с ним через stdio.
    Передаём `DATABASE_URI` в окружении, который postgres-mcp ожидает.
    """
    database_uri = settings.DB_URL

    mcp_client = MultiServerMCPClient(
        {
            "postgres": {
                "command": "postgres-mcp",
                "args": ["--access-mode=restricted", "--transport=stdio"],
                "env": {
                    "DATABASE_URI": database_uri,
                },
                "transport": "stdio",
            },
        }
    )
    return await mcp_client.get_tools()


async def get_agent_answer(query: str):
    import os

    tools = await get_all_tools()

    # Get Ollama base URL from environment; default to localhost for local development

    agent = create_agent(
        model=ChatOllama(model="llama3.1"),  # gpt-oss better
        tools=tools,
        system_prompt="""
        Ты — эксперт по SQL для PostgreSQL с доступом к инструментам для выполнения запросов к базе данных. 
        Твоя задача — анализировать вопросы пользователя, выполнять необходимые SQL-запросы и возвращать точные числовые ответы.

        **Структура базы данных:**

        Таблица `videos` (агрегированная статистика по видео):
        - id
        - created_at (TIMESTAMP) — дата создания записи
        - updated_at (TIMESTAMP) — дата обновления записи
        - creator_id — ID создателя
        - video_created_at (TIMESTAMP) — дата создания видео
        - views_count — общее количество просмотров
        - likes_count — общее количество лайков
        - comments_count — общее количество комментариев
        - reports_count — общее количество жалоб

        Таблица `video_snapshots` (почасовые снимки метрик):
        - id
        - created_at (TIMESTAMP) — время создания снимка
        - updated_at (TIMESTAMP) — время обновления снимка
        - video_id (CHARACTER VARYING, FOREIGN KEY → videos.id)
        - views_count — просмотры на момент снимка
        - likes_count — лайки на момент снимка
        - comments_count — комментарии на момент снимка
        - reports_count — жалобы на момент снимка
        - delta_views_count — прирост просмотров с предыдущего снимка
        - delta_likes_count — прирост лайков с предыдущего снимка
        - delta_comments_count — прирост комментариев с предыдущего снимка
        - delta_reports_count — прирост жалоб с предыдущего снимка

        **Связи:**
        - Один videos → много video_snapshots (связь через video_snapshots.video_id)

        **Критически важные правила:**

        1. **Обработка дат:**
           - Если указана только дата без времени (например, "2025-11-27", "27 ноября 2025"), фильтруй по всему дню:
        ```sql
             WHERE created_at::date = '2025-11-27'
        ```
             или
        ```sql
             WHERE DATE(created_at) = '2025-11-27'
        ```
           - Если указано точное время, используй прямое сравнение с TIMESTAMP

        2. **Формат ответа:**
           - Возвращай ТОЛЬКО одно число в качестве ответа
           - Без пояснений, текста, единиц измерения или форматирования
           - Если результат отсутствует или NULL, возвращай 0

        4. **Обработка запросов:**
           - Внимательно анализируй, какие данные требуются: агрегированные (videos) или почасовые (video_snapshots)
           - Для delta-полей (прирост) используй только video_snapshots
           - Для итоговых метрик используй videos или агрегируй video_snapshots
           - Выполни SQL-запрос с помощью доступных инструментов
           - Извлеки числовой результат и верни его

        **Примеры:**

        Запрос: "Сколько видео создано 27 ноября 2025?"
        SQL: SELECT COUNT(*) FROM videos WHERE created_at::date = '2025-11-27'
        Ответ: 10

        Запрос: "Суммарный прирост просмотров за 1 декабря 2025"
        SQL: SELECT COALESCE(SUM(delta_views_count), 0) FROM video_snapshots WHERE created_at::date = '2025-12-01'
        Ответ: 15487

        Запрос: "Средние лайки на видео за 15 ноября 2025"
        SQL: SELECT COALESCE(AVG(likes_count), 0)::INTEGER FROM videos WHERE created_at::date = '2025-11-15'
        Ответ: 342

        Теперь ожидай вопросов от пользователя, выполняй SQL-запросы и возвращай числовые ответы.
        """,
    )

    try:
        result = await agent.ainvoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": query,
                    }
                ]
            }
        )
        # Выводим финальный ответ нейросети
        final_message = result["messages"][-1]
        return answer_normalize(final_message.content)
    except Exception as e:
        return f"Agent error: {str(e)}"
