"""CrewAI call hooks. Importing the module registers nothing."""

from adapters.framework_support import checked_text, instructions


def before(context):
    messages = context.messages
    if messages and messages[0].get("role") == "system":
        first = {**messages[0], "content": instructions(messages[0]["content"])}
        updated = [first, *messages[1:]]
    else:
        updated = [{"role": "system", "content": instructions()}, *messages]
    # CrewAI requires preserving the original list object at this boundary.
    messages[:] = updated


def after(context):
    if context.response is None:
        return None
    return checked_text(context.response)


def register():
    """Register once at startup. Return both handles for scoped removal."""
    from crewai.hooks import HookAborted, InterceptionPoint, on

    def strict(callback):
        # This dispatcher only propagates its documented abort exception.
        def call(context):
            try:
                return callback(context)
            except Exception as error:
                raise HookAborted("Executor Protocol rejected the call", source=callback) from error

        return call

    return (
        on(InterceptionPoint.PRE_MODEL_CALL)(strict(before)),
        on(InterceptionPoint.POST_MODEL_CALL)(strict(after)),
    )
