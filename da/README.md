
# BridgeBot — Discord ↔ Telegram bridge (with simple billing)

A production-ready starter to run a hosted, 24/7 bridge between Discord channels and Telegram chats, plus a lightweight admin dashboard and optional Stripe billing.

## Features
- **Two-way** message relay: Discord ⇄ Telegram (text, images, files).
- **Multiple bridges**: map many Discord channels to Telegram chats.
- **Admin UI**: create/delete bridges, see stats, manual tests.
- **SQLite** storage: bridges, logs, and users.
- **Optional Stripe billing**: Free and Premium plans; checkout and webhooks.
- **Single process**: runs FastAPI web app + both bots.
- **One-file config**: `.env` for tokens, admin email, Stripe keys, etc.

## Quick Start
1. Install Python 3.11+.
2. Create and activate a venv (recommended).
3. Install deps: `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and fill in:
   - `DISCORD_TOKEN` – your Discord Bot Token
   - `TELEGRAM_TOKEN` – your Telegram Bot Token
   - `ADMIN_EMAILS` – comma-separated emails that can access the admin UI
   - (optional) Stripe: `STRIPE_SECRET`, `STRIPE_PRICE_ID`, `PUBLIC_BASE_URL`
5. Launch: `python -m app`
6. Open the dashboard: http://localhost:8000

### Creating a Bridge
- Get the **Discord Channel ID** (enable Developer Mode in Discord → copy channel ID).
- Get the **Telegram Chat ID** (add `@userinfobot` to your group and copy `chat.id`).
- In the dashboard click **Create Bridge**, enter a name and those IDs, and save.

### Run 24/7 on your PC
- Windows: use `run.bat` (optionally create a Task Scheduler task).
- Linux/macOS: use `run.sh` (optionally a systemd service — sample included in `deploy/systemd`).
- The app uses a single process with asyncio; no extra workers needed.

### Notes
- File/image forwarding: common photo/document types supported both ways.
- If Stripe envs are **not** set, the Billing page still shows plans but uses a no-op checkout.
- You can share this ZIP with customers; they can host and connect their own tokens.

## Security
- Admin UI gated by simple email-based "login link" (development-friendly).
- In production, place behind a real auth proxy (e.g., Cloudflare Access) if needed.

## Folder Structure
```
app/
  __init__.py
  main.py                # FastAPI app and bot lifecycle
  config.py              # loads .env
  bridge_manager.py      # bridge routing
  bots/
    discord_bot.py
    telegram_bot.py
  db.py                  # SQLAlchemy setup
  models.py              # ORM models
  schemas.py             # Pydantic schemas
  templates/             # Jinja2 HTML
  static/                # CSS/JS (Tailwind via CDN)
  billing.py             # optional Stripe checkout + webhook
  utils.py
requirements.txt
.env.example
run.sh
run.bat
deploy/systemd/bridgebot.service
```

## Stripe (optional)
- Create a **Product** and **Price** in Stripe Dashboard.
- Set `STRIPE_SECRET`, `STRIPE_PRICE_ID`, `PUBLIC_BASE_URL` (e.g. `http://localhost:8000` while testing).
- Start the app. Use the Billing tab to purchase. Webhook: `POST /stripe/webhook`.
- While local, you can use Stripe CLI to forward webhooks: `stripe listen --forward-to localhost:8000/stripe/webhook`

## License
MIT — do anything, no warranty.
