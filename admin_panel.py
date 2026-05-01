from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

import database
from config import ADMIN_IDS

waiting_for_config = {}

async def admin_orders(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return

    orders = database.get_waiting_orders()

    if not orders:
        await update.message.reply_text("❌ سفارشی نیست")
        return

    for o in orders:
        order_id = o[0]
        user_id = o[1]
        plan = o[2]
        price = o[4]

        keyboard = [
            [
                InlineKeyboardButton("✅ تایید", callback_data=f"approve_{order_id}"),
                InlineKeyboardButton("❌ رد", callback_data=f"reject_{order_id}")
            ]
        ]

        await update.message.reply_text(
            f"""📦 سفارش

🆔 {order_id}
👤 {user_id}
📌 {plan}
💰 {price}
""",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

async def approve_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.from_user.id not in ADMIN_IDS:
        return

    order_id = int(query.data.split("_")[1])
    waiting_for_config[query.from_user.id] = order_id

    await query.message.reply_text("کانفیگ رو بفرست:")

async def reject_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.from_user.id not in ADMIN_IDS:
        return

    order_id = int(query.data.split("_")[1])

    cursor = database.cursor
    cursor.execute("SELECT user_id FROM orders WHERE id=?", (order_id,))
    result = cursor.fetchone()

    if result:
        await context.bot.send_message(
            chat_id=result[0],
            text="❌ سفارش شما رد شد"
        )

    await query.message.reply_text("رد شد")

async def receive_config(update: Update, context: ContextTypes.DEFAULT_TYPE):
    admin_id = update.effective_user.id

    if admin_id not in ADMIN_IDS:
        return

    if admin_id not in waiting_for_config:
        return

    order_id = waiting_for_config[admin_id]
    config = update.message.text

    database.approve_order(order_id, config)

    cursor = database.cursor
    cursor.execute("SELECT user_id FROM orders WHERE id=?", (order_id,))
    user_id = cursor.fetchone()[0]

    await context.bot.send_message(
        chat_id=user_id,
        text=f"✅ کانفیگ شما:\n\n{config}"
    )

    await update.message.reply_text("ارسال شد ✅")

    del waiting_for_config[admin_id]