import os
import logging
import sqlite3
from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor

logging.basicConfig(level=logging.INFO)
TOKEN = os.environ.get("TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher(bot)

@dp.message_handler()
async def cam(msg: types.Message):
    text = msg.text.strip()
    if text.startswith('/cam'):
        try:
            city = text.split(maxsplit=1)[1]
        except IndexError:
            city = "Москва" # По умолчанию, если город не указан
            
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
    executor.start_polling(dp, skip_updates=True)
