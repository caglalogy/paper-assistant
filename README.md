# paper-assistant

A small evaluation harness for one LLM task: extracting a structured
record (paper type, task, proposed method, best-performing methods,
datasets, results, code availability) from a research paper abstract.
It sends each abstract to a model through OpenRouter, checks the reply
against a Pydantic schema, and logs every call.

## Architecture

![Harness architecture](docs/harness_architecture.png)

- `src/schema.py` defines the record as Pydantic models (`PaperRecord`,
  `TopMethod`, `Result`); its JSON schema is pasted into the prompt.
- `src/llm.py` provides `call_model`, which calls OpenRouter through the
  OpenAI client, retries on rate limits, timeouts, connection and server
  errors with random backoff, and caches every response in `.cache/`.
- `src/runner.py` builds the prompt from an abstract, the schema and the
  labeling rules, runs every abstract against every model in a thread
  pool, validates each reply against `PaperRecord`, and appends one line
  per call to `runs/calls.jsonl`.
- `data/` holds the input abstracts, the hand-written expected records
  and the labeling rules that go into the prompt.

## Project layout

```
.
├── data/
│   ├── abstracts/            input abstracts, one .txt file per paper
│   │   └── SOURCES.md        title, authors and link for each abstract
│   ├── expected/             hand-written expected records (JSON)
│   ├── labeling_rules.md     rules included in the prompt
│   └── labeling_examples.md  longer labeling guide, decision log, open questions
├── src/
│   ├── schema.py             Pydantic models for the record
│   ├── llm.py                call_model: OpenRouter client, retry, disk cache
│   ├── runner.py             runs all abstracts x models, validates, logs
│   ├── extract.py            earlier script that runs one abstract (rf_interpretation)
│   └── check_expected.py     checks that an expected record matches the schema
├── requirements.txt
└── .env.example
```

Generated at run time and not tracked in git: `.cache/` (cached model
responses) and `runs/` (call log).

## How to run it

Requires Python 3.10 or newer (developed on 3.12). Run all commands from
the repository root, because the scripts use paths relative to it.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then put your OpenRouter API key in .env
mkdir -p runs               # the runner appends to runs/calls.jsonl but does not create the folder
python src/runner.py
```

The runner prints one line per call (abstract, model, valid or INVALID,
seconds, cached or new) and the total time. Responses are cached by
model, prompt, temperature and trial number, so running it again with
nothing changed returns the cached results. To draw a fresh sample, pass
a different `trial` to `main()` in `src/runner.py`; there is no
command-line option for it yet.

The model list is `MODELS` in `src/runner.py`.

## What is not built yet

- No grader. Replies are only checked against the schema; nothing
  compares them to the expected records yet.
- No test set beyond three abstracts, and only one of them
  (`rf_interpretation`) has an expected record.
- One model so far (`nvidia/nemotron-3.5-super-vl:free`).

## Blog posts

1. [I asked an LLM the same question 40 times. It gave the same wrong answer 35 times.](https://caglasener.substack.com/p/i-asked-an-llm-the-same-question)
2. [Dear model, please return valid JSON. Amen.](https://caglasener.substack.com/p/dear-model-please-return-valid-json)

## License

MIT, see [LICENSE](LICENSE).
