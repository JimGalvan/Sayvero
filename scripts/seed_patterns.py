import asyncio
from datetime import timedelta

from sqlalchemy import select

from sayvero.database import SessionLocal, create_tables
from sayvero.models import FindingEntity, PatternEntity, utc_now
from sayvero.time_utils import TimeUtils

PATTERNS = [
    {
        "pattern": "explain me",
        "alternative": "explain to me",
        "category": "Preposition",
        "explanation": "'Explain' needs 'to' before the person: explain something to someone.",
        "findings": [
            ("explain me", "Can you explain me how the new schedule works?", "Can you explain to me how the new schedule works?", 17),
            ("explain you", "Let me explain you what happened with the order.", "Let me explain to you what happened with the order.", 4),
        ],
    },
    {
        "pattern": "I am agree",
        "alternative": "I agree",
        "category": "Grammar",
        "explanation": "'Agree' is a verb, not an adjective, so it doesn't take 'am': just say 'I agree'.",
        "findings": [
            ("I am agree", "I am agree with you, it's way too expensive.", "I agree with you, it's way too expensive.", 15),
            ("I'm agree", "Yeah, I'm agree, let's leave at six.", "Yeah, I agree, let's leave at six.", 2.5),
        ],
    },
    {
        "pattern": "make homework",
        "alternative": "do homework",
        "category": "Collocation",
        "explanation": "In English you 'do' homework, chores, and the dishes. 'Make' is for things you create.",
        "findings": [
            ("make my homework", "I have to make my homework before the game.", "I have to do my homework before the game.", 12),
            ("making his homework", "He's making his homework right now, he can't talk.", "He's doing his homework right now, he can't talk.", 1.5),
        ],
    },
    {
        "pattern": "I have hunger",
        "alternative": "I'm hungry",
        "category": "Unnatural phrasing",
        "explanation": "English uses 'be' with hungry, thirsty, cold, and scared: I'm hungry, not I have hunger.",
        "findings": [
            ("I have hunger", "I have hunger, do you want to get tacos?", "I'm hungry, do you want to get tacos?", 6),
        ],
    },
    {
        "pattern": "depends of",
        "alternative": "depends on",
        "category": "Preposition",
        "explanation": "'Depend' always takes 'on': it depends on the weather.",
        "findings": [
            ("depends of", "It depends of the weather, honestly.", "It depends on the weather, honestly.", 3.5),
        ],
    },
    {
        "pattern": "Is very important",
        "alternative": "It's very important",
        "category": "Grammar",
        "explanation": "English sentences need a subject. Start with 'it' even when Spanish would drop it.",
        "findings": [
            ("Is very important", "Is very important to send the invoice today.", "It's very important to send the invoice today.", 5),
        ],
    },
    {
        "pattern": "like very much this",
        "alternative": "really like this",
        "category": "Word order",
        "explanation": "Don't put 'very much' between the verb and its object. Say 'I really like this song' or 'I like this song a lot'.",
        "findings": [
            ("like very much this", "I like very much this song, who sings it?", "I really like this song, who sings it?", 8),
        ],
    },
    {
        "pattern": "live here since three years",
        "alternative": "have lived here for three years",
        "category": "Verb tense",
        "explanation": "For something that started in the past and is still true, use the present perfect with 'for' and a length of time.",
        "findings": [
            ("live here since three years", "We live here since three years, we love it.", "We've lived here for three years, we love it.", 9),
        ],
    },
    {
        "pattern": "present you my friend",
        "alternative": "introduce you to my friend",
        "category": "Word choice",
        "explanation": "When people meet for the first time, you 'introduce' them. 'Present' is for shows and awards.",
        "findings": [
            ("present you my friend", "Let me present you my friend Ana.", "Let me introduce you to my friend Ana.", 14),
        ],
    },
]


async def seeded_this_week(session, name: str) -> bool:
    statement = (
        select(FindingEntity.id)
        .join(PatternEntity)
        .where(PatternEntity.pattern == name, FindingEntity.spoken_at >= TimeUtils.get_week_start_datetime())
        .limit(1)
    )
    return bool(await session.scalar(statement))


async def seed():
    await create_tables()
    async with SessionLocal() as session:
        now = utc_now()
        seeded = 0
        for data in PATTERNS:
            if await seeded_this_week(session, data["pattern"]):
                continue
            seeded += 1
            pattern = PatternEntity(pattern=data["pattern"], alternative=data["alternative"])
            for original, utterance, utterance_alternative, hours_ago in data["findings"]:
                pattern.findings.append(FindingEntity(
                    original=original,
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
        print(f"Seeded {seeded} missing patterns.")


if __name__ == "__main__":
    asyncio.run(seed())
