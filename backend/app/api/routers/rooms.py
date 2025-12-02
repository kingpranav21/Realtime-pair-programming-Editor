from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.schemas.room import RoomCreateResponse, RoomState
from app.services import room_service

router = APIRouter(prefix="/rooms", tags=["rooms"])


@router.post("/", response_model=RoomCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_room(session: AsyncSession = Depends(get_session)) -> RoomCreateResponse:
    room = await room_service.create_room(session)
    return RoomCreateResponse(roomId=room.room_id)


@router.get("/{room_id}", response_model=RoomState)
async def get_room(room_id: str, session: AsyncSession = Depends(get_session)) -> RoomState:
    room = await room_service.get_room(session, room_id)
    if room is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")
    return RoomState(roomId=room.room_id, code=room.code, updatedAt=room.updated_at)

