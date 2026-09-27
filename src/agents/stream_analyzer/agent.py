from langchain.agents import create_agent

from agent_core.llm import model
from agents.stream_analyzer.prompts import SYSTEM_PROMPT

stream_analyzer_agent = create_agent(model=model, system_prompt=SYSTEM_PROMPT)
