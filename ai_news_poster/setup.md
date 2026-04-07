# AI News Poster Setup Guide

This guide walks you through getting all the required credentials and configuring the pipeline.

---

## Prerequisites

- Python 3.10+ installed
- A Gmail account (for RSS via Gmail, optional)
- A Telegram account
- A Facebook Page (create at facebook.com/pages)

---

## Step 1: Get Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Click **Create API Key**
3. Copy the key (starts with `AIza...`)
4. Add to `.env`:

```
GEMINI_API_KEY=your_key_here
```

**Free tier**: 15 requests/minute, 1M tokens/day

---

## Step 2: Create Telegram Bot

1. Open Telegram and search for **@BotFather**
2. Send `/newbot` command
3. Follow prompts to name your bot (e.g., `AI News Poster`)
4. Copy the bot token (e.g., `123456:ABC-DEF...`)
5. Add to `.env`:

```
TELEGRAM_BOT_TOKEN=your_token_here
```

### Get Your Chat ID

1. Start a chat with your new bot
2. Send any message
3. Go to `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates`
4. Look for `"chat":{"id":123456789}` - that's your chat ID
5. Add to `.env`:

```
TELEGRAM_CHAT_ID=your_chat_id
```

---

## Step 3: Facebook Page Access Token

### Option A: Facebook Developers Console (Recommended)

1. Go to [developers.facebook.com](https://developers.facebook.com/)
2. Click **My Apps** → **Create App** → Select **Other** → **Business**
3. Add your Facebook Page to the app:
   - Go to **Settings** → **Basic**
   - Scroll to **Add Platform** → Select **Pages**
4. Get permanent token:
   - Go to **Tools** → **Graph API Explorer**
   - Select your App and Page
   - Click **Get Token** → **Get Page Access Token**
   - The token shown is temporary. For permanent:
     - Use the token with `GET /me/accounts` endpoint
     - Or use [Facebook Business Manager](https://business.facebook.com/)

### Quick Temporary Token (for testing)

1. Go to [Graph API Explorer](https://developers.facebook.com/tools/graph-explorer/)
2. Select your Page under **User or Page**
3. Click **Get Token** → **Get Page Access Token**
4. Copy the token (expires in ~1 hour)
5. For permanent: use [this tool](https://developers.facebook.com/docs/pages/access-tokens#long-lived) or generate via app

Add to `.env`:

```
FB_PAGE_ID=your_page_id
FB_PAGE_ACCESS_TOKEN=your_token
```

**Find Page ID**: Go to your Facebook Page → About → Page ID, or use [findmyfbid.in](https://findmyfbid.in/)

---

## Step 4: Install Dependencies

Open terminal in `ai_news_poster/` folder:

```bash
pip install -r requirements.txt
```

---

## Step 5: Configure .env

Edit `.env` with all your credentials. Example:

```
GEMINI_API_KEY=AIzaSy...
TELEGRAM_BOT_TOKEN=123456:ABC...
TELEGRAM_CHAT_ID=123456789
FB_PAGE_ID=123456789012345
FB_PAGE_ACCESS_TOKEN=EAAC...
GMAIL_ADDRESS=your@gmail.com
GMAIL_APP_PASSWORD=xxxx xxxx xxxx
NEWS_RSS_FEEDS=https://tldr.tech/api/latest/ai,https://www.bensbites.com/feed
```

### For Gmail App Password

1. Go to [Google Account](https://myaccount.google.com/) → **Security**
2. Enable 2-Step Verification
3. Go to **App Passwords** (search "app password")
4. Generate new password for "Mail"
5. Use that 16-character password in `.env`

---

## Step 6: Test Run

```bash
cd ai_news_poster
python main.py
```

You'll be prompted on Telegram - reply with `/approve` or `/reject`.

---

## Step 7: Schedule Daily Run

### Option A: Task Scheduler (Windows)

1. Open **Task Scheduler** (search in Start menu)
2. Click **Create Basic Task**
3. Name: `AI News Poster Daily`
4. Trigger: **Daily** (e.g., 8:00 AM)
5. Action: **Start a program**
6. Program: `python`
7. Arguments: `"C:\path\to\ai_news_poster\main.py"`
8. Start in: `C:\path\to\ai_news_poster`

### Option B: Use run.bat

Simply double-click `run.bat` in the `ai_news_poster` folder to run manually.

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "No new stories" | Check RSS feeds are valid and accessible |
| Telegram not sending | Verify bot token and chat ID are correct |
| Facebook posting fails | Re-generate access token (may have expired) |
| Image not generating | Check internet connection to pollinations.ai |
| Module not found | Run `pip install -r requirements.txt` from project folder |

---

## Files Overview

| File | Purpose |
|------|---------|
| `main.py` | Main pipeline orchestrator |
| `config.py` | Loads environment variables |
| `agents/*.py` | Individual pipeline steps |
| `.env` | All API credentials (never commit) |
| `posts_log.csv` | History of posted content |
| `run.bat` | Quick launcher for Windows |
| `output/` | Generated images (auto-created) |

---

## Notes

- All APIs used have free tiers sufficient for daily posting
- The approval gate waits up to 10 minutes for response
- Failed/timeout posts are logged in `posts_log.csv`
- Images are auto-saved to `output/post_image.jpg`