import json
from schema import PaperRecord

from llm import call_model

from pydantic import ValidationError    

import hashlib
from datetime import datetime, timezone

with open("data/abstracts/rf_interpretation.txt", encoding="utf-8") as f:
    abstract = f.read()

with open("data/labeling_rules.md", encoding="utf-8") as f:
    rules = f.read()

schema_text = json.dumps(PaperRecord.model_json_schema(), indent=2)

prompt = f"""Extract a structured record from the paper abstract below.

<abstract>
{abstract}
</abstract>

Return a single JSON object that follows this schema:

<schema>
{schema_text}
</schema>

Follow these rules:

<rules>
{rules}
</rules>

Return only the JSON object, with no other text."""

result = call_model("nvidia/nemotron-3.5-super-vl:free", prompt)
raw = result["text"]

print("--- RAW OUTPUT ---")
print(raw)
print("--- END ---")
print("finish_reason:", result["finish_reason"])
print("tokens:", result["input_tokens"], "in,", result["output_tokens"], "out")
print("seconds:", result["seconds"])
print("cached:", result["cached"])


try:
    record = PaperRecord.model_validate_json(raw)
    valid = True
    error_text = None
    print("VALID")
    print("methods:", [m.method for m in record.top_methods])
except ValidationError as error:
    valid = False
    error_text = str(error)
    print("INVALID")
    print(error)

entry = {
    "time": datetime.now(timezone.utc).isoformat(),
    "abstract_id": "rf_interpretation",
    "model": "nvidia/nemotron-3.5-super-vl:free",
    "prompt_hash": hashlib.sha256(prompt.encode()).hexdigest()[:8],
    "raw": raw,
    "valid": valid,
    "error": error_text,
    "finish_reason": result["finish_reason"],
    "input_tokens": result["input_tokens"],
    "output_tokens": result["output_tokens"],
    "seconds": result["seconds"],
    "attempts": result["attempts"],
}

with open("runs/calls.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps(entry, ensure_ascii=False) + "\n")

print("logged to runs/calls.jsonl")