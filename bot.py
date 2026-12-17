
import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters
)

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("TELEGRAM_TOKEN")
OWNER_ID = int(os.getenv("OWNER_CHAT_ID", "0"))

PAYMENTS = (
    "💳 **የክፍያ መረጃ**\n\n"
    "Telebirr: 0912202337\n"
    "CBE: 1000025033713\n"
    "Awash Bank: 01320700443800\n\n"
    "Account Name: Dawit Wendwsen\n\n"
    "ከከፈሉ በኋላ ደረሰኙን በፎቶ ይላኩ።"
)

def menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📚 Exit Exam", callback_data="exit")],
        [InlineKeyboardButton("📝 COC Exams", callback_data="coc")],
        [InlineKeyboardButton("📖 Books & Materials", callback_data="books")],
        [InlineKeyboardButton("🎓 Other Education Levels", callback_data="levels")],
        [InlineKeyboardButton("💳 Payment Information", callback_data="payment")],
        [InlineKeyboardButton("☎️ Contact Admin", callback_data="contact")]
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎓 Welcome to Educational Materials Bot!\n\n"
        "የትምህርት ግብዓቶችን ለማግኘት ከታች ይምረጡ።",
        reply_markup=menu()
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "/start - Main Menu\n"
        "/help - Help\n"
        "/myid - Your Telegram ID"
    )

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Your Telegram ID: {update.effective_user.id}"
    )

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    sections = {
        "exit": "📚 University Exit Exam\n\n"
                "የሚፈልጉትን የፈተና ማቴሪያል ለማግኘት Admin ያነጋግሩ።",
        "coc": "📝 COC Model Exams\n\n"
               "የCOC ሞዴል ፈተናዎችን ለማግኘት Admin ያነጋግሩ።",
        "books": "📖 Books & Materials\n\n"
                 "መጽሐፍትና PDF ማቴሪያሎችን ለማግኘት Admin ያነጋግሩ።",
        "levels": "🎓 Education Levels\n\n"
                  "የተለያዩ የትምህርት ደረጃ ማቴሪያሎች ይገኛሉ።",
        "payment": PAYMENTS,
        "contact": "☎️ Admin: @DawitWendwsen"
    }

    await query.edit_message_text(
        sections.get(query.data, "Please choose from the menu."),
        reply_markup=menu()
    )

async def receipt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.photo:
        if OWNER_ID:
            await context.bot.send_message(
                OWNER_ID,
                f"💳 New payment receipt\n"
                f"User: {update.effective_user.full_name}\n"
                f"User ID: {update.effective_user.id}"
            )
            await context.bot.forward_message(
                OWNER_ID,
                update.effective_chat.id,
                update.message.message_id
            )
        await update.message.reply_text(
            "ደረሰኝዎ ተቀብለናል። ከAdmin ማረጋገጫ በኋላ እናሳውቅዎታለን።"
        )

async def admin_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        return
    await update.message.reply_text("Admin command received.")

def main():
    if not TOKEN:
        raise RuntimeError("TELEGRAM_TOKEN is missing")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(MessageHandler(filters.PHOTO, receipt))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, admin_reply))
    app.run_polling()

if __name__ == "__main__":
    main()
