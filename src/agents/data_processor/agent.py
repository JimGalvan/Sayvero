from langchain.agents import create_agent

from agent_core.llm import model
from agents.data_processor.prompts import SYSTEM_PROMPT
from sayvero.models import AnalysisResult

data_processor_agent = create_agent(model=model, system_prompt=SYSTEM_PROMPT, response_format=AnalysisResult)
