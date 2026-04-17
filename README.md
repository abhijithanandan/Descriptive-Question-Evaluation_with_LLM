# Generic Descriptive Evaluation (LLM-Agnostic)

Provider-agnostic evaluator for descriptive questions. Works with OpenAI, Anthropic, Google Gemini, HuggingFace Inference API, and local OpenAI-compatible servers (e.g., vLLM).

## Install

```bash
pip install -e .
```

## Env Vars

- OPENAI_API_KEY, optional OPENAI_BASE_URL
- ANTHROPIC_API_KEY
- GEMINI_API_KEY
- HF_API_KEY
- LOCAL_LLM_BASE_URL (for provider=local), optional LOCAL_LLM_API_KEY

## Data layout

Place the answer keys and submissions under the repository `data/` directory. Example structure:

```
data/
	config.json
	Question_14_Answer_key.txt
	Submissions_14/
		student_001.md
		student_002.md
		...
```

The evaluator will look for `Question_<NN>_Answer_key.txt` and `Submissions_<NN>` inside `data/` by default. Student roll numbers are auto-detected from the submission filenames — no hardcoded batch lists.

### config.json

A `config.json` file in the `data/` directory defines per-question settings:

```json
{
  "questions": {
    "14": { "max_marks": 13 },
    "15": { "max_marks": 13 },
    "16": { "max_marks": 13 }
  }
}
```

- `max_marks`: Total marks for the question. Used in the LLM prompt and for schema validation.

## Run

Run from the repository root:

```bash
# Set PYTHONPATH so src/ modules are found
export PYTHONPATH="$PWD/src:$PYTHONPATH"

# Google Gemini
python src/evaluate_descriptive.py 14 --provider google --model gemini-2.5-flash

# OpenAI
python src/evaluate_descriptive.py 14 --provider openai --model gpt-5.4-mini
python src/evaluate_descriptive.py 14 --provider openai --model gpt-5.4

# vLLM (OpenAI-compatible)
export LOCAL_LLM_BASE_URL="http://localhost:8000/v1"
python src/evaluate_descriptive.py 14 --provider local --model your-model

# Dry-run: prints a preview instead of calling the provider
python src/evaluate_descriptive.py 14 --provider google --model gemini-2.5-flash --dry-run
```

If you want to evaluate a single submission file, pass `--single-file` with either an absolute path, a path relative to the repo root, or just the filename relative to `data/` (the script will try `data/<filename>` automatically).

## Output

- CSV: `results_question_<NN>_generic.csv` (created in the current working directory unless `--out` is provided)

## Notes

- Answer keys, submissions, and `config.json` go under the repository `data/` directory (see "Data layout" above).
- Roll numbers are auto-detected from submission filenames; max marks are read from `config.json`.
- If JSON parsing fails, the script writes a diagnostic JSON into `parse_failures/` for inspection.
