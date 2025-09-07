
import asyncio
from typing import Dict, Optional
from sqlalchemy.orm import Session
from .models import Bridge

class BridgeManager:
    def __init__(self):
        self._bridges: Dict[int, Bridge] = {}
        self._lock = asyncio.Lock()

    def load_from_db(self, db: Session):
        self._bridges = {b.id: b for b in db.query(Bridge).filter_by(active=True).all()}

    async def add(self, bridge: Bridge):
        async with self._lock:
            self._bridges[bridge.id] = bridge

    async def remove(self, bridge_id: int):
        async with self._lock:
            self._bridges.pop(bridge_id, None)

    def find_by_discord_channel(self, channel_id: int) -> Optional[Bridge]:
        for b in self._bridges.values():
            if int(b.discord_channel_id) == int(channel_id) and b.active:
                return b
        return None

    def find_by_telegram_chat(self, chat_id: int) -> Optional[Bridge]:
        for b in self._bridges.values():
            if int(b.telegram_chat_id) == int(chat_id) and b.active:
                return b
        return None

manager = BridgeManager()
