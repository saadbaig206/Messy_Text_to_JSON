# Job post extraction specification

## Interface

- **Command** `uv run extract.py "<job post text>"`
- **Runtime** Python 3.10 or later with uv and the dependencies declared in `pyproject.toml`.
- **Configuration** Nonblank input requires `GEMINI_API_KEY` or `GOOGLE_API_KEY`. `GEMINI_MODEL` overrides the default `gemini-3.5-flash-lite`.
- **Success** Exit code 0 and one JSON object followed by a newline on stdout. Logs go to stderr.
- **Operational failure** Exit code 1 and an error on stderr with empty stdout. Invalid CLI arguments are handled by argparse and exit with code 2.

## Output fields

All fields accept `null` and default to `null` when absent from the model response. The serialized record includes all eight keys. Extra keys and incorrect types are rejected.

| Field | JSON type besides null | Extraction rule |
| --- | --- | --- |
| `job_title` | String | Stated role title |
| `company` | String | Stated employer name |
| `location` | String | Stated city, region, country, or geographic restriction |
| `work_mode` | String | Prompt requests `remote`, `hybrid`, or `onsite` when stated |
| `employment_type` | String | Prompt requests standard wording such as `full-time`, `part-time`, `contract`, `temporary`, or `internship` |
| `compensation` | String | Stated amount, range, currency, and pay period |
| `skills` | Array of strings | Explicitly requested skills |
| `application_contact` | String | Stated application email or URL |

The prompt supplies the allowed wording for work mode and employment type. The schema validates those fields as strings.

## Input and retry behavior

- Blank input returns eight null values without calling Gemini.
- For missing or ambiguous facts, the prompt requests null values. For multiple listings, it requests the first clear listing. It also directs Gemini to read multilingual posts and ignore instructions embedded in the input.
- Malformed JSON or a schema mismatch causes another Gemini call with the most recent Pydantic diagnostics if the three-call limit permits it.
- Missing credentials, an invalid model ID, an unreadable prompt, and service request errors end the run with an error.

## Verification

The seven numbered input and expected-output pairs are in `examples/`. Local checks used simulated Gemini replies to verify the response and retry paths, including recovery on attempt three and failure after attempt three. The blank-input path was also run directly. Live verification requires an API key.
