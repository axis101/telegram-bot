# Telegram Daily Quote Bot

## Overview
A Telegram bot that sends daily inspirational quotes. Uses ZenQuotes API with a built-in fallback list.

## Setup
1. Create a bot via @BotFather on Telegram to get a token
2. `cp .env.example .env` and add your token
3. `pip install -r requirements.txt`
4. `python bot.py`

## Architecture
- `bot.py` — Main entry point. Handles commands (`/start`, `/quote`) and schedules daily quotes via `JobQueue`
- `quotes.py` — Fallback quote list and `get_random_quote()` helper
- Quote source: ZenQuotes API (`https://zenquotes.io/api/random`), falls back to built-in list on failure

## Key Details
- Uses `python-telegram-bot` v20+ async API
- Daily quotes scheduled at 09:00 UTC per chat via `run_daily`
- Bot token loaded from `.env` via `python-dotenv`
