"""Diffusion temps réel des événements vers les clients WebSocket."""

import asyncio
import json

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        self.channels: dict[str, set[WebSocket]] = {"monitoring": set(), "alerts": set()}

    async def connect(self, channel: str, ws: WebSocket) -> None:
        await ws.accept()
        self.channels[channel].add(ws)

    def disconnect(self, channel: str, ws: WebSocket) -> None:
        self.channels[channel].discard(ws)

    async def broadcast(self, channel: str, message: dict) -> None:
        payload = json.dumps(message, default=str)
        dead = []
        for ws in list(self.channels[channel]):
            try:
                await ws.send_text(payload)
            except Exception:  # client parti : on le retire simplement
                dead.append(ws)
        for ws in dead:
            self.disconnect(channel, ws)

    def broadcast_threadsafe(self, loop: asyncio.AbstractEventLoop | None, channel: str, message: dict) -> None:
        if loop and loop.is_running():
            asyncio.run_coroutine_threadsafe(self.broadcast(channel, message), loop)


manager = ConnectionManager()
