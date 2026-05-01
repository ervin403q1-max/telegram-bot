from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

from config import TOKEN, CARD_NUMBER
from plans import plans
import database

from admin_panel import admin_orders, approve_callback, reject_callback, receive_config

database.create_tables()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    database.add_user(user_id)

    keyboard = [
        [InlineKeyboardButton("خرید کانفیگ", callback_data="buy")]
    ]

    await update.message.reply_text(
        "سلام 👋",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    keyboard = []

    for cat in plans:
        for key, p in plans[cat].items():
            keyboard.append([
                InlineKeyboardButton(
                    f"{p['name']} - {p['price']}",
                    callback_data=f"plan_{cat}_{key}"
                )
            ])

    await query.message.reply_text(
        "پلن رو انتخاب کن:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def select_plan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    _, cat, key = query.data.split("_")
    plan = plans[cat][key]

    context.user_data["plan"] = (cat, key, plan)

    await query.message.reply_text(
        f"""پلن انتخاب شد

قیمت: {plan['price']}

واریز کن:
{CARD_NUMBER}

بعد رسید رو بفرست"""
    )

async def handle_receipt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if "plan" not in context.user_data:
        return

    user_id = update.effective_user.id
    cat, key, plan = context.user_data["plan"]

    database.create_order(user_id, plan["name"], key, plan["price"])

    await update.message.reply_text("سفارش ثبت شد ⏳")

def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buy, pattern="buy"))
    app.add_handler(CallbackQueryHandler(select_plan, pattern="plan_"))

    app.add_handler(MessageHandler(filters.PHOTO, handle_receipt))

    app.add_handler(CommandHandler("orders", admin_orders))
    app.add_handler(CallbackQueryHandler(approve_callback, pattern="approve_"))
    app.add_handler(CallbackQueryHandler(reject_callback, pattern="reject_"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, receive_config))

    print("Bot running...")
    app.run_polling()

if __name__ == "__main__":
    main()