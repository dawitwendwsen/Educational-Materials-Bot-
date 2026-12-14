
import os
import logging

from google import genai
from telegram import Update, ChatAction
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# ---------------- CONFIGURATION ----------------

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

MODEL = "gemini-2.5-flash"

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is missing")

if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing")

client = genai.Client(api_key=GEMINI_API_KEY)


# ---------------- START COMMAND ----------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "ሰላም! እንኳን ወደ Dawit Wendwsenbot በደህና መጡ።\n\n"
        "እኔ AI Assistant ነኝ።\n"
        "በአማርኛ፣ Afaan Oromo ወይም English ልነጋገርዎት እችላለሁ።"
    )


# ---------------- AI CHAT ----------------

async def ai_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if not update.message or not update.message.text:
        return

    user_text = update.message.text

    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action=ChatAction.TYPING
    )

    try:
        prompt = (
            "You are Dawit Wendwsenbot, a helpful AI assistant. "
            "Answer in Amharic, Afaan Oromo, or English "
            "according to the user's language. "
            "Be accurate, clear and polite.\n\n"
            f"User: {user_text}"
        )

        response = await client.aio.models.generate_content(
            model=MODEL,
            contents=prompt
        )

        answer = response.text or "ይቅርታ፣ መልስ ማግኘት አልቻልኩም።"

        for i in range(0, len(answer), 4000):
            await update.message.reply_text(answer[i:i + 4000])

    except Exception:
        logger.exception("Gemini AI request failed")
        await update.message.reply_text(
            "ይቅርታ። AI አገልግሎቱ ላይ ችግር ተፈጥሯል። "
            "እባክዎ ቆይተው እንደገና ይሞክሩ።"
        )


# ---------------- MAIN ----------------

def main():

    application = (
        Application.builder()
        .token(BOT_TOKEN)
        .build()
    )

    application.add_handler(CommandHandler("start", start))

    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, ai_chat)
    )

    logger.info("Dawit Wendwsenbot is starting...")

    application.run_polling()


if __name__ == "__main__":
    main()
