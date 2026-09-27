import asyncio
import uuid
from collections import deque

import httpx
from httpx_sse import aconnect_sse
from langchain.agents import create_agent

from agent_core.llm import model
from sayvero.constants import (
    BEE_CONNECT_TIMEOUT_SECONDS,
    BEE_STREAM_URL,
    KEEP_DECISION,
    MAX_SEEN_UTTERANCES,
    MOCK_INTERVAL_SECONDS,
    MOCK_UTTERANCES,
    NEW_UTTERANCE_EVENT,
    QUEUE_MAX_SIZE,
)
from sayvero.database import SessionLocal, create_tables
from sayvero.models import AnalysisResult, FindingEntity, NewUtterance, utc_now
from sayvero.prompts import DATA_PROCESSOR_SYS_PROMPT, STREAM_ANALYZER_SYS_PROMPT

stream_analyzer_agent = create_agent(model=model, system_prompt=STREAM_ANALYZER_SYS_PROMPT)
data_processor_agent = create_agent(model=model, system_prompt=DATA_PROCESSOR_SYS_PROMPT,
                                    response_format=AnalysisResult)
utterance_incoming_queue: asyncio.Queue[NewUtterance] = asyncio.Queue(maxsize=QUEUE_MAX_SIZE)
utterance_processing_queue: asyncio.Queue[NewUtterance] = asyncio.Queue(maxsize=QUEUE_MAX_SIZE)
analysis_result_queue: asyncio.Queue[tuple[NewUtterance, AnalysisResult]] = asyncio.Queue(maxsize=QUEUE_MAX_SIZE)
seen = set()
seen_order = deque()


async def generate_mock_utterances():
    conversation_uuid = str(uuid.uuid4())
    for index, text in enumerate(MOCK_UTTERANCES):
        if index:
            await asyncio.sleep(MOCK_INTERVAL_SECONDS)
        utterance = NewUtterance(
            type=NEW_UTTERANCE_EVENT,
            conversation_uuid=conversation_uuid,
            id=index + 1,
            sample_id=str(uuid.uuid4()),
            start=index * MOCK_INTERVAL_SECONDS,
            end=(index + 1) * MOCK_INTERVAL_SECONDS,
            text=text,
            spoken_at=utc_now(),
        )
        await utterance_incoming_queue.put(utterance)
        print(utterance.spoken_at, utterance.text)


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


async def run_analyzer():
    while True:
        utterance: NewUtterance = await utterance_incoming_queue.get()
        if is_new_utterance(utterance):
            response = await stream_analyzer_agent.ainvoke({"messages": [{"role": "user", "content": utterance.text}]})
            decision = response["messages"][-1].content
            print(f"{decision}: {utterance.text}")
            if decision == KEEP_DECISION:
                await utterance_processing_queue.put(utterance)
        utterance_incoming_queue.task_done()


async def run_data_processor():
    while True:
        utterance = await utterance_processing_queue.get()
        response = await data_processor_agent.ainvoke({"messages": [{"role": "user", "content": utterance.text}]})
        analysis = response["structured_response"]
        print(analysis.findings)
        await analysis_result_queue.put((utterance, analysis))
        utterance_processing_queue.task_done()


async def run_save_findings():
    while True:
        utterance, analysis = await analysis_result_queue.get()
        async with SessionLocal() as session:
            for finding in analysis.findings:
                session.add(FindingEntity(
                    original=finding.original,
                    category=finding.category,
                    alternatives=finding.alternatives,
                    explanation=finding.explanation,
                    importance=finding.importance,
                    utterance=utterance.text,
                    utterance_alternative=finding.utterance_alternative,
                    spoken_at=utterance.spoken_at,
                ))
            await session.commit()
        analysis_result_queue.task_done()


async def run_agent(use_mock_data: bool = False):
    await create_tables()
    async with asyncio.TaskGroup() as tasks:
        workers = [
            tasks.create_task(run_analyzer()),
            tasks.create_task(run_data_processor()),
            tasks.create_task(run_save_findings()),
        ]
        await (generate_mock_utterances() if use_mock_data else listen_for_new_utterances())
        await utterance_incoming_queue.join()
        await utterance_processing_queue.join()
        await analysis_result_queue.join()
        for worker in workers:
            worker.cancel()
