import argparse
import json
import os
import re
import sys
from pathlib import Path
from urllib.request import Request, urlopen

from dotenv import load_dotenv
from pydantic import ValidationError

from schema import Extracted

# Resolve files next to this script so the command works from any directory.
ROOT = Path(__file__).resolve().parent
DEFAULT_MODEL = "gemini-3.5-flash-lite"
MAX_ATTEMPTS = 3


def ask(prompt, job_post, validation_error, api_key, model):
    """Send the job post to Gemini and return its reply as text."""
    # Keep the job post separate from the instructions in the prompt file.
    user_message = json.dumps({
        "job_post": job_post,
        "validation_error": validation_error,
    })
    body = {
        "systemInstruction": {"parts": [{"text": prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_message}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseJsonSchema": Extracted.model_json_schema(),
        },
    }

    # The request body is JSON and the API key goes in a header.
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    headers = {"Content-Type": "application/json", "x-goog-api-key": api_key}
    request = Request(url, data=json.dumps(body).encode("utf-8"), headers=headers)
    with urlopen(request, timeout=45) as response:
        result = json.load(response)

    # Gemini wraps the answer in a candidate. Join all visible text parts.
    candidates = result.get("candidates") or []
    if not candidates:
        return ""  # An empty reply will fail validation and trigger a retry.

    parts = candidates[0].get("content", {}).get("parts", [])
    answer = []
    for part in parts:
        if not part.get("thought"):
            answer.append(part.get("text", ""))
    return "".join(answer)


def extract(job_post, prompt, api_key, model):
    """Return a validated job record within three attempts."""
    validation_error = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        print(f"Gemini attempt {attempt}/{MAX_ATTEMPTS}", file=sys.stderr)
        reply = ask(prompt, job_post, validation_error, api_key, model)
        try:
            # Pydantic parses the JSON and checks its fields and value types.
            return Extracted.model_validate_json(reply)
        except ValidationError as error:
            # Send the reason for the failure back without echoing raw values.
            details = error.errors(
                include_url=False, include_context=False, include_input=False
            )
            validation_error = json.dumps(details)
            print(f"Validation failed: {validation_error}", file=sys.stderr)

    raise ValueError(f"Gemini returned invalid JSON or data after {MAX_ATTEMPTS} attempts.")


def main():
    parser = argparse.ArgumentParser(description="Extract JSON from one job post.")
    parser.add_argument("text", nargs="?", default="", help="Raw job post text")
    job_post = parser.parse_args().text

    # Blank input can be handled immediately, without credentials or an API call.
    if not job_post.strip():
        print("Empty input. Returning an empty record.", file=sys.stderr)
        print(Extracted().model_dump_json())
        return 0

    # Load local credentials. Existing environment variables take precedence.
    load_dotenv(ROOT / ".env")
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    model = os.getenv("GEMINI_MODEL") or DEFAULT_MODEL
    if not api_key:
        print("Set GEMINI_API_KEY in .env or in your environment.", file=sys.stderr)
        return 1

    # The model ID is inserted into the request URL, so check its format first.
    if not re.fullmatch(r"[a-zA-Z0-9._-]+", model):
        print(f"GEMINI_MODEL must be a model ID such as {DEFAULT_MODEL}.", file=sys.stderr)
        return 1

    try:
        prompt = (ROOT / "prompts" / "extract.txt").read_text(encoding="utf-8")
        record = extract(job_post, prompt, api_key, model)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    # stdout carries only JSON so another program can read it directly.
    print(record.model_dump_json())
    return 0


if __name__ == "__main__":
    # Use the return value from main as the process exit code.
    raise SystemExit(main())
