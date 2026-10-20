from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from sqlalchemy.orm import joinedload, selectinload

from sayvero.models import FindingEntity, PatternDto, PatternEntity, PatternSort
from sayvero.time_utils import TimeUtils


class PatternService:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self.session_factory = session_factory

    async def get_weekly(self, sort: PatternSort) -> list[PatternDto]:
        week_start_datetime = TimeUtils.get_week_start_datetime()
        findings = await self.find_findings_since(week_start_datetime)
        patterns = self.group_by_pattern(findings)
        if sort == PatternSort.FREQUENT:
            patterns.sort(key=lambda pattern: pattern.frequency, reverse=True)
        return patterns

    async def delete(self, pattern_id: str) -> bool:
        async with self.session_factory() as session:
            pattern = await session.get(PatternEntity, pattern_id, options=[selectinload(PatternEntity.findings)])
            if not pattern:
                return False
            await session.delete(pattern)
            await session.commit()
        return True

    async def find_findings_since(self, since: datetime) -> list[FindingEntity]:
        statement = (
            select(FindingEntity)
            .options(joinedload(FindingEntity.pattern))
            .where(FindingEntity.pattern_id.is_not(None), FindingEntity.spoken_at >= since)
            .order_by(FindingEntity.spoken_at.desc())
        )
        async with self.session_factory() as session:
            return list(await session.scalars(statement))

    @staticmethod
    def group_by_pattern(findings: list[FindingEntity]) -> list[PatternDto]:
        patterns_by_id = {}
        for finding in findings:
            if finding.pattern_id in patterns_by_id:
                patterns_by_id[finding.pattern_id].frequency += 1
            else:
                patterns_by_id[finding.pattern_id] = PatternDto.from_entities(finding.pattern, finding, frequency=1)
        return list(patterns_by_id.values())
