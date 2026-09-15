"""The smallest agent that runs: a model and nothing else.

Useful as a connectivity check and as the starting point for a new agent.

    cd sample/hello && uv run langgraph dev
"""

from deepagents import create_deep_agent

from agent_core.models import model

# langgraph.json points at this module-level variable: "./agent.py:graph"
graph = create_deep_agent(model=model)
