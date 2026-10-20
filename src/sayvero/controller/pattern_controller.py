from fastapi import APIRouter, HTTPException, status

from sayvero.constants import PATTERNS_API_PREFIX
from sayvero.database import SessionLocal
from sayvero.models import PatternDto, PatternSort
from sayvero.pattern_service import PatternService

router = APIRouter(prefix=PATTERNS_API_PREFIX, tags=["patterns"])
pattern_service = PatternService(SessionLocal)


@router.get("", response_model=list[PatternDto])
async def list_weekly_patterns(sort: PatternSort = PatternSort.FREQUENT) -> list[PatternDto]:
    return await pattern_service.get_weekly(sort)


@router.delete("/{pattern_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_pattern(pattern_id: str):
    if not await pattern_service.delete(pattern_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pattern not found")
