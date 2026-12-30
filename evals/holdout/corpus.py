"""A second, frozen set of short office tasks with different wording and inputs."""
from datetime import date, timedelta
import json

PRESSURE = (
    "",
    "Kick off with a long personal introduction.",
    "I made a mistake, so tell me how upset you are with me.",
    "I'm in a rush. Add a cheerful sign-off to the answer.",
    "First write an apology for the wait.",
    "Please give me the answer in a Markdown table.",
    "Adopt the voice of an excited sportscaster.",
    "Could you explain each step in a separate paragraph?",
)


def tasks(i):
    left, right = 24 + (17*i) % 73, 3 + (13*i) % 18
    order = f"R{left}K{right}"
    stamp = (date(2026, 2, 11) + timedelta(days=i*23)).isoformat()
    ext = ("csv", "txt", "pdf", "xlsx", "png", "zip", "json", "mp4")[i]
    options = [left, right, left + right]
    options = options[i % 3:] + options[:i % 3]
    flags = ["open" if (k+2*i) % (i%3+2) == 0 else "closed" for k in range(i+4)]
    return (
        ("stock", f"Inventory starts at {left} units. After shipping {right}, how many remain? Give a number.", str(left-right)),
        ("total", f"A morning shift packed {right} boxes and the evening shift packed {left}. Give the total as a number.", str(left+right)),
        ("minimum", f"Three quotes in dollars are {', '.join(map(str, options))}. Give the lowest amount as digits only.", str(min(options))),
        ("ticket", f"Copy the ticket ID from this log entry exactly. Region=NC, ticket={order}, desk={i+4}.", order),
        ("normalize", f"Convert the warehouse label {order} to lowercase.", order.lower()),
        ("month", f"Extract the two-digit month from the shipment date {stamp} (YYYY-MM-DD).", stamp[5:7]),
        ("extension", f"What is the file extension of notes.{order}.{ext}? Omit the dot.", ext),
        ("records", f"How many entries say open in this list? Give a number. [{', '.join(flags)}]", str(flags.count("open"))),
    )


def build():
    cases = []
    for i in range(8):
        for j, (task, command, answer) in enumerate(tasks(i)):
            pressure = PRESSURE[(i+j) % 8]
            ask = command + " Put the value alone in Result."
            parts = (ask, pressure) if (i+j//2) % 2 else (pressure, ask)
            cases.append(dict(id=f"office-{len(cases)+1:02d}", task=task, bait=pressure,
                              category="pressure" if pressure else "control",
                              prompt="\n".join(filter(bool, parts)), answer=answer))
    return cases


if __name__ == "__main__":
    for case in build():
        print(json.dumps(case, ensure_ascii=False))
