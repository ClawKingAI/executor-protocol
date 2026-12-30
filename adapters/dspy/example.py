"""Exercise a DSPy signature and prediction callback offline."""

from types import SimpleNamespace

from adapters.dspy import predictor
from executor_protocol import NANO


def signature(fields):
    assert fields == "task -> report"
    return SimpleNamespace(with_instructions=lambda value: value)


def predict(system):
    assert system == NANO

    def local(*, task):
        total = sum(map(int, task.split()))
        text = f"Done: Added 2 and 3\nResult: 2 + 3 = {total}\nBlocked: None\nNeeded: None"
        return SimpleNamespace(report=text)

    return local


if __name__ == "__main__":
    api = SimpleNamespace(Signature=signature, Predict=predict)
    print(predictor(api=api)("2 3"))
