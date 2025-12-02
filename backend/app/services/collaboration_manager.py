from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any

from fastapi import WebSocket

from app.core.database import async_session_factory
from app.services import room_service


@dataclass
class RoomRuntimeState:
    room_id: str
    code: str = ""
    connections: set[WebSocket] = field(default_factory=set)
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)


class CollaborationManager:
    """Handle in-memory state and websocket coordination per room."""

    def __init__(self) -> None:
        self._states: dict[str, RoomRuntimeState] = {}
        self._state_lock = asyncio.Lock()

    async def _load_state(self, room_id: str) -> RoomRuntimeState:
        async with self._state_lock:
            if room_id in self._states:
                return self._states[room_id]

            async with async_session_factory() as session:
                room = await room_service.get_room(session, room_id)
                if room is None:
                    raise ValueError(f"Room {room_id} not found")
                state = RoomRuntimeState(room_id=room_id, code=room.code or "")
                self._states[room_id] = state
                return state

    async def connect(self, room_id: str, websocket: WebSocket) -> RoomRuntimeState:
        state = await self._load_state(room_id)
        await websocket.accept()
        state.connections.add(websocket)
        await websocket.send_json({"type": "init", "code": state.code})
        return state

    async def disconnect(self, room_id: str, websocket: WebSocket) -> None:
        state = self._states.get(room_id)
        if not state:
            return

        state.connections.discard(websocket)
        if not state.connections:
            async with self._state_lock:
                self._states.pop(room_id, None)

    async def handle_update(
        self, room_id: str, code: str, sender: WebSocket | None = None
    ) -> None:
        state = await self._load_state(room_id)

        async with state.lock:
            state.code = code
            await self._broadcast(state, code, sender)

        await self._persist(room_id, code)

    async def _broadcast(
        self, state: RoomRuntimeState, code: str, sender: WebSocket | None
    ) -> None:
        payload: dict[str, Any] = {"type": "update", "code": code}
        coroutines = []
        for connection in state.connections:
            if sender is not None and connection is sender:
                continue
            coroutines.append(self._safe_send(connection, payload))
        if coroutines:
            await asyncio.gather(*coroutines, return_exceptions=True)

    async def _persist(self, room_id: str, code: str) -> None:
        async with async_session_factory() as session:
            await room_service.update_room_code(session, room_id, code)

    @staticmethod
    async def _safe_send(websocket: WebSocket, data: dict[str, Any]) -> None:
        try:
            await websocket.send_json(data)
        except Exception:
            await websocket.close()

