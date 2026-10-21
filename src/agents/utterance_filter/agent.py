from langchain.agents import create_agent

from agent_core.llm import model
from agents.utterance_filter.prompts import SYSTEM_PROMPT

utterance_filter_agent = create_agent(model=model, system_prompt=SYSTEM_PROMPT)
