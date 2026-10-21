import asyncio
import logging
from collections import deque

import httpx
from httpx_sse import aconnect_sse

from agents.data_processor.agent import data_processor_agent
from agents.stream_analyzer.agent import stream_analyzer_agent
from sayvero.constants import (
    BEE_CONNECT_TIMEOUT_SECONDS,
    BEE_STREAM_URL,
    KEEP_DECISION,
    MAX_SEEN_UTTERANCES,
    NEW_UTTERANCE_EVENT,
    QUEUE_MAX_SIZE,
    UTTERANCE_AGENT_TIMEOUT_SECONDS,
)
from sayvero.database import SessionLocal
from sayvero.models import AnalysisResult, FindingEntity, NewUtterance

utterance_incoming_queue: asyncio.Queue[NewUtterance] = asyncio.Queue(maxsize=QUEUE_MAX_SIZE)
utterance_processing_queue: asyncio.Queue[NewUtterance] = asyncio.Queue(maxsize=QUEUE_MAX_SIZE)
analysis_result_queue: asyncio.Queue[tuple[NewUtterance, AnalysisResult]] = asyncio.Queue(maxsize=QUEUE_MAX_SIZE)
seen = set()
seen_order = deque()
logger = logging.getLogger(__name__)


async def listen_for_new_utterances():
    timeout = httpx.Timeout(BEE_CONNECT_TIMEOUT_SECONDS, read=None)
    async with httpx.AsyncClient(timeout=timeout) as client:
        async with aconnect_sse(client, "GET", BEE_STREAM_URL, params={"types": NEW_UTTERANCE_EVENT}) as source:
            async for event in source.aiter_sse():
                if event.event == NEW_UTTERANCE_EVENT:
                    utterance = NewUtterance.from_payload(event.json())
                    await utterance_incoming_queue.put(utterance)
                    print(utterance.spoken_at, utterance.text)


def is_new_utterance(utterance: NewUtterance) -> bool:
    text = utterance.text
    if text in seen:
        return False
    seen.add(text)
    seen_order.append(text)
    if len(seen) > MAX_SEEN_UTTERANCES:
        seen.remove(seen_order.popleft())
    return True


async def run_filter_agent():
    while True:
        utterance: NewUtterance = await utterance_incoming_queue.get()
        try:
            if is_new_utterance(utterance):
                request = stream_analyzer_agent.ainvoke({"messages": [{"role": "user", "content": utterance.text}]})
                response = await asyncio.wait_for(request, UTTERANCE_AGENT_TIMEOUT_SECONDS)
                decision = response["messages"][-1].content
                print(f"{decision}: {utterance.text}")
                if decision == KEEP_DECISION:
                    await utterance_processing_queue.put(utterance)
        except Exception:
            logger.exception("Filter agent failed on utterance: %s", utterance.text)
        utterance_incoming_queue.task_done()


async def run_english_coach_agent():
    while True:
        utterance = await utterance_processing_queue.get()
        try:
            request = data_processor_agent.ainvoke({"messages": [{"role": "user", "content": utterance.text}]})
            response = await asyncio.wait_for(request, UTTERANCE_AGENT_TIMEOUT_SECONDS)
            analysis: AnalysisResult = response["structured_response"]
            print(analysis.findings)
            await analysis_result_queue.put((utterance, analysis))
        except Exception:
            logger.exception("English coach agent failed on utterance: %s", utterance.text)
        utterance_processing_queue.task_done()


async def run_save_findings():
    while True:
        utterance, analysis_result = await analysis_result_queue.get()
        async with SessionLocal() as session:
            for finding in analysis_result.findings:
                session.add(FindingEntity(
                    original=finding.original,
                    category=finding.category,
                    alternatives=[finding.alternative],
                    explanation=finding.explanation,
                    importance=finding.importance,
                    utterance=utterance.text,
                    utterance_alternative=finding.utterance_alternative,
                    spoken_at=utterance.spoken_at,
                ))
            await session.commit()
        analysis_result_queue.task_done()


async def run_utterance_pipeline():
    async with asyncio.TaskGroup() as tasks:
        workers = [
            tasks.create_task(run_filter_agent()),
            tasks.create_task(run_english_coach_agent()),
            tasks.create_task(run_save_findings()),
        ]
        await listen_for_new_utterances()
        await utterance_incoming_queue.join()
        await utterance_processing_queue.join()
        await analysis_result_queue.join()
        for worker in workers:
            worker.cancel()
