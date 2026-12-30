"""Count normalized prompt bytes, without chat wrappers or special tokens."""
from pathlib import Path
from urllib.request import urlopen
import hashlib
import os
from . import RULES

URL = ("https://huggingface.co/mlx-community/Qwen3-0.6B-4bit/resolve/"
       "73e3e38d981303bc594367cd910ea6eb48349da8/tokenizer.json")
DIGEST = "aeb13307a71acd8fe81861d94ad54ab689df773318809eed3cbe794b4492dae4"


def verify_bytes(data):
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Qwen vocabulary digest mismatch")
    return data


def vocabulary():
    custom = os.getenv("XP_TOKENIZER_FILE")
    if custom:
        return verify_bytes(Path(custom).read_bytes())
    cache = Path(os.getenv("XDG_CACHE_HOME",Path.home()/".cache"))/"executor-protocol"
    path = cache/(DIGEST+".json")
    if path.exists():
        return verify_bytes(path.read_bytes())
    with urlopen(URL,timeout=60) as response:
        data = verify_bytes(response.read(20_000_000))
    cache.mkdir(parents=True,exist_ok=True)
    path.write_bytes(data)
    return data


def counts():
    import tiktoken
    from tokenizers import Tokenizer
    qwen = Tokenizer.from_str(vocabulary().decode("utf-8"))
    encoders = {k:tiktoken.get_encoding(k) for k in ("cl100k_base","o200k_base")}
    return {name:{**{key:len(enc.encode(s)) for key,enc in encoders.items()},
                  "Qwen3":len(qwen.encode(s,add_special_tokens=False).ids)}
            for name,s in sorted(RULES.items())}


def table(results):
    keys=list(next(iter(results.values())))
    return "\n".join(["| Variant | "+" | ".join(keys)+" |","|---|"+"---:|"*len(keys)]+
                     [f"| {name} | "+" | ".join(str(row[k]) for k in keys)+" |"
                      for name,row in results.items()])
