import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from pydantic import ValidationError

from llm import call_model
from schema import PaperRecord

import time
from concurrent.futures import ThreadPoolExecutor, as_completed

ABSTRACT_DIR = Path("data/abstracts")
RULES = Path("data/labeling_rules.md").read_text(encoding="utf-8")
SCHEMA_TEXT = json.dumps(PaperRecord.model_json_schema(), indent=2)
LOG_FILE = Path("runs/calls.jsonl")

MODELS = ["nvidia/nemotron-3.5-super-vl:free"]


def build_prompt(abstract):
    return f"""Extract a structured record from the paper abstract below.

<abstract>
{abstract}
</abstract>

Return a single JSON object that follows this schema:

<schema>
{SCHEMA_TEXT}
</schema>

Follow these rules:

<rules>
{RULES}
</rules>

Return only the JSON object, with no other text."""


def run_one(abstract_id, model, trial=0):
    abstract = (ABSTRACT_DIR / f"{abstract_id}.txt").read_text(encoding="utf-8")
    prompt = build_prompt(abstract)
    result = call_model(model, prompt, trial=trial)

    try:
        PaperRecord.model_validate_json(result["text"])
        valid, error_text = True, None
    except ValidationError as error:
        valid, error_text = False, str(error)

    entry = {
        "time": datetime.now(timezone.utc).isoformat(),
        "abstract_id": abstract_id,
        "model": model,
        "trial": trial,
        "prompt_hash": hashlib.sha256(prompt.encode()).hexdigest()[:8],
        "raw": result["text"],
        "valid": valid,
        "error": error_text,
        "finish_reason": result["finish_reason"],
        "input_tokens": result["input_tokens"],
        "output_tokens": result["output_tokens"],
        "seconds": result["seconds"],
        "attempts": result["attempts"],
        "cached": result["cached"],
    }
    return entry


def main(trial=0, workers=3):
    abstract_ids = sorted(p.stem for p in ABSTRACT_DIR.glob("*.txt"))
    jobs = [(a, m) for a in abstract_ids for m in MODELS]

    start = time.time()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(run_one, a, m, trial) for a, m in jobs]
        for future in as_completed(futures):
            entry = future.result()
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
            print(entry["abstract_id"], "|", entry["model"], "|",
                  "valid" if entry["valid"] else "INVALID", "|",
                  entry["seconds"], "s |",
                  "cached" if entry["cached"] else "new")
    print("total:", round(time.time() - start, 1), "s")

if __name__ == "__main__":
    main()