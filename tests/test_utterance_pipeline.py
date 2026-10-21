import asyncio
from collections import deque

import pytest

from sayvero import utterance_pipeline
from sayvero.models import AnalysisResult, NewUtterance, utc_now

HANG = "hang"
FAIL = "fail"
OK = "ok"
TEST_AGENT_TIMEOUT_SECONDS = 0.05
TEST_WAIT_SECONDS = 2


class FlakyAgent:
    def __init__(self, response):
        self.response = response

    async def ainvoke(self, request):
        text = request["messages"][0]["content"]
        if text == HANG:
            await asyncio.Event().wait()
        if text == FAIL:
            raise RuntimeError("model call failed")
        return self.response


def build_utterance(text: str) -> NewUtterance:
    return NewUtterance(type="new-utterance", conversation_uuid="conversation", id=1, sample_id="sample", start=0.0, end=1.0, text=text, spoken_at=utc_now())


@pytest.fixture(autouse=True)
def fresh_pipeline_state(monkeypatch):
    monkeypatch.setattr(utterance_pipeline, "utterance_incoming_queue", asyncio.Queue())
    monkeypatch.setattr(utterance_pipeline, "utterance_processing_queue", asyncio.Queue())
    monkeypatch.setattr(utterance_pipeline, "analysis_result_queue", asyncio.Queue())
    monkeypatch.setattr(utterance_pipeline, "seen", set())
    monkeypatch.setattr(utterance_pipeline, "seen_order", deque())
    monkeypatch.setattr(utterance_pipeline, "UTTERANCE_AGENT_TIMEOUT_SECONDS", TEST_AGENT_TIMEOUT_SECONDS)


async def run_worker_until(worker, queue: asyncio.Queue):
    task = asyncio.create_task(worker())
    try:
        return await asyncio.wait_for(queue.get(), TEST_WAIT_SECONDS)
    finally:
        task.cancel()


async def test_filter_agent_keeps_processing_after_a_hanging_and_a_failing_call(monkeypatch):
    keep_message = type("Message", (), {"content": utterance_pipeline.KEEP_DECISION})()
    monkeypatch.setattr(utterance_pipeline, "stream_analyzer_agent", FlakyAgent({"messages": [keep_message]}))
    for text in [HANG, FAIL, OK]:
        await utterance_pipeline.utterance_incoming_queue.put(build_utterance(text))
    utterance = await run_worker_until(utterance_pipeline.run_filter_agent, utterance_pipeline.utterance_processing_queue)
    assert utterance.text == OK


async def test_english_coach_agent_keeps_processing_after_a_hanging_and_a_failing_call(monkeypatch):
    analysis = AnalysisResult(findings=[])
    monkeypatch.setattr(utterance_pipeline, "data_processor_agent", FlakyAgent({"structured_response": analysis}))
    for text in [HANG, FAIL, OK]:
        await utterance_pipeline.utterance_processing_queue.put(build_utterance(text))
    utterance, result = await run_worker_until(utterance_pipeline.run_english_coach_agent, utterance_pipeline.analysis_result_queue)
    assert utterance.text == OK
    assert result == analysis
