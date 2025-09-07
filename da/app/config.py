
from pydantic import BaseModel
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseModel):
    discord_token: str | None = os.getenv("DISCORD_TOKEN")
    telegram_token: str | None = os.getenv("TELEGRAM_TOKEN")
    admin_emails: list[str] = [e.strip() for e in os.getenv("ADMIN_EMAILS","admin@example.com").split(",") if e.strip()]
    host: str = os.getenv("HOST","0.0.0.0")
    port: int = int(os.getenv("PORT","5000"))
    secret_key: str = os.getenv("SECRET_KEY","dev_secret_change_me")
    public_base_url: str = os.getenv("PUBLIC_BASE_URL","http://localhost:5000")
    log_level: str = os.getenv("LOG_LEVEL","INFO")

    # Stripe
    stripe_secret: str | None = os.getenv("STRIPE_SECRET")
    stripe_price_id: str | None = os.getenv("STRIPE_PRICE_ID")
    stripe_webhook_secret: str | None = os.getenv("STRIPE_WEBHOOK_SECRET")

settings = Settings()
