from langchain.agents import create_agent

from agent_core.llm import model
from agents.english_coach.prompts import SYSTEM_PROMPT
from sayvero.models import CoachResult

english_coach_agent = create_agent(model=model, system_prompt=SYSTEM_PROMPT, response_format=CoachResult)
