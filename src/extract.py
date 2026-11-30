import json
from schema import PaperRecord

from llm import call_model

from pydantic import ValidationError    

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

try:
    record = PaperRecord.model_validate_json(raw)
    print("VALID")
    print("paper_type:", record.paper_type)
    print("methods:", [m.method for m in record.top_methods])
except ValidationError as error:
    print("INVALID")
    print(error)