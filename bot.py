import os
import logging
import sqlite3
import asyncio
from aiohttp import web
from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor

logging.basicConfig(level=logging.INFO)
TOKEN = os.environ.get("TOKEN")
bot = Bot(token=TOKEN)
dp = Dispatcher(bot)

@dp.message_handler(commands=['cam'])
async def cam(msg: types.Message):
    try:
        city = msg.text.split(maxsplit=1)[1].strip()
    except IndexError:
        await msg.answer("Укажи город: /cam Москва")
        return
    con = sqlite3.connect("cameras.db")
    rows = con.execute("SELECT url FROM cameras WHERE city=? AND status='ok' LIMIT 10", (city,)).fetchall()
    con.close()
    if not rows:
        await msg.answer(f"Нет активных камер: {city}")
        return
    await msg.answer("\n".join(r[0] for r in rows))

async def handle(request):
    return web.Response(text="Bot is running")

async def start_web():
    app = web.Application()
    app.router.add_get('/', handle)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()

async def main():
    # Запускаем веб-сервер в фоне
    asyncio.create_task(start_web())
    # Запускаем бота
    await dp.start_polling()

if __name__ == '__main__':
    asyncio.run(main())
