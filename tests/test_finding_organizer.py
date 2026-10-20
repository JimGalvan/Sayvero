import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from sayvero import finding_organizer
from sayvero.models import Base, FindingEntity, PatternEntity, utc_now


class FakeAgent:
    def __init__(self):
        self.calls = 0

    async def ainvoke(self, request):
        self.calls += 1
        return {"messages": [type("Message", (), {"content": "done"})()]}


def build_finding(pattern: PatternEntity | None = None) -> FindingEntity:
    return FindingEntity(
        original="explain me",
        category="Grammar",
        alternatives=["explain to me"],
        explanation="",
        importance="high",
        utterance="Can you explain me this?",
        utterance_alternative="Can you explain this to me?",
        spoken_at=utc_now(),
        pattern=pattern,
    )


@pytest.fixture
async def session_factory(monkeypatch):
    engine = create_async_engine("sqlite+aiosqlite://", poolclass=StaticPool)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    monkeypatch.setattr(finding_organizer, "SessionLocal", factory)
    yield factory
    await engine.dispose()


@pytest.fixture
def agent(monkeypatch):
    fake_agent = FakeAgent()
    monkeypatch.setattr(finding_organizer, "finding_organizer_agent", fake_agent)
    return fake_agent


async def test_skips_agent_when_every_finding_has_a_pattern(session_factory, agent):
    async with session_factory() as session:
        session.add(build_finding(PatternEntity(pattern="explain me", alternative="explain to me")))
        await session.commit()
    await finding_organizer.run_finding_organizer_agent()
    assert agent.calls == 0


async def test_runs_agent_when_a_finding_has_no_pattern(session_factory, agent):
    async with session_factory() as session:
        session.add(build_finding())
        await session.commit()
    await finding_organizer.run_finding_organizer_agent()
    assert agent.calls == 1
