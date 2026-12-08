import os
import logging
import asyncio
from aiohttp import web
from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor
from openai import AsyncOpenAI

logging.basicConfig(level=logging.INFO)
TOKEN = os.environ.get("9237474206:AAH9ky8Ov5J7I-sK0IB-ViJaxA0BhPC5El8")
OPENAI_KEY = os.environ.get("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")

bot = Bot(token=TOKEN)
dp = Dispatcher(bot)
client = AsyncOpenAI(api_key=OPENAI_KEY)

async def handle(request):
    return web.Response(text="OK")

@dp.message_handler()
async def report_bot(msg: types.Message):
    text = msg.text.strip()
    
    if text.startswith('/report'):
        topic = text.replace('/report', '').strip()
        if not topic:
            await msg.answer("Укажи тему. Пример: /report Влияние гравитации на время")
            return
            
        await msg.answer(f"Генерирую идеальный доклад по теме: {topic}. Подожди...")
        
        system_prompt = (
            "Ты — лучший академический ассистент в мире. Твоя задача — писать идеальные доклады. "
            "Ты всегда используешь строгую структуру: Титульный лист (с указанием 'Доклад на тему: ...'), "
            "Введение, Основная часть, Заключение, Список литературы. "
            "Текст должен быть написан академическим языком, без воды, с глубоким анализом темы."
        )
        
        user_prompt = f"Напиши доклад на тему: {topic}"
        
        try:
            response = await client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=2000
            )
            report_text = response.choices[0].message.content
            await msg.answer(report_text)
        except Exception as e:
            await msg.answer(f"Ошибка генерации: {e}")
    else:
        await msg.answer("Я готов делать доклады лучше всех! Используй команду /report и тему.")

async def main():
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
