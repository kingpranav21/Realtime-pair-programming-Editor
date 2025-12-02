from __future__ import annotations

from fastapi import APIRouter

from app.schemas.autocomplete import AutocompleteRequest, AutocompleteResponse
from app.services.autocomplete_service import generate_suggestion

router = APIRouter(prefix="/autocomplete", tags=["autocomplete"])


@router.post("/", response_model=AutocompleteResponse)
async def autocomplete(payload: AutocompleteRequest) -> AutocompleteResponse:
    return generate_suggestion(payload)

