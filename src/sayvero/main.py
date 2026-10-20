import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sayvero.constants import CORS_ALLOWED_ORIGINS, FINDING_ORGANIZER_INTERVAL_SECONDS
from sayvero.controller import pattern_controller
from sayvero.database import create_tables
from sayvero.finding_organizer import run_finding_organizer_agent
from sayvero.utterance_pipeline import run_utterance_pipeline


async def run_finding_organizer_periodically():
    while True:
        await asyncio.sleep(FINDING_ORGANIZER_INTERVAL_SECONDS)
        await run_finding_organizer_agent()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    tasks = [
        asyncio.create_task(run_utterance_pipeline()),
        asyncio.create_task(run_finding_organizer_periodically()),
    ]
    yield
    for task in tasks:
        task.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)


app = FastAPI(lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=CORS_ALLOWED_ORIGINS, allow_methods=["GET", "DELETE"])
app.include_router(pattern_controller.router)
