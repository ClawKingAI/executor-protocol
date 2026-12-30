"""OpenAI Agents SDK middleware for a single agent with text instructions."""

from adapters.framework_support import checked_text, instructions


async def run(agent, task, *, runner=None):
    if runner is None:
        from agents import Runner as runner
    scoped = agent.clone(instructions=instructions(agent.instructions))
    result = await runner.run(scoped, task)
    return checked_text(result.final_output)
