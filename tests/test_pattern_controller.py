from datetime import timedelta

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from sayvero.constants import PATTERNS_API_PREFIX
from sayvero.controller.pattern_controller import pattern_service
from sayvero.main import app
from sayvero.models import Base, FindingEntity, PatternEntity, utc_now


def build_finding(pattern: PatternEntity, utterance: str, seconds_ago: int) -> FindingEntity:
    return FindingEntity(
        original=pattern.pattern,
        category="Grammar",
        alternatives=[pattern.alternative],
        explanation="",
        importance="high",
        utterance=utterance,
        utterance_alternative=utterance,
        spoken_at=utc_now() - timedelta(seconds=seconds_ago),
        pattern=pattern,
    )


@pytest.fixture
async def client(monkeypatch):
    engine = create_async_engine("sqlite+aiosqlite://", poolclass=StaticPool)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    explain = PatternEntity(pattern="explain me", alternative="explain to me")
    agree = PatternEntity(pattern="I'm agree", alternative="I agree")
    async with session_factory() as session:
        session.add_all([
            build_finding(explain, "Can you explain me this?", 3),
            build_finding(explain, "Please explain me the plan.", 2),
            build_finding(agree, "Yes, I'm agree.", 1),
        ])
        await session.commit()
    monkeypatch.setattr(pattern_service, "session_factory", session_factory)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as http_client:
        yield http_client
    await engine.dispose()


async def test_lists_weekly_patterns_by_frequency(client):
    response = await client.get(PATTERNS_API_PREFIX)
    assert response.status_code == 200
    patterns = response.json()
    assert [pattern["pattern"] for pattern in patterns] == ["explain me", "I'm agree"]
    assert patterns[0]["frequency"] == 2
    assert patterns[0]["utterance"] == "Please explain me the plan."
    assert patterns[0]["original"] == "explain me"


async def test_lists_weekly_patterns_by_recency(client):
    response = await client.get(PATTERNS_API_PREFIX, params={"sort": "recent"})
    assert [pattern["pattern"] for pattern in response.json()] == ["I'm agree", "explain me"]


async def test_rejects_unknown_sort(client):
    response = await client.get(PATTERNS_API_PREFIX, params={"sort": "fading"})
    assert response.status_code == 422


async def test_deletes_pattern_with_its_findings(client):
    patterns = (await client.get(PATTERNS_API_PREFIX)).json()
    response = await client.delete(f"{PATTERNS_API_PREFIX}/{patterns[0]['id']}")
    assert response.status_code == 204
    remaining = (await client.get(PATTERNS_API_PREFIX)).json()
    assert [pattern["pattern"] for pattern in remaining] == ["I'm agree"]
    async with pattern_service.session_factory() as session:
        assert await session.scalar(select(func.count()).select_from(FindingEntity)) == 1


async def test_delete_unknown_pattern_returns_not_found(client):
    response = await client.delete(f"{PATTERNS_API_PREFIX}/missing")
    assert response.status_code == 404
