import asyncio
import logging

from sqlalchemy import select

from agents.finding_organizer.agent import finding_organizer_agent
from agents.finding_organizer.prompts import ORGANIZE_REQUEST
from sayvero.constants import (
    FINDING_ORGANIZER_INTERVAL_SECONDS,
    FINDING_ORGANIZER_TIMEOUT_SECONDS,
)
from sayvero.database import SessionLocal
from sayvero.models import FindingEntity

logger = logging.getLogger(__name__)


async def has_findings_without_pattern() -> bool:
    async with SessionLocal() as session:
        finding_id = await session.scalar(select(FindingEntity.id).where(FindingEntity.pattern_id.is_(None)).limit(1))
    return bool(finding_id)


async def run_finding_organizer_agent():
    if not await has_findings_without_pattern():
        return
    request = finding_organizer_agent.ainvoke({"messages": [{"role": "user", "content": ORGANIZE_REQUEST}]})
    response = await asyncio.wait_for(request, FINDING_ORGANIZER_TIMEOUT_SECONDS)
    print(response["messages"][-1].content)


async def run_finding_organizer_periodically():
    while True:
        await asyncio.sleep(FINDING_ORGANIZER_INTERVAL_SECONDS)
        try:
            await run_finding_organizer_agent()
        except Exception:
            logger.exception("Finding organizer failed")
