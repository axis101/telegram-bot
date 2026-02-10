import logging
import os
from datetime import time

import requests
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

from quotes import get_random_quote

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

ZENQUOTES_URL = "https://zenquotes.io/api/random"


def fetch_quote() -> str:
    """Fetch a quote from ZenQuotes API, falling back to the built-in list."""
    try:
        resp = requests.get(ZENQUOTES_URL, timeout=5)
        resp.raise_for_status()
        data = resp.json()
        text = data[0]["q"]
        author = data[0]["a"]
    except Exception:
        logger.info("API unavailable, using fallback quote list")
        text, author = get_random_quote()
    return f"✨ {text}\n\n— {author}"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Hello! I'm your Daily Quote Bot.\n\n"
        "Commands:\n"
        "/quote — Get an inspirational quote\n\n"
        "I'll also send you a quote every day at 9:00 AM UTC!"
    )


async def quote(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(fetch_quote())


async def daily_quote(context: ContextTypes.DEFAULT_TYPE) -> None:
    """Job callback: send a daily quote to the chat that started the bot."""
    await context.bot.send_message(chat_id=context.job.chat_id, text=fetch_quote())


async def schedule_daily(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Schedule a daily quote job for this chat (called automatically on /start)."""
    chat_id = update.effective_chat.id

    # Remove existing jobs for this chat to avoid duplicates
    current_jobs = context.job_queue.get_jobs_by_name(str(chat_id))
    for job in current_jobs:
        job.schedule_removal()

    # Schedule daily at 09:00 UTC
    context.job_queue.run_daily(
        daily_quote,
        time=time(hour=9, minute=0),
        chat_id=chat_id,
        name=str(chat_id),
    )
    logger.info("Scheduled daily quote for chat %s", chat_id)


async def start_with_schedule(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start: send welcome message and schedule daily quotes."""
    await start(update, context)
    await schedule_daily(update, context)


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise SystemExit("TELEGRAM_BOT_TOKEN not set. Copy .env.example to .env and add your token.")

    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start_with_schedule))
    app.add_handler(CommandHandler("quote", quote))

    logger.info("Bot started")
    app.run_polling()


if __name__ == "__main__":
    main()
