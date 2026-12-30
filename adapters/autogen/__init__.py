"""Single-turn text middleware for Microsoft AutoGen AgentChat."""

from adapters.framework_support import checked_text, instructions


async def run(client, task, system=None, *, agent_type=None):
    if agent_type is None:
        from autogen_agentchat.agents import AssistantAgent as agent_type
    agent = agent_type(name="executor", model_client=client, system_message=instructions(system))
    result = await agent.run(task=task)
    if not result.messages or result.messages[-1].source != "executor":
        raise ValueError("No final message from executor")
    return checked_text(result.messages[-1].content)
