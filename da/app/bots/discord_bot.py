import os
import asyncio
import io
import aiohttp
import discord
from discord.ext import commands
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Imports — adjust depending on your project structure
from ..bridge_manager import manager
from ..models import Log
from ..db import SessionLocal


intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True


def create_bot(telegram_send_fn):
    bot = commands.Bot(command_prefix="!", intents=intents)

    # Create one aiohttp session to reuse
    session = aiohttp.ClientSession()

    @bot.event
    async def on_ready():
        print(f"[Discord] Logged in as {bot.user}")

    @bot.event
    async def on_message(message: discord.Message):
        if message.author.bot:
            return

        bridge = manager.find_by_discord_channel(message.channel.id)
        if not bridge:
            return

        sender = message.author.display_name
        text = message.content

        files = []
        for att in message.attachments:
            try:
                data = await att.read()
                files.append((att.filename, data, att.content_type or "application/octet-stream"))
            except Exception as e:
                print("[Discord] attachment error:", e)

        await telegram_send_fn(bridge, sender, text, files)

        # Let commands still work
        await bot.process_commands(message)

    async def send_to_discord(channel_id: int, sender: str, text: str):
        """Helper that Telegram side can call"""
        channel = bot.get_channel(channel_id)
        if not channel:
            print(f"[Discord] No channel found for {channel_id}")
            return
        await channel.send(f"**{sender}:** {text}")

    # Properly close aiohttp when bot stops
    @bot.event
    async def on_close():
        await session.close()

    return bot, send_to_discord


if __name__ == "__main__":
    DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
    if not DISCORD_TOKEN:
        raise RuntimeError("DISCORD_TOKEN not found in .env file")

    # Example placeholder, replace with your real telegram_send_fn
    async def dummy_telegram_send(bridge, sender, text, files):
        print(f"[Telegram <- Discord] {sender}: {text} ({len(files)} files)")

    bot, _ = create_bot(dummy_telegram_send)
    bot.run(DISCORD_TOKEN)
