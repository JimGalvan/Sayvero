import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from sayvero.utterance_pipeline import listen_for_new_utterances
from sayvero.constants import TEMPLATES_DIR
from sayvero.database import SessionLocal, create_tables
from sayvero.models import PatternSort
from sayvero.pattern_service import PatternService
from sayvero.time_utils import TimeUtils

run_agent_event = asyncio.Event()


async def run_finding_organizer_agent():
    pass


async def agent_scheduler():
    while True:
        await asyncio.sleep(600)
        run_agent_event.set()


async def agent_worker():
    while True:
        await run_agent_event.wait()
        run_agent_event.clear()
        await run_finding_organizer_agent()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    listen_for_utterances_task = asyncio.create_task(listen_for_new_utterances())
    agent_scheduler_task = asyncio.create_task(agent_scheduler())
    agent_worker_task = asyncio.create_task(agent_worker())
    tasks = [agent_scheduler_task, agent_worker_task, listen_for_utterances_task]

    yield
    for task in tasks:
        task.cancel()

    await asyncio.gather(*tasks, return_exceptions=True)


app = FastAPI(lifespan=lifespan)
templates = Jinja2Templates(directory=TEMPLATES_DIR)
templates.env.filters["spoken_at"] = TimeUtils.format_spoken_at
pattern_service = PatternService(SessionLocal)


@app.get("/patterns", response_class=HTMLResponse)
async def patterns_page(request: Request, sort: PatternSort = PatternSort.FREQUENT):
    patterns = await pattern_service.get_weekly(sort)
    return templates.TemplateResponse(request, "patterns.html", {"patterns": patterns, "sort": sort})
