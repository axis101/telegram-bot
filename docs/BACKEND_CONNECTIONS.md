# Backend Connections — Telegram Daily Quote Bot

## External Services

### 1. Telegram Bot API

| Property | Value |
|----------|-------|
| **Endpoint** | `https://api.telegram.org/bot<token>/` |
| **Protocol** | HTTPS (polling via `getUpdates`) |
| **Auth** | Bot token in URL path |
| **Rate Limits** | 30 messages/second to different chats, 1 msg/second to same chat |
| **Used By** | `python-telegram-bot` library (abstracted) |

**Connection flow:**
```
bot.py → ApplicationBuilder().token(TOKEN).build()
       → app.run_polling()
       → Long-polls Telegram servers for updates
       → Sends messages via Bot API
```

**Failure handling:**
- `python-telegram-bot` retries failed requests automatically
- Network errors are logged and retried on next poll cycle

---

### 2. ZenQuotes API

| Property | Value |
|----------|-------|
| **Endpoint** | `https://zenquotes.io/api/random` |
| **Protocol** | HTTPS GET |
| **Auth** | None (free tier, no API key) |
| **Rate Limits** | 5 requests/second (free tier) |
| **Timeout** | 5 seconds (configured in `fetch_quote()`) |
| **Used By** | `bot.py` → `fetch_quote()` |

**Response format:**
```json
[
  {
    "q": "The only way to do great work is to love what you do.",
    "a": "Steve Jobs",
    "h": "<blockquote>...</blockquote>"
  }
]
```

**Fields used:** `q` (quote text), `a` (author)

**Failure handling:**
- Any exception (timeout, HTTP error, JSON parse error, network failure) triggers fallback to `quotes.py`
- Failures are logged at INFO level
- No retries — single attempt then fallback

---

### 3. Local Fallback (quotes.py)

| Property | Value |
|----------|-------|
| **Type** | In-memory Python list |
| **Size** | 20 quotes |
| **Format** | List of `(quote_text, author)` tuples |
| **Used When** | ZenQuotes API request fails for any reason |

---

## Connection Diagram

```
                    ┌─────────────────────────┐
                    │     Telegram Servers     │
                    │  api.telegram.org        │
                    └────────┬────────────────┘
                             │
                     Long Polling (HTTPS)
                     Bot Token auth
                             │
                    ┌────────▼────────────────┐
                    │        bot.py            │
                    │  python-telegram-bot     │
                    └────────┬────────────────┘
                             │
                    HTTPS GET (no auth)
                    5s timeout
                             │
              ┌──────────────▼──────────────┐
              │      ZenQuotes API          │
              │  zenquotes.io/api/random    │
              └──────────────┬──────────────┘
                             │
                        on failure
                             │
              ┌──────────────▼──────────────┐
              │       quotes.py             │
              │  In-memory fallback list    │
              └─────────────────────────────┘
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `TELEGRAM_BOT_TOKEN` | Yes | Bot token from @BotFather |

## Ports & Network

- **Inbound:** None (polling model, no open ports)
- **Outbound:** HTTPS (443) to `api.telegram.org` and `zenquotes.io`
