import uuid

from agents.finding_organizer.agent import finding_organizer_agent
from agents.finding_organizer.prompts import ORGANIZE_REQUEST


async def run_finding_organizer_agent():
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    response = await finding_organizer_agent.ainvoke({"messages": [{"role": "user", "content": ORGANIZE_REQUEST}]}, config)
    print(response["messages"][-1].content)
