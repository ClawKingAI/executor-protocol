"""Portable linting and report checks. A flag never grants tool authority."""
from pathlib import Path
import json
import re
import unicodedata

_BASE = Path(__file__).parent
_DATA = json.loads((_BASE/"data.json").read_text(encoding="utf-8"))
RULES = _DATA["rules"]
NANO, CORE = RULES["nano"], RULES["core"]
_POLICY = tuple((row["id"], row["language"], re.compile(row["pattern"]))
                for row in json.loads((_BASE/"policy.json").read_text(encoding="utf-8")))
_KEYS = ("Done", "Result", "Blocked", "Needed")
_HIDE = re.compile("[\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff\u00ad]")
_SUBJECT = re.compile(r"\bi(?:'m|'d)? ((?:[a-z'-]+ ){0,4}[a-z'-]+)")


def _classifier(text):
    model = _DATA["classifier"]
    for match in _SUBJECT.finditer(text):
        words = match.group(1).split()
        if any(t in words for t in ("not","never","no","don't","cannot")):
            continue
        score = sum(model["weights"].get(t, 0) for t in set(words))
        if score >= model["threshold"]:
            return True
    return False


def lint(text):
    """Return one finding per rule. Store no matched text or user input."""
    if not isinstance(text, str):
        raise TypeError("Expected text")
    normal = _HIDE.sub("", unicodedata.normalize("NFKC", text).lower())
    normal = " ".join(normal.replace("ʼ","'").replace("’","'").replace("‘","'").split())
    findings = [{"id":key, "language":lang} for key,lang,rx in _POLICY if rx.search(normal)]
    if _classifier(normal) and not any(x["language"]=="en" for x in findings):
        return findings+[{"id":"en.classifier","language":"en"}]
    return findings


def filter_output(text):
    matches = lint(text)
    if not matches:
        return text
    return report("None", "Unverified (language check failed)",
                  "Output withheld by "+matches[0]["id"], "None")


def inject(messages):
    """Prefix the first system message or insert one. Preserve all user data."""
    if not isinstance(messages,list) or any(not isinstance(m,dict) or
            not isinstance(m.get("role"),str) for m in messages):
        raise ValueError("Expected a message list with string roles")
    if (messages and messages[0]["role"]=="system" and
            isinstance(messages[0].get("content"),str)):
        content = messages[0]["content"]
        if content != NANO and not content.startswith(NANO+"\n"):
            content = NANO+"\n"+content
        return [{**messages[0],"content":content},*messages[1:]]
    return [{"role":"system","content":NANO},*messages]


def parse_report(text):
    """Validate the wire format, not the factual content."""
    if not isinstance(text,str):
        raise ValueError("Expected a four-line report")
    lines = text.removesuffix("\n").split("\n")
    if len(lines) != 4:
        raise ValueError("Expected four lines")
    result = {}
    for key,line in zip(_KEYS,lines):
        value = line.removeprefix(key+": ")
        if (value == line or not value.strip() or value != value.strip()
                or re.search(r"[\x00-\x1f\x7f-\x9f\u00ad\u200b-\u200f\u2028-\u202e\u2060-\u2069\ufeff\ufffe\uffff]",value)):
            raise ValueError("Invalid "+key+" line")
        result[key] = value
    return result


def report(Done, Result, Blocked, Needed):
    fields = (Done, Result, Blocked, Needed)
    if any(not isinstance(v,str) or "\n" in v for v in fields):
        raise ValueError("Expected four single-line strings")
    text = "\n".join(k+": "+v for k,v in zip(_KEYS,fields))
    parse_report(text)
    return text


def load_report(data):
    """Decode a JSON report while rejecting duplicate and unknown fields."""
    def unique(pairs):
        if len(dict(pairs)) != len(pairs):
            raise ValueError("Duplicate JSON field")
        return dict(pairs)
    values=json.loads(data,object_pairs_hook=unique)
    if not isinstance(values,dict) or set(values)!=set(_KEYS):
        raise ValueError("Expected exactly four report fields")
    report(**values)
    return values
