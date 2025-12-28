import asyncio

from aiogram import Bot, Dispatcher, html
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import Message

from agent.agent import get_agent_answer
from config import settings

TOKEN = settings.BOT_TOKEN

dp = Dispatcher()


@dp.message(CommandStart())
async def command_start_handler(message: Message) -> None:
    await message.answer(html.bold("Ваш запрос?"))


@dp.message()
async def message_handler(message: Message) -> None:
    try:
        result = await get_agent_answer(message.text)
        if "Agent error" in result:
            await message.answer("Agent error, please retry.")
            await message.bot.send_message(chat_id=settings.ADMIN_ID, text=result)
        else:
            await message.answer(result)
    except TypeError:
        await message.answer("Nice try! TypeError")


async def main() -> None:
    bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))

    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())
