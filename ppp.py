import os
from fastapi import FastAPI, Request, HTTPException
from telegram import Update, Bot
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters, CommandHandler

TOKEN = os.getenv("API_TOKEN")
if not TOKEN:
    raise ValueError("API_TOKEN не установлен")

WEBHOOK_PATH = f"/webhook/{TOKEN}"
WEBHOOK_URL = os.getenv("WEBHOOK_URL")  # https://yourapp.onrender.com/webhook/{TOKEN}

app = FastAPI()
bot = Bot(token=TOKEN)

application = ApplicationBuilder().token(TOKEN).build()

# Обработчик команды /start
async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [["🚀 Хочу попробовать"]]
    reply_markup = {
        "keyboard": keyboard,
        "resize_keyboard": True,
        "one_time_keyboard": True
    }
    await update.message.reply_text(
        "Привет! Если вы ищете работу без вложений — нажмите кнопку ниже.",
        reply_markup=reply_markup,
    )

# Обработчик кнопки "🚀 Хочу попробовать"
async def description_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [["✅ Согласен", "❌ Нет"]]
    reply_markup = {
        "keyboard": keyboard,
        "resize_keyboard": True,
        "one_time_keyboard": True
    }
    await update.message.reply_text(
        "💼 Описание работы:\n\n"
        "1️⃣ Вы находите заказчика, который нуждается в отзывах.\n"
        "2️⃣ Вы публикуете заказы в нашем канале, который мы вам предоставляем.\n"
        "3️⃣ Клиенты пишут вам, и вы объясняете им, как правильно написать отзыв.\n"
        "4️⃣ Вы самостоятельно назначаете цену за отзыв.\n\n"
        "💰 Например:\n"
        "• Заказчик платит 100 ₽ за отзыв.\n"
        "• Вы платите исполнителю 50 ₽.\n"
        "• Остальное — ваша прибыль.\n"
        "• При этом 15% с каждого выполненного отзыва вы отдаёте нам как комиссию.\n\n"
        "🔔 Комиссия начисляется только с реально выполненных и подтверждённых отзывов.\n\n"
        "📌 Если вы не можете найти заказчиков, мы пришлём бесплатный пример, где можно брать отзывы бесплатно.",
        reply_markup=reply_markup,
    )

# Обработчик кнопки "✅ Согласен"
async def agree_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📌 Все ссылки:\n\n"
        "👥 Чат работников: https://t.me/+Z3K-xYr6Cxo4YjJi\n"
        "📢 Канал заказов: Stellary2\n"
        "📲 Связь с менеджером: @mashi_kss"
    )

# Обработчик кнопки "❌ Нет"
async def decline_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Хорошо, если передумаете — нажмите /start 😉")

# Хэндлер для текста с фильтрацией по конкретным кнопкам
async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if text == "🚀 Хочу попробовать":
        await description_handler(update, context)
    elif text == "✅ Согласен":
        await agree_handler(update, context)
    elif text == "❌ Нет":
        await decline_handler(update, context)
    else:
        await update.message.reply_text("Пожалуйста, используйте кнопки.")

application.add_handler(CommandHandler("start", start_handler))
application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), text_handler))

@app.post(WEBHOOK_PATH)
async def telegram_webhook(request: Request):
    if request.headers.get("content-type") != "application/json":
        raise HTTPException(status_code=403, detail="Forbidden")
    data = await request.json()
    update = Update.de_json(data, bot)
    await application.update_queue.put(update)
    return {"ok": True}

if __name__ == "__main__":
    import asyncio
    import uvicorn

    async def set_webhook():
        await bot.set_webhook(WEBHOOK_URL)
        print(f"Webhook установлен: {WEBHOOK_URL}")

    asyncio.run(set_webhook())

    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
