import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sayvero.constants import CORS_ALLOWED_ORIGINS
from sayvero.controller import pattern_controller
from sayvero.database import create_tables
from sayvero.finding_organizer import run_finding_organizer_periodically
from sayvero.utterance_pipeline import run_utterance_pipeline

logger = logging.getLogger(__name__)


def log_task_failure(task: asyncio.Task):
    if not task.cancelled() and task.exception():
        logger.error("Background task %s stopped", task.get_name(), exc_info=task.exception())


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    tasks = [
        asyncio.create_task(run_utterance_pipeline(), name="utterance_pipeline"),
        asyncio.create_task(run_finding_organizer_periodically(), name="finding_organizer"),
    ]
    for task in tasks:
        task.add_done_callback(log_task_failure)
    yield
    for task in tasks:
        task.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)


app = FastAPI(lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=CORS_ALLOWED_ORIGINS, allow_methods=["GET", "DELETE"])
app.include_router(pattern_controller.router)
