
# ---------------- AI CHAT ----------------

async def ai_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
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

        answer = response.text

        if not answer:
            answer = "ይቅርታ፣ መልስ ማግኘት አልቻልኩም።"

        for i in range(0, len(answer), 4000):
            await update.message.reply_text(answer[i:i+4000])

    except Exception:
        logger.exception("Gemini AI request failed")
        await update.message.reply_text(
            "ይቅርታ። AI አገልግሎቱ ላይ ችግር ተፈጥሯል። "
            "እባክዎ ቆይተው እንደገና ይሞክሩ።"
        )
