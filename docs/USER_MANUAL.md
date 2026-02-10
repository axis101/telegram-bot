# User Manual — Telegram Daily Quote Bot

## For Bot Users

### Getting Started
1. Open Telegram and search for your bot by its username
2. Press **Start** or type `/start`
3. You're subscribed — you'll receive a daily quote at 9:00 AM UTC

### Commands

| Command | What it does |
|---------|-------------|
| `/start` | Subscribe to daily quotes and see the welcome message |
| `/quote` | Get a random inspirational quote right now |

### FAQ

**When do daily quotes arrive?**
Every day at 9:00 AM UTC. Convert to your timezone:
- US Eastern: 4:00 AM EST / 5:00 AM EDT
- US Pacific: 1:00 AM PST / 2:00 AM PDT
- Central Europe: 10:00 AM CET / 11:00 AM CEST
- India: 2:30 PM IST

**Can I use this in a group chat?**
Yes. Add the bot to a group and send `/start`. The entire group will receive daily quotes.

**How do I stop daily quotes?**
Currently, remove the bot from the chat or block it. An `/unsubscribe` command is planned for a future version.

**Where do quotes come from?**
The bot fetches quotes from the ZenQuotes API. If the API is unreachable, it picks from a built-in collection of 20 curated quotes.

---

## For Bot Administrators

### Prerequisites
- Python 3.9+
- A Telegram Bot Token (from [@BotFather](https://t.me/BotFather))

### Setup

```bash
# Clone the repo
git clone https://github.com/axis101/telegram-bot.git
cd telegram-bot

# Configure
cp .env.example .env
# Edit .env and add your bot token

# Install dependencies
pip install -r requirements.txt

# Run
python bot.py
```

### Creating a Bot Token
1. Open Telegram and message [@BotFather](https://t.me/BotFather)
2. Send `/newbot`
3. Follow the prompts to name your bot
4. Copy the token BotFather gives you
5. Paste it into your `.env` file

### Running in Production

**Keep it running with nohup:**
```bash
nohup python bot.py > bot.log 2>&1 &
```

**Or with systemd (Linux):**
```ini
[Unit]
Description=Telegram Quote Bot
After=network.target

[Service]
WorkingDirectory=/path/to/telegram-bot
ExecStart=/usr/bin/python3 bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

### Troubleshooting

| Problem | Solution |
|---------|----------|
| `TELEGRAM_BOT_TOKEN not set` | Ensure `.env` exists with your token |
| Bot doesn't respond | Check that `python bot.py` is running and has internet access |
| No daily quotes after restart | Users need to send `/start` again (subscriptions are in-memory) |
| API quotes not working | ZenQuotes may be rate-limited or down — fallback quotes will be used automatically |
