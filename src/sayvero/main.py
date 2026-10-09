import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from sayvero.constants import (
    CORS_ALLOWED_ORIGINS,
    FINDING_ORGANIZER_INTERVAL_SECONDS,
    TEMPLATES_DIR,
)
from sayvero.controller import pattern_controller
from sayvero.controller.pattern_controller import pattern_service
from sayvero.database import create_tables
from sayvero.finding_organizer import run_finding_organizer_agent
from sayvero.models import PatternSort
from sayvero.time_utils import TimeUtils
from sayvero.utterance_pipeline import run_utterance_pipeline

run_agent_event = asyncio.Event()


async def agent_scheduler():
    while True:
        await asyncio.sleep(FINDING_ORGANIZER_INTERVAL_SECONDS)
        run_agent_event.set()


async def agent_worker():
    while True:
        await run_agent_event.wait()
        run_agent_event.clear()
        await run_finding_organizer_agent()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    utterance_pipeline_task = asyncio.create_task(run_utterance_pipeline())
    agent_scheduler_task = asyncio.create_task(agent_scheduler())
    agent_worker_task = asyncio.create_task(agent_worker())
    tasks = [agent_scheduler_task, agent_worker_task, utterance_pipeline_task]

    yield
    for task in tasks:
        task.cancel()

    await asyncio.gather(*tasks, return_exceptions=True)


app = FastAPI(lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=CORS_ALLOWED_ORIGINS, allow_methods=["GET"])
app.include_router(pattern_controller.router)
templates = Jinja2Templates(directory=TEMPLATES_DIR)
templates.env.filters["spoken_at"] = TimeUtils.format_spoken_at


@app.get("/patterns", response_class=HTMLResponse)
async def patterns_page(request: Request, sort: PatternSort = PatternSort.FREQUENT):
    patterns = await pattern_service.get_weekly(sort)
    return templates.TemplateResponse(request, "patterns.html", {"patterns": patterns, "sort": sort})
