import asyncio
from datetime import timedelta

from sqlalchemy import select

from sayvero.database import SessionLocal, create_tables
from sayvero.models import FindingEntity, PatternEntity, utc_now

PATTERNS = [
    {
        "pattern": "make groceries",
        "alternative": "go grocery shopping",
        "category": "Collocation",
        "explanation": "'Groceries' are the things you buy, not an action. For the errand, say 'go grocery shopping'.",
        "findings": [
            ("Yesterday I went to the store to make groceries before work.", "Yesterday I went grocery shopping before work.", 2),
            ("We still need to make groceries for the party.", "We still need to go grocery shopping for the party.", 30),
            ("I will leave early to make groceries.", "I'm leaving early to go grocery shopping.", 54),
        ],
    },
    {
        "pattern": "explain me",
        "alternative": "explain to me",
        "category": "Grammar",
        "explanation": "'Explain' needs 'to' before the person: explain something to someone.",
        "findings": [
            ("Can you explain me how the new flow works?", "Can you explain to me how the new flow works?", 1),
            ("Please explain me the pricing again.", "Could you explain the pricing to me again?", 40),
        ],
    },
    {
        "pattern": "I have 30 years",
        "alternative": "I'm 30 years old",
        "category": "Grammar",
        "explanation": "In English, age uses 'be', not 'have': I'm 30, or I'm 30 years old.",
        "findings": [
            ("Oh, I have 30 years, and I moved here in May.", "Oh, I'm 30, and I moved here in May.", 24),
        ],
    },
    {
        "pattern": "since two weeks",
        "alternative": "for two weeks",
        "category": "Verb tense",
        "explanation": "Use 'for' with a length of time and 'since' with a starting point.",
        "findings": [
            ("I'm working on it since two weeks.", "I've been working on it for two weeks.", 60),
            ("She lives here since three years.", "She's lived here for three years.", 240),
        ],
    },
    {
        "pattern": "take a decision",
        "alternative": "make a decision",
        "category": "Collocation",
        "explanation": "American English says 'make a decision'.",
        "findings": [
            ("We have to take a decision by Monday.", "We have to make a decision by Monday.", 70),
        ],
    },
]


async def seed():
    await create_tables()
    async with SessionLocal() as session:
        if await session.scalar(select(PatternEntity.id).limit(1)):
            print("Patterns already seeded.")
            return
        now = utc_now()
        for data in PATTERNS:
            pattern = PatternEntity(pattern=data["pattern"], alternative=data["alternative"])
            for utterance, utterance_alternative, hours_ago in data["findings"]:
                pattern.findings.append(FindingEntity(
                    original=data["pattern"],
                    category=data["category"],
                    alternatives=[data["alternative"]],
                    explanation=data["explanation"],
                    importance="high",
                    utterance=utterance,
                    utterance_alternative=utterance_alternative,
                    spoken_at=now - timedelta(hours=hours_ago),
                ))
            session.add(pattern)
        await session.commit()
        print(f"Seeded {len(PATTERNS)} patterns.")


if __name__ == "__main__":
    asyncio.run(seed())
