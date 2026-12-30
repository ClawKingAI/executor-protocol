"""Single-turn middleware for a smolagents tool-calling agent."""

from adapters.framework_support import checked_text, instructions


def run(model, task, system=None, *, agent_type=None):
    if agent_type is None:
        from smolagents import ToolCallingAgent as agent_type
    agent = agent_type(model=model, tools=[], instructions=instructions(system), verbosity_level=-1)
    answer = agent.run(task, stream=False, return_full_result=False)
    return checked_text(answer)
