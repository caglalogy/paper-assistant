import os
import time
from dotenv import load_dotenv
from openai import OpenAI

import hashlib
import json
from pathlib import Path

CACHE_DIR = Path(".cache")
CACHE_DIR.mkdir(exist_ok=True)

import random
from openai import (APIConnectionError, APITimeoutError,
                    InternalServerError, RateLimitError)

RETRYABLE = (RateLimitError, APIConnectionError,
             APITimeoutError, InternalServerError)


load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
    max_retries=0,
)


def call_model(model, prompt, temperature=0, max_tries=5, trial=0):
    key_text = json.dumps([model, prompt, temperature, trial])
    key = hashlib.sha256(key_text.encode()).hexdigest()
    cache_file = CACHE_DIR / f"{key}.json"

    if cache_file.exists():
        result = json.loads(cache_file.read_text(encoding="utf-8"))
        result["cached"] = True
        return result

    for attempt in range(1, max_tries + 1):
        try:
            start = time.time()
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
            )
            seconds = time.time() - start
            break
        except RETRYABLE as error:
            if attempt == max_tries:
                raise
            wait = random.uniform(0, min(60, 2 ** attempt))
            print(f"attempt {attempt} failed ({type(error).__name__}), "
                  f"waiting {wait:.1f}s")
            time.sleep(wait)

    result = {
        "text": response.choices[0].message.content,
        "finish_reason": response.choices[0].finish_reason,
        "input_tokens": response.usage.prompt_tokens,
        "output_tokens": response.usage.completion_tokens,
        "seconds": round(seconds, 2),
        "attempts": attempt,
        "cached": False,
    }
    cache_file.write_text(json.dumps(result, ensure_ascii=False),
                          encoding="utf-8")
    return result