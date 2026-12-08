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

# Создаем базу при старте
def init_db():
    con = sqlite3.connect("cameras.db")
    con.execute("CREATE TABLE IF NOT EXISTS cameras (id INTEGER PRIMARY KEY, city TEXT, url TEXT, status TEXT)")
    con.commit()
    con.close()

# Веб-сервер
async def handle(request):
    return web.Response(text="OK")

@dp.message_handler()
async def cam(msg: types.Message):
    text = msg.text.strip()
    if text.startswith('/cam'):
        try:
            city = text.split(maxsplit=1)[1]
        except IndexError:
            city = "Москва"
            
        try:
            con = sqlite3.connect("cameras.db")
            rows = con.execute("SELECT url FROM cameras WHERE city=? AND status='ok' LIMIT 10", (city,)).fetchall()
            con.close()
            
            if not rows:
                await msg.answer(f"Нет активных камер: {city}")
            else:
                await msg.answer("\n".join(r[0] for r in rows))
        except Exception as e:
            await msg.answer(f"Ошибка базы: {e}")
    else:
        await msg.answer(f"Я жив! Ты написал: {text}")

async def main():
    init_db() # Создаем базу
    app = web.Application()
    app.router.add_get('/', handle)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()
    
    await dp.start_polling()

if __name__ == '__main__':
    asyncio.run(main())
