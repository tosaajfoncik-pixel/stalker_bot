import os
import logging
import sqlite3
import asyncio
from aiohttp import web
from aiogram import Bot, Dispatcher, types

logging.basicConfig(level=logging.INFO)
TOKEN = os.environ.get("TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher(bot)

# Веб-сервер, который нужен Render для проверки
async def handle(request):
    return web.Response(text="OK")

# Запуск бота внутри веб-сервера
async def main():
    app = web.Application()
    app.router.add_get('/', handle)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()
    logging.info(f"Web server started on port {port}")
    
    # Запускаем Telegram-бота
    await dp.start_polling()

@dp.message_handler()
async def cam(msg: types.Message):
    text = msg.text.strip()
    if text.startswith('/cam'):
        try:
            city = text.split(maxsplit=1)[1]
        except IndexError:
            city = "Москва"
            
        con = sqlite3.connect("cameras.db")
        rows = con.execute("SELECT url FROM cameras WHERE city=? AND status='ok' LIMIT 10", (city,)).fetchall()
        con.close()
        
        if not rows:
            await msg.answer(f"Нет активных камер: {city}")
        else:
            await msg.answer("\n".join(r[0] for r in rows))
    else:
        await msg.answer(f"Я жив! Ты написал: {text}")

if __name__ == '__main__':
    asyncio.run(main())
