from pydantic import BaseModel, Field


class AutocompleteRequest(BaseModel):
    code: str
    cursor_position: int = Field(alias="cursorPosition")
    language: str = "python"

    class Config:
        populate_by_name = True


class AutocompleteResponse(BaseModel):
    suggestion: str

