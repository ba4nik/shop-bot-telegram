from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
import asyncio
import nest_asyncio

# 🔐 Твой токен
TOKEN = "

# 🛒 Пример 6 товаров
PRODUCTS = {
    "товар": "Цена: здесь число\количество",

    
}

# 📜 Политика соглашения
TERMS_TEXT = (
    "📄 *Политика Соглашения о покупке товара*\n"
    "_Дата вступления в силу: с момента прочтения_\n\n"
    "1️⃣ *Преамбула: Концептуальное Предложение*\n\n"
    "Добро пожаловать! Это предложение товара.\n\n"
    "2️⃣ *Ваше Принятие*\n"
    "Нажимая кнопку «✅ Я согласен», вы подтверждаете, что прочли условия.\n\n"
    "💬 Спасибо! Нажмите *«✅ Я согласен»*, чтобы продолжить."
)

accepted_users = set()


# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in accepted_users:
        keyboard = [[InlineKeyboardButton("✅ Я согласен", callback_data="accept_terms")]]
        await update.message.reply_text(
            TERMS_TEXT, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard)
        )
    else:
        await show_products(update, context)


# Подтверждение условий
async def accept_terms(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    accepted_users.add(user_id)

    await query.edit_message_text("✅ Вы приняли условия соглашения. Добро пожаловать!")
    await show_products(update, context, query.message.chat_id)


# Список товаров
async def show_products(update: Update, context: ContextTypes.DEFAULT_TYPE, chat_id=None):
    chat_id = chat_id or update.effective_chat.id
    keyboard = [[InlineKeyboardButton(name, callback_data=f"prod:{name}")] for name in PRODUCTS.keys()]
    await context.bot.send_message(chat_id, "🛍️ Выберите товар:", reply_markup=InlineKeyboardMarkup(keyboard))


# Детали товара
async def product_detail(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    product_name = query.data.split("prod:")[1]
    description = PRODUCTS.get(product_name, "Описание недоступно")

    text = f"*{product_name}*\n{description}\n\nВыберите действие:"
    keyboard = [
        [InlineKeyboardButton("💳 Купить", callback_data=f"buy:{product_name}")],
        [InlineKeyboardButton("⬅️ Назад", callback_data="back_to_products")]
    ]
    await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))


# Покупка
async def buy_product(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    product_name = query.data.split("buy:")[1]

    text = (
        f"🛒 *{product_name}*\n\n"
        "Для оформления покупки свяжитесь с менеджером:\n"
        "👉 [@юз](ссылка на ваш тг акк)"
    )
    keyboard = [[InlineKeyboardButton("⬅️ Назад к товарам", callback_data="back_to_products")]]
    await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))


# Возврат к списку товаров
async def back_to_products(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("🛍️ Выберите товар:")
    await show_products(update, context, query.message.chat_id)


# Если пишет что-то до принятия
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in accepted_users:
        keyboard = [[InlineKeyboardButton("✅ Я согласен", callback_data="accept_terms")]]
        await update.message.reply_text(
            "⚠️ Прежде чем использовать бота, примите условия соглашения.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    else:
        await show_products(update, context)


# Главная функция
async def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(accept_terms, pattern="^accept_terms$"))
    app.add_handler(CallbackQueryHandler(product_detail, pattern="^prod:"))
    app.add_handler(CallbackQueryHandler(buy_product, pattern="^buy:"))
    app.add_handler(CallbackQueryHandler(back_to_products, pattern="^back_to_products$"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    print("🤖 Бот запущен. Нажми Ctrl+C для остановки.")
    await app.run_polling()



if __name__ == "__main__":
    nest_asyncio.apply()
    asyncio.run(main())
