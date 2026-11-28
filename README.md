# Messy Text to JSON

Assignment 2 · Week 2 · Job-post extraction

This CLI extracts one job listing into eight nullable fields. Missing or
ambiguous values are represented by JSON `null`. Blank input returns an
all-null record immediately.

## Setup and run

Install Python 3.10 or later and [uv](https://docs.astral.sh/uv/). From the
repository root, run:

```sh
uv sync
cp .env.example .env
```

Set `GEMINI_API_KEY` in your local `.env` using a key from
[Google AI Studio](https://aistudio.google.com/apikey). An existing environment
variable takes precedence. The default model is `gemini-3.5-flash-lite`.
Set `GEMINI_MODEL` if your account uses a different compatible model.
The real `.env` is ignored by Git.

```sh
uv run extract.py "Acme hiring a hybrid Backend Engineer in Karachi. Python and SQL required."
uv run extract.py "" > empty.json
```

On success, standard output contains exactly one JSON object. Attempt and
validation logs go to standard error. An exhausted retry budget or request
failure exits with status 1.

## How it works

1. `extract.py` loads the system prompt from `prompts/extract.txt` and puts
   the source text in a separate user message.
2. The `ask()` wrapper sends the JSON schema from `schema.py` to Gemini's
   [GenerateContent API](https://ai.google.dev/api/generate-content).
3. `Extracted.model_validate_json()` checks the reply locally. Malformed JSON,
   incorrect field types, and unknown fields trigger a retry. The next request
   includes the validation diagnostics. There are at most three model calls.
4. The validated object is serialized to standard output. The schema checks
   structure and types. Factual extraction still depends on the model.

## Samples

Each numbered pair in `examples/` contains an input and its expected JSON.
Cases 01–05 cover ordinary posts. Case 06 is blank and case 07 includes an
embedded prompt-injection instruction. The saved JSON files are reference
outputs exercised in local tests with simulated Gemini responses. Only the
blank case was produced directly by the CLI without a simulated response.
To compare with your own live run:

```sh
uv run extract.py "$(cat examples/01.txt)" > actual.json
```

Submit the GitHub repository URL through Assignment 2 in Google Classroom.
If you use a private repository, give the TA access.
