import os
import requests
from datetime import datetime, timedelta
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes
)

# --- ENV variables ---
BOT_TOKEN = os.getenv("BOT_TOKEN")
MYFXBOOK_EMAIL = os.getenv("MYFXBOOK_EMAIL")
MYFXBOOK_PASSWORD = os.getenv("MYFXBOOK_PASSWORD")
TWELVEDATA_API_KEY = os.getenv("TWELVEDATA_API_KEY")

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN not set!")

# ===============================
#   /SUMMARY COMMAND
# ===============================

async def summary_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.args:
        choice = context.args[0].lower()
        await process_summary(update, context, choice)
    else:
        keyboard = [
            [
                InlineKeyboardButton("📅 Weekly", callback_data="summary_week"),
                InlineKeyboardButton("📆 Monthly", callback_data="summary_month"),
            ],
            [InlineKeyboardButton("📊 All", callback_data="summary_all")]
        ]
        await update.message.reply_text(
            "Select a summary type:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

async def process_summary(update: Update, context: ContextTypes.DEFAULT_TYPE, choice: str):
    # TODO: Replace with real calculations
    if choice == "week" or choice == "weekly":
        text = "📅 Weekly Summary:\nTotal Trades: X\nWins: Y\nLosses: Z"
    elif choice == "month" or choice == "monthly":
        text = "📆 Monthly Summary:\nTotal Trades: X\nWins: Y\nLosses: Z"
    else:
        text = "📊 All-time Summary:\nTotal Trades: X\nWins: Y\nLosses: Z"

    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.edit_message_text(text=text)
    else:
        await update.message.reply_text(text)


# ===============================
#   /DELETE COMMAND
# ===============================

async def delete_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.args:
        choice = context.args[0].lower()
        await process_delete(update, context, choice)
    else:
        keyboard = [
            [
                InlineKeyboardButton("🗂 Pending", callback_data="delete_pending"),
                InlineKeyboardButton("📁 Closed", callback_data="delete_closed"),
            ]
        ]
        await update.message.reply_text(
            "Select delete type:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

async def process_delete(update: Update, context: ContextTypes.DEFAULT_TYPE, choice: str):
    # TODO: Replace with real DB delete logic
    if choice == "pending":
        text = "🗂 Deleted pending trades."
    elif choice == "closed":
        text = "📁 Deleted closed trades."
    else:
        text = "Unknown delete option."

    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.edit_message_text(text=text)
    else:
        await update.message.reply_text(text)


# ===============================
#   /STAT COMMAND
# ===============================

async def stat_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [
            InlineKeyboardButton("📅 Weekly", callback_data="stat_week"),
            InlineKeyboardButton("📆 Monthly", callback_data="stat_month"),
        ]
    ]
    await update.message.reply_text(
        "Select stats type:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def process_stat(update: Update, context: ContextTypes.DEFAULT_TYPE, choice: str):
    # TODO: Replace with real stat calculations
    if choice == "week":
        text = "📊 Weekly Stats:\nTotal Trades: X\nWins: Y\nLosses: Z"
    elif choice == "month":
        text = "📊 Monthly Stats:\nTotal Trades: X\nWins: Y\nLosses: Z"
    else:
        text = "Unknown option."

    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.edit_message_text(text=text)
    else:
        await update.message.reply_text(text)


# ===============================
#   /RISK COMMAND
# ===============================

async def risk_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        # Example: /risk EURUSD 1000 2 50
        pair = context.args[0]
        account_size = float(context.args[1])
        risk_percent = float(context.args[2])
        stop_loss_pips = float(context.args[3])

        url = f"https://api.twelvedata.com/price?symbol={pair}&apikey={TWELVEDATA_API_KEY}"
        response = requests.get(url).json()

        if "price" not in response:
            await update.message.reply_text("❌ Could not fetch price. Check pair or API key.")
            return

        price = float(response["price"])
        risk_amount = account_size * (risk_percent / 100)
        lot_size = risk_amount / (stop_loss_pips * 10)  # simplified calc

        await update.message.reply_text(
            f"💹 Pair: {pair}\n"
            f"Account: {account_size}\n"
            f"Risk: {risk_percent}%\n"
            f"Stop Loss: {stop_loss_pips} pips\n\n"
            f"📊 Lot Size: {lot_size:.2f}"
        )
    except Exception as e:
        await update.message.reply_text("Usage: /risk EURUSD 1000 2 50")


# ===============================
#   /CALENDAR COMMAND
# ===============================

async def calendar_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [
            InlineKeyboardButton("📅 Today", callback_data="cal_today"),
            InlineKeyboardButton("📆 This Week", callback_data="cal_week"),
        ]
    ]
    await update.message.reply_text(
        "Which news do you want to see?",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def process_calendar(update: Update, context: ContextTypes.DEFAULT_TYPE, choice: str):
    if choice == "today":
        start = datetime.utcnow().strftime("%Y-%m-%d")
        end = start
    else:
        start = datetime.utcnow().strftime("%Y-%m-%d")
        end = (datetime.utcnow() + timedelta(days=7)).strftime("%Y-%m-%d")

    url = f"https://www.myfxbook.com/api/get-economic-calendar.json?start={start}&end={end}"
    resp = requests.get(url).json()

    if "calendar" not in resp:
        await update.callback_query.edit_message_text("❌ Could not fetch calendar.")
        return

    red_news = [
        f"📌 {item['title']} - {item['country']} ({item['impact']}) {item['date']}"
        for item in resp["calendar"] if item["impact"] == "High"
    ]

    text = "\n".join(red_news[:10]) if red_news else "✅ No high impact news."
    await update.callback_query.answer()
    await update.callback_query.edit_message_text(text=text)


# ===============================
#   CALLBACK HANDLER
# ===============================

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data

    if data.startswith("summary_"):
        await process_summary(update, context, data.split("_")[1])
    elif data.startswith("delete_"):
        await process_delete(update, context, data.split("_")[1])
    elif data.startswith("stat_"):
        await process_stat(update, context, data.split("_")[1])
    elif data.startswith("cal_"):
        await process_calendar(update, context, data.split("_")[1])


# ===============================
#   MAIN
# ===============================

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("summary", summary_command))
    app.add_handler(CommandHandler("delete", delete_command))
    app.add_handler(CommandHandler("stat", stat_command))
    app.add_handler(CommandHandler("risk", risk_command))
    app.add_handler(CommandHandler("calendar", calendar_command))
    app.add_handler(CallbackQueryHandler(button_handler))

    app.run_polling()


if __name__ == "__main__":
    main()
