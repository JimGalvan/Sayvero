from deepagents import create_deep_agent
from langgraph.checkpoint.memory import MemorySaver

from agent_core.llm import model
from agents.finding_organizer.prompts import SYSTEM_PROMPT
from agents.finding_organizer.tools import (
    assign_pattern_to_findings,
    create_pattern,
    get_findings_without_pattern,
    get_patterns,
)

finding_organizer_agent = create_deep_agent(
    model=model,
    system_prompt=SYSTEM_PROMPT,
    checkpointer=MemorySaver(),
    tools=[get_findings_without_pattern, get_patterns, create_pattern, assign_pattern_to_findings],
)
