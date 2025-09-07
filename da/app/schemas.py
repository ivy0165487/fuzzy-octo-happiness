
from pydantic import BaseModel

class BridgeIn(BaseModel):
    name: str
    telegram_chat_id: str
    discord_channel_id: str

class BridgeOut(BridgeIn):
    id: int
    active: bool
