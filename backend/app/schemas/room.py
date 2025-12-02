from datetime import datetime

from pydantic import BaseModel, Field


class RoomCreateResponse(BaseModel):
    room_id: str = Field(alias="roomId")

    class Config:
        populate_by_name = True


class RoomState(BaseModel):
    room_id: str = Field(alias="roomId")
    code: str = ""
    updated_at: datetime | None = Field(default=None, alias="updatedAt")

    class Config:
        populate_by_name = True

