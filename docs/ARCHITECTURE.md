# Architecture — Telegram Daily Quote Bot

## System Overview

```
┌─────────────┐       ┌──────────────┐       ┌─────────────────┐
│  Telegram    │◄─────►│   bot.py     │──────►│  ZenQuotes API  │
│  Users       │       │  (main app)  │       │  (external)     │
└─────────────┘       └──────┬───────┘       └─────────────────┘
                             │                        │
                             │ fallback               │ failure
                             ▼                        │
                      ┌──────────────┐                │
                      │  quotes.py   │◄───────────────┘
                      │  (built-in)  │
                      └──────────────┘
```

## Components

### bot.py — Application Core
- **Responsibility:** Command handling, scheduling, quote delivery
- **Framework:** `python-telegram-bot` v20+ (async)
- **Entry point:** `main()` → builds application, registers handlers, starts polling

### quotes.py — Fallback Data
- **Responsibility:** Provides quotes when the external API is unavailable
- **Interface:** `get_random_quote()` → returns `(text, author)` tuple
- **Data:** 20 hardcoded inspirational quotes

### .env — Configuration
- **Responsibility:** Stores `TELEGRAM_BOT_TOKEN`
- **Loaded by:** `python-dotenv` at startup

## Data Flow

### On-Demand Quote (`/quote`)
```
User sends /quote
  → quote() handler called
  → fetch_quote() tries ZenQuotes API (5s timeout)
  → Success: format API response
  → Failure: call get_random_quote() from quotes.py
  → Send formatted quote to user
```

### Daily Quote (Scheduler)
```
09:00 UTC triggers JobQueue
  → daily_quote() callback fires
  → fetch_quote() (same flow as above)
  → Send to subscribed chat_id
```

### Subscription (`/start`)
```
User sends /start
  → Send welcome message
  → Register run_daily job for this chat_id
  → Deduplicates by removing existing jobs for same chat_id
```

## Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| No database | Simplicity — subscriptions live in memory via JobQueue. Restarting the bot requires users to `/start` again. Acceptable for v1. |
| API-first with fallback | Maximizes quote variety while guaranteeing availability |
| 5-second API timeout | Fast enough to not block user experience, long enough for slow responses |
| Per-chat scheduling | Each chat gets its own job, supporting both DMs and group chats |
| Polling (not webhooks) | No server/domain required — runs anywhere with outbound internet |

## Deployment Model
- Single Python process
- No persistent storage
- Runs on any machine with Python 3.9+ and internet access
- Stateless beyond in-memory job schedule
