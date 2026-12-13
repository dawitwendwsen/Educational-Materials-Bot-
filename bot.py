
import os
import logging

from google import genai
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.constants import ChatAction
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

# ============== CONFIGURATION ==============

TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OWNER_CHAT_ID = os.getenv("OWNER_CHAT_ID")

OWNER_CHAT_ID = int(OWNER_CHAT_ID) if OWNER_CHAT_ID else None

MODEL = "gemini-3.8-flash"

if not TOKEN:
    raise RuntimeError("TELEGRAM_TOKEN is missing")

client = (
    genai.Client(api_key=GEMINI_API_KEY)
    if GEMINI_API_KEY else None
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

logger = logging.getLogger(__name__)


# ============== PAYMENT INFORMATION ==============

PAYMENT_INFO = """
💳 የክፍያ መረጃ

🏦 1. Commercial Bank of Ethiopia (CBE)
Account: 1000025033713

🏦 2. Awash Bank
Account: 01320700443800

📱 3. Telebirr
Phone: 0912202337

📸 ክፍያ ከፈጸሙ በኋላ
የክፍያ ማረጋገጫ Screenshot
ወደዚህ Bot ይላኩ።

አስተዳዳሪው ካረጋገጠ በኋላ
የማረጋገጫ መልዕክት ይደርስዎታል።

🙏 እናመሰግናለን!
Dawit Wendwsen
"""


# ============== MAIN MENU ==============

def main_menu():

    keyboard = [
        [
            InlineKeyboardButton(
                "🤖 AI Chat",
                callback_data="ai"
            )
        ],
        [
            InlineKeyboardButton(
                "💳 የክፍያ መረጃ",
                callback_data="payment"
            )
        ],
        [
            InlineKeyboardButton(
                "📸 ደረሰኝ ላክ",
                callback_data="receipt"
            )
        ],
        [
            InlineKeyboardButton(
                "ℹ️ Help",
                callback_data="help"
            )
        ],
    ]

    return InlineKeyboardMarkup(keyboard)


# ============== START COMMAND ==============

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.effective_user

    message = (
        f"👋 ሰላም {user.first_name}!\n\n"
        "እንኳን ወደ Dawit Wendwsenbot "
        "በደህና መጡ!\n\n"
        "🤖 Gemini AI Assistant\n"
        "🇪🇹 Amharic Support\n"
        "🌍 Afaan Oromo Support\n"
        "🇬🇧 English Support\n\n"
        "ከታች ያለውን ይምረጡ።"
    )

    await update.message.reply_text(
        message,
        reply_markup=main_menu()
    )


# ============== PAYMENT COMMAND ==============

async def payment(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(PAYMENT_INFO)


# ============== USER ID ==============

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        f"Your Telegram ID: {update.effective_user.id}"
    )


# ============== HELP ==============

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    message = (
        "📚 Dawit Wendwsenbot Help\n\n"
        "/start - Start Bot\n"
        "/payment - Payment Information\n"
        "/myid - Your Telegram ID\n"
        "/help - Help\n\n"
        "🤖 AI ለመጠቀም ጥያቄዎን በቀጥታ ይላኩ።"
    )

    await update.message.reply_text(message)


# ============== BUTTON HANDLER ==============

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    if query.data == "payment":

        await query.message.reply_text(PAYMENT_INFO)

    elif query.data == "receipt":

        await query.message.reply_text(
            "📸 እባክዎ የክፍያ ደረሰኝ Screenshot ይላኩ።"
        )

    elif query.data == "ai":

        await query.message.reply_text(
            "🤖 ጥያቄዎን በአማርኛ፣ Afaan Oromo "
            "ወይም English ይጻፉ።"
        )

    elif query.data == "help":

        await query.message.reply_text(
            "ለAI እርዳታ ጥያቄዎን በቀጥታ ይላኩ።"
        )


# ============== RECEIVE PAYMENT RECEIPT ==============

async def receive_receipt(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user = update.effective_user
    photo = update.message.photo[-1]

    if not OWNER_CHAT_ID:

        await update.message.reply_text(
            "ይቅርታ። Admin ID ገና አልተዋቀረም።"
        )
        return

    username = (
        f"@{user.username}"
        if user.username else "No username"
    )

    caption = update.message.caption or "No caption"

    admin_message = (
        "📥 NEW PAYMENT RECEIPT\n\n"
        f"👤 Name: {user.full_name}\n"
        f"🆔 User ID: {user.id}\n"
        f"📱 Username: {username}\n\n"
        f"📝 Note: {caption}\n\n"
        "ክፍያውን በባንክ ያረጋግጡ።"
    )

    try:

        await context.bot.send_photo(
            chat_id=OWNER_CHAT_ID,
            photo=photo.file_id,
            caption=admin_message
        )

        await update.message.reply_text(
            "✅ ደረሰኝዎ ተቀብሏል።\n"
            "አስተዳዳሪው ከገመገመ በኋላ ምላሽ ይደርስዎታል።"
        )

    except Exception:

        logger.exception("Receipt forwarding failed")

        await update.message.reply_text(
            "ደረሰኙን መላክ አልተቻለም።"
        )


# ============== ADMIN SECURITY ==============

def is_admin(update: Update):

    return (
        OWNER_CHAT_ID is not None
        and update.effective_user is not None
        and update.effective_user.id == OWNER_CHAT_ID
    )


# ============== CONFIRM PAYMENT ==============

async def confirm_payment(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_admin(update):

        await update.message.reply_text("⛔ Access denied.")
        return

    if not context.args:

        await update.message.reply_text(
            "Usage: /confirm USER_ID [TICKET]"
        )
        return

    try:

        user_id = int(context.args[0])
        ticket = " ".join(context.args[1:]) or "N/A"

        await context.bot.send_message(
            chat_id=user_id,
            text=(
                "✅ ክፍያዎ ተረጋግጧል።\n"
                f"Reference: {ticket}\n"
                "እናመሰግናለን!"
            )
        )

        await update.message.reply_text(
            "✅ Payment confirmation sent."
        )

    except ValueError:

        await update.message.reply_text("Invalid USER_ID.")

    except Exception:

        logger.exception("Payment confirmation failed")

        await update.message.reply_text(
            "Could not send confirmation."
        )


# ============== REJECT PAYMENT ==============

async def reject_payment(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_admin(update):

        await update.message.reply_text("⛔ Access denied.")
        return

    if len(context.args) < 2:

        await update.message.reply_text(
            "Usage: /reject USER_ID REASON"
        )
        return

    try:

        user_id = int(context.args[0])
        reason = " ".join(context.args[1:])

        await context.bot.send_message(
            chat_id=user_id,
            text=(
                "❌ ክፍያዎ አልተረጋገጠም።\n"
                f"ምክንያት: {reason}"
            )
        )

        await update.message.reply_text(
            "Rejection message sent."
        )

    except ValueError:

        await update.message.reply_text("Invalid USER_ID.")

    except Exception:

        logger.exception("Payment rejection failed")

        await update.message.reply_text(
            "Could not send rejection."
        )


# ============== ADMIN REPLY ==============

async def admin_reply(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_admin(update):

        await update.message.reply_text("⛔ Access denied.")
        return

    parts = update.message.text.split(maxsplit=2)

    if len(parts) < 3:

        await update.message.reply_text(
            "Usage: /reply USER_ID MESSAGE"
        )
        return

    try:

        user_id = int(parts[1])
        message = parts[2]

        await context.bot.send_message(
            chat_id=user_id,
            text=f"📩 የአስተዳዳሪ መልዕክት:\n\n{message}"
        )

        await update.message.reply_text("Message sent.")

    except ValueError:

        await update.message.reply_text("Invalid USER_ID.")

    except Exception:

        logger.exception("Admin reply failed")

        await update.message.reply_text(
            "Message could not be sent."
        )


# ============== ADMIN HELP ==============

async def admin_help(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_admin(update):

        await update.message.reply_text("⛔ Access denied.")
        return

    await update.message.reply_text(
        "🔐 ADMIN COMMANDS\n\n"
        "/confirm USER_ID TICKET\n"
        "/reject USER_ID REASON\n"
        "/reply USER_ID MESSAGE\n"
        "/myid\n"
    )


# ============== GEMINI AI CHAT ==============

async def ai_chat(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user_text = update.message.text

    if not client:

        await update.message.reply_text(
            "🤖 Gemini AI API Key አልተዋቀረም።"
        )
        return

    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action=ChatAction.TYPING
    )

    prompt = (
        "You are Dawit Wendwsenbot, a helpful AI assistant. "
        "Answer accurately, clearly and politely. "
        "Support Amharic, Afaan Oromo and English. "
        "Always respond in the language used by the user. "
        "Do not claim that a payment is verified. "
        "Only the administrator can confirm payments.\n\n"
        f"User message:\n{user_text}"
    )

    try:

        response = await client.aio.models.generate_content(
            model=MODEL,
            contents=prompt
        )

        answer = response.text

        if not answer:

            answer = (
                "ይቅርታ፣ መልስ ማዘጋጀት አልቻልኩም። "
                "እንደገና ይሞክሩ።"
            )

        for i in range(0, len(answer), 4000):

            await update.message.reply_text(
                answer[i:i + 4000]
            )

    except Exception:

        logger.exception("Gemini AI request failed")

        await update.message.reply_text(
            "ይቅርታ። AI አገልግሎቱ ላይ ችግር ተፈጥሯል።\n"
            "እባክዎ ቆይተው እንደገና ይሞክሩ።"
        )


# ============== ERROR HANDLER ==============

async def error_handler(
    update: object,
    context: ContextTypes.DEFAULT_TYPE
):

    logger.error(
        "Bot error occurred",
        exc_info=context.error
    )


# ============== RUN BOT ==============

def main():

    application = Application.builder().token(TOKEN).build()

    # Commands
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("payment", payment))
    application.add_handler(CommandHandler("myid", myid))
    application.add_handler(CommandHandler("help", help_command))

    # Admin commands
    application.add_handler(CommandHandler("confirm", confirm_payment))
    application.add_handler(CommandHandler("reject", reject_payment))
    application.add_handler(CommandHandler("reply", admin_reply))
    application.add_handler(CommandHandler("admin", admin_help))

    # Buttons
    application.add_handler(
        CallbackQueryHandler(button_handler)
    )

    # Payment receipts
    application.add_handler(
        MessageHandler(
            filters.PHOTO & ~filters.COMMAND,
            receive_receipt
        )
    )

    # AI text messages
    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            ai_chat
        )
    )

    application.add_error_handler(error_handler)

    logger.info("Dawit Wendwsenbot is starting...")

    application.run_polling()


if __name__ == "__main__":
    main()
