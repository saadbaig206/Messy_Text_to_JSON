# Design decisions

| Decision | Rationale |
| --- | --- |
| Extract one job post per invocation | Job posts naturally contain a mix of present and missing information. A one-record result gives callers a consistent object to parse. |
| Make all eight fields nullable | A post may omit details such as its employer, pay, or application contact. JSON `null` records that the value is unavailable. |
| Keep compensation as text | A string preserves the stated currency, range, and pay period, including values such as `PKR 180k–220k/month`. |
| Keep the extraction prompt in `prompts/extract.txt` | Extraction rules can be reviewed and edited independently of the request and retry code. |
| Place the source in a separate user message | The model receives explicit system instructions to treat the job post as data. This is a prompt-level mitigation for instructions embedded in a post. |
| Send the Pydantic schema to Gemini and validate locally | Gemini uses the schema to shape the response. Local validation rejects malformed JSON, incorrect types, and extra keys before callers receive a record. |
| Retry invalid output up to three total calls | The latest validation diagnostics show Gemini what to correct. The cap bounds repeated requests when output stays invalid. |
| Reserve stdout for the record | Scripts can parse stdout directly while people can inspect attempt logs and errors on stderr. |
| Resolve credentials from the environment and ignore `.env` | Each user can configure their own API key locally. The repository includes only the empty `.env.example` template. |

Schema validation verifies the structure and types of the response. Evaluating whether every extracted fact is present in the original text requires checking the output against that text.
