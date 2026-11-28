# Messy Text to JSON

Assignment 2 · Week 2 · Job-post extraction

## Setup and run
Install Python 3.10 , run:

```sh
uv sync
cp .env.example .env
```

Setup your gemini key in .env file.
The default model is `gemini-3.5-flash-lite`.
Set `GEMINI_MODEL` if your account uses a different compatible model.

```sh
uv run extract.py "Acme hiring a hybrid Backend Engineer in Karachi. Python and SQL required."
uv run extract.py "" > empty.json
```
standard output contains exactly one JSON object.

Each numbered pair in `examples/` contains an input and its expected JSON.

```sh
uv run extract.py "$(cat examples/01.txt)" > actual.json
```
SAMPLE OUTPUT:
![alt text](image.png)

FOLDER STRUCTURE:
![alt text](image-1.png)