from agents.finding_organizer.agent import finding_organizer_agent
from agents.finding_organizer.prompts import ORGANIZE_REQUEST


async def run_finding_organizer_agent():
    response = await finding_organizer_agent.ainvoke({"messages": [{"role": "user", "content": ORGANIZE_REQUEST}]})
    print(response["messages"][-1].content)
