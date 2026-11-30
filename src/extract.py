import json
from schema import PaperRecord
import os
from dotenv import load_dotenv
from openai import OpenAI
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

load_dotenv()
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)

response = client.chat.completions.create(
    model="nvidia/nemotron-3.5-super-vl:free",
    messages=[{"role": "user", "content": prompt}],
    temperature=0,
)

raw = response.choices[0].message.content

print("--- RAW OUTPUT ---")
print(raw)
print("--- END ---")
print("finish_reason:", response.choices[0].finish_reason)
print("usage:", response.usage.prompt_tokens, "in,",
      response.usage.completion_tokens, "out")


try:
    record = PaperRecord.model_validate_json(raw)
    print("VALID")
    print("paper_type:", record.paper_type)
    print("methods:", [m.method for m in record.top_methods])
except ValidationError as error:
    print("INVALID")
    print(error)