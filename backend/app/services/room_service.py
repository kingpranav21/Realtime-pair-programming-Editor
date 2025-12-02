from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.room import Room, generate_room_id


async def create_room(session: AsyncSession) -> Room:
    """Create a new collaborative room and persist it."""

    room = Room(room_id=generate_room_id())
    session.add(room)
    await session.commit()
    await session.refresh(room)
    return room


async def get_room(session: AsyncSession, room_id: str) -> Room | None:
    """Fetch a room by identifier."""

    result = await session.execute(select(Room).where(Room.room_id == room_id))
    return result.scalar_one_or_none()


async def touch_room(session: AsyncSession, room_id: str) -> Room:
    """Ensure a room exists and return it."""

    room = await get_room(session, room_id)
    if room is None:
        raise ValueError(f"Room {room_id} not found")
    return room


async def update_room_code(session: AsyncSession, room_id: str, code: str) -> Room:
    """Persist latest code snapshot for room."""

    room = await touch_room(session, room_id)
    room.code = code
    await session.commit()
    await session.refresh(room)
    return room

