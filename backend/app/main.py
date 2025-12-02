from __future__ import annotations

import asyncio

from fastapi import Depends, FastAPI, WebSocket, WebSocketDisconnect, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routers import autocomplete as autocomplete_router
from app.api.routers import rooms as rooms_router
from app.core.config import get_settings
from app.core.database import get_session, init_db
from app.services.collaboration_manager import CollaborationManager
from app.services import room_service

settings = get_settings()
app = FastAPI(title=settings.app_name)

manager = CollaborationManager()


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(rooms_router.router, prefix=settings.api_prefix)
app.include_router(autocomplete_router.router, prefix=settings.api_prefix)


@app.on_event("startup")
async def on_startup() -> None:
    await init_db()


@app.websocket("/ws/{room_id}")
async def websocket_endpoint(
    websocket: WebSocket, room_id: str, session: AsyncSession = Depends(get_session)
) -> None:
    try:
        await room_service.touch_room(session, room_id)
    except ValueError:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await manager.connect(room_id, websocket)

    try:
        while True:
            message = await websocket.receive_json()
            message_type = message.get("type")

            if message_type == "update":
                code = message.get("code", "")
                await manager.handle_update(room_id, code, sender=websocket)
            elif message_type == "ping":
                await websocket.send_json({"type": "pong"})
            else:
                await websocket.send_json(
                    {"type": "error", "message": f"Unknown message type: {message_type}"}
                )
    except WebSocketDisconnect:
        await manager.disconnect(room_id, websocket)
    except Exception:
        await manager.disconnect(room_id, websocket)
        await websocket.close()

