from langchain_core.tools import tool
from sqlalchemy import select

from sayvero.database import SessionLocal
from sayvero.models import FindingEntity, PatternEntity

NO_PATTERNS = "No patterns found"
NO_FINDINGS_WITHOUT_PATTERN = "No findings without a pattern found"


def format_pattern(pattern: PatternEntity) -> str:
    return f"id:{pattern.id}, pattern:{pattern.pattern}, alternative:{pattern.alternative}"


@tool(description="Returns the existing Patterns, one per line, as 'id:<id>, pattern:<pattern>, alternative:<alternative>'.")
async def get_patterns() -> str:
    async with SessionLocal() as session:
        patterns = list(await session.scalars(select(PatternEntity)))
    if not patterns:
        return NO_PATTERNS
    lines = []
    for pattern in patterns:
        lines.append(format_pattern(pattern))
    return "\n".join(lines)


@tool(description="Returns the Findings that don't have a Pattern, one line per original text, as '<ids>: <original> - <category> [<count>]'.")
async def get_findings_without_pattern() -> str:
    async with SessionLocal() as session:
        findings = list(await session.scalars(select(FindingEntity).where(FindingEntity.pattern_id.is_(None))))
    if not findings:
        return NO_FINDINGS_WITHOUT_PATTERN
    findings_by_original: dict[str, list[FindingEntity]] = {}
    for finding in findings:
        findings_by_original.setdefault(finding.original, []).append(finding)
    lines = []
    for original, grouped_findings in findings_by_original.items():
        ids = []
        for finding in grouped_findings:
            ids.append(finding.id)
        lines.append(f"{'|'.join(ids)}: {original} - {grouped_findings[0].category} [{len(grouped_findings)}]")
    return "\n".join(lines)


@tool(description="Creates a new Pattern. 'pattern' is the recurring mistake in its base form, e.g. 'make groceries'; 'alternative' is the natural phrasing, e.g. 'go grocery shopping'. Returns the new Pattern, whose id you pass to 'assign_pattern_to_findings'.")
async def create_pattern(pattern: str, alternative: str) -> str:
    pattern_entity = PatternEntity(pattern=pattern, alternative=alternative)
    async with SessionLocal() as session:
        session.add(pattern_entity)
        await session.commit()
    return format_pattern(pattern_entity)


@tool(description="Assigns an existing Pattern to one or more Findings. 'pattern_id' comes from 'get_patterns' or 'create_pattern'; 'finding_ids' come from 'get_findings_without_pattern'.")
async def assign_pattern_to_findings(pattern_id: str, finding_ids: list[str]) -> str:
    async with SessionLocal() as session:
        pattern = await session.get(PatternEntity, pattern_id)
        if not pattern:
            return f"Pattern {pattern_id} not found"
        findings = list(await session.scalars(select(FindingEntity).where(FindingEntity.id.in_(finding_ids))))
        for finding in findings:
            finding.pattern_id = pattern_id
        await session.commit()
    return f"Assigned pattern '{pattern.pattern}' to {len(findings)} of {len(finding_ids)} findings"
