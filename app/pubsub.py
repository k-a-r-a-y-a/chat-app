from __future__ import annotations

import asyncio
import logging
import os
from typing import Callable, Awaitable
import redis.asyncio as aioredis  # type: ignore[import]

logger = logging.getLogger(__name__)
REDIS_URL = os.environ.get("REDIS_URL", "redis://redis:6379")
CHANNEL_PREFIX = "chat:"

class RedisPubSub:
    def __init__(self, on_message: Callable[[str, str], Awaitable[None]]) -> None:
        self._on_message = on_message
        self._redis: aioredis.Redis | None = None
        self._sub: aioredis.client.PubSub | None = None
        self._task: asyncio.Task | None = None

    async def start(self) -> None:
        self._redis = aioredis.from_url(REDIS_URL, decode_responses=True)
        assert self._redis is not None
        self._sub = self._redis.pubsub()
        assert self._sub is not None
        # Subscribe to all chat channels (e.g., chat:general, chat:room1)
        await self._sub.psubscribe(f"{CHANNEL_PREFIX}*")
        self._task = asyncio.create_task(self._listen())
        logger.info("Redis Pub/Sub listener started")

    async def stop(self) -> None:
        if self._task:
            self._task.cancel()
            try: await self._task
            except asyncio.CancelledError: pass
        if self._sub: await self._sub.punsubscribe()
        if self._sub: await self._sub.close()
        if self._redis: await self._redis.aclose()
        logger.info("Redis Pub/Sub listener stopped")

    async def publish(self, room: str, message: str) -> None:
        if self._redis is None: raise RuntimeError("RedisPubSub not started")
        await self._redis.publish(f"{CHANNEL_PREFIX}{room}", message)

    async def _listen(self) -> None:
        assert self._sub is not None
        async for raw in self._sub.listen():
            if raw["type"] != "pmessage": continue
            channel: str = raw["channel"]
            data: str = raw["data"]
            # Extract room from "chat:room1" -> "room1"
            room = channel.removeprefix(CHANNEL_PREFIX)
            try:
                await self._on_message(room, data)
            except Exception:
                logger.exception("Error in pubsub on_message handler")