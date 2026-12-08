import os
import logging
import asyncio
import aiohttp
from aiohttp import web
from aiogram import Bot, Dispatcher, types

logging.basicConfig(level=logging.INFO)

# ТВОЙ ТОКЕН ОТ BOTFATHER (в кавычках)
TOKEN = "9237474206:AAH9ky8Ov5J7I-sK0IB-ViJaxA0BhPC5El8"
# ТВОЙ КЛЮЧ HUGGING FACE (в кавычках, начинается на hf_)
HF_KEY = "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"

bot = Bot(token=TOKEN)
dp = Dispatcher(bot)

async def handle(request):
    return web.Response(text="OK")

@dp.message_handler()
async def report_bot(msg: types.Message):
    text = msg.text.strip()
    
    if text.startswith('/report'):
        topic = text.replace('/report', '').strip()
        if not topic:
            await msg.answer("Укажи тему. Пример: /report Влияние гравитации")
            return
            
        await msg.answer(f"Генерирую доклад по теме: {topic}. Подожди (это займет до 30 секунд)...")
        
        headers = {"Authorization": f"Bearer {HF_KEY}"}
        payload = {
            "inputs": f"Напиши строгий академический доклад на тему: {topic}. Обязательно добавь титульный лист, введение, основную часть и заключение.",
            "parameters": {"max_new_tokens": 1500}
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.2",
                    headers=headers,
                    json=payload,
                    timeout=60
                ) as response:
                    if response.status != 200:
                        error_text = await response.text()
                        await msg.answer(f"Ошибка сервера: {error_text[:200]}")
                        return
                    
                    result = await response.json()
                    report_text = result[0]['generated_text'].replace(payload["inputs"], "").strip()
                    await msg.answer(report_text)
        except Exception as e:
            await msg.answer(f"Системная ошибка: {e}")
    else:
        await msg.answer("Я готов делать доклады! Используй команду /report и тему.")

async def main():
    app = web.Application()
    app.router.add_get('/', handle)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()
    
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling()

if __name__ == '__main__':
    asyncio.run(main())
