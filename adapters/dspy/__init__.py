"""Build a DSPy prediction callback with a text report field."""

from adapters.framework_support import checked_text, instructions


def predictor(system=None, *, api=None):
    if api is None:
        import dspy as api
    signature = api.Signature("task -> report").with_instructions(instructions(system))
    predict = api.Predict(signature)

    def invoke(task):
        return checked_text(predict(task=task).report)

    return invoke
