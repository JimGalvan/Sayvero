from sqlalchemy import select

from agents.finding_organizer.agent import finding_organizer_agent
from agents.finding_organizer.prompts import ORGANIZE_REQUEST
from sayvero.database import SessionLocal
from sayvero.models import FindingEntity


async def has_findings_without_pattern() -> bool:
    async with SessionLocal() as session:
        finding_id = await session.scalar(select(FindingEntity.id).where(FindingEntity.pattern_id.is_(None)).limit(1))
    return bool(finding_id)


async def run_finding_organizer_agent():
    if not await has_findings_without_pattern():
        return
    response = await finding_organizer_agent.ainvoke({"messages": [{"role": "user", "content": ORGANIZE_REQUEST}]})
    print(response["messages"][-1].content)
