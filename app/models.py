from pydantic import BaseModel
from datetime import datetime, timezone
from enum import StrEnum

class MessageType(StrEnum):
    CHAT = "chat"
    JOIN = "join"
    LEAVE = "leave"
    ERROR = "error"

class ChatMessage(BaseModel):
    type: MessageType
    room: str
    user: str
    text: str
    timestamp: str = ""

    def with_timestamp(self) -> "ChatMessage":
        return self.model_copy(update={"timestamp": datetime.now(timezone.utc).isoformat()})

    def to_json(self) -> str:
        return self.model_dump_json()

    @classmethod
    def from_json(cls, raw: str) -> "ChatMessage":
        return cls.model_validate_json(raw)