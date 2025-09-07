import os
import io
import asyncio
import discord
from telegram import Update, InputFile
from telegram.ext import Application, MessageHandler, filters, ContextTypes
from dotenv import load_dotenv

# Load env vars
load_dotenv()

# Imports — adjust to your project layout
from ..bridge_manager import manager
from ..models import Log
from ..db import SessionLocal



def create_app(token: str, discord_bot: discord.Client):
    app = Application.builder().token(token).build()


    
    async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not update.message:
            return

        chat = update.effective_chat
        bridge = manager.find_by_telegram_chat(chat.id)
        if not bridge:
            return

        sender = update.message.from_user.full_name if update.message.from_user else "Unknown"
        text = update.message.text or update.message.caption or ""

        # Collect files
        files = []

        # Photos
        if update.message.photo:
            try:
                photo = update.message.photo[-1]
                tgfile = await photo.get_file()
                data = await tgfile.download_as_bytearray()
                files.append(("photo.jpg", bytes(data), "image/jpeg"))
            except Exception as e:
                print("[Telegram] photo error:", e)

        # Documents
        if update.message.document:
            try:
                doc = update.message.document
                tgfile = await doc.get_file()
                data = await tgfile.download_as_bytearray()
                files.append((doc.file_name or "file.bin", bytes(data), doc.mime_type or "application/octet-stream"))
            except Exception as e:
                print("[Telegram] document error:", e)

        # 🔗 Send into Discord
        try:
            channel = discord_bot.get_channel(int(bridge.discord_channel_id))
            if channel:
                print(f"[Telegram] [Debug] Got channel from cache: {channel} ({channel.id})")
            else:
                print(f"[Telegram] [Debug] Cache miss for {bridge.discord_channel_id}, trying fetch...")
                channel = await discord_bot.fetch_channel(int(bridge.discord_channel_id))
                print(f"[Telegram] [Debug] Successfully fetched: {channel} ({channel.id})")
        except Exception as e:
            import traceback
            print(f"[Telegram] ❌ Channel resolution failed for {bridge.discord_channel_id}")
            traceback.print_exc()
            return

        
        channel = discord_bot.get_channel(int(bridge.discord_channel_id))
                                          

        content = f"**{sender}:** {text}" if text else f"**{sender}** sent a file"
        try:
            if files:
                discord_files = [
                    discord.File(io.BytesIO(data), filename=fname)
                    for fname, data, mime in files
                ]
                await channel.send(content, files=discord_files)
            else:
                await channel.send(content)
        except Exception as e:
            print("[Telegram] Discord send error:", e)

        # Optional DB log
        try:
            with SessionLocal() as db:
                lg = Log(direction="T2D", bridge_id=bridge.id, content=text or "[media]")
                db.add(lg)
                db.commit()
        except Exception as e:
            print("[Telegram] Log error:", e)

    # Register handler
    app.add_handler(MessageHandler(filters.ALL, handle))
    return app


if __name__ == "__main__":
    TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
    if not TELEGRAM_TOKEN:
        raise RuntimeError("TELEGRAM_TOKEN not found in .env file")

    # Dummy Discord bot client (replace with your real one!)
    discord_bot = discord.Client(intents=discord.Intents.default())

    app = create_app(TELEGRAM_TOKEN, discord_bot)
    app.run_polling()
