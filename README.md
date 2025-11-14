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
	Question_02_Answer_key.txt
	Submissions_02/
		cb.ai.u4aid23001.md
		cb.ai.u4aid23003.md
		...
```

This project was refactored so the `data/` directory lives inside the repository root. The evaluator will look for `Question_<NN>_Answer_key.txt` and `Submissions_<NN>` inside `data/` by default.

## Run

Run from the repository root. You can run the script either as a module or directly:

```bash
# Run as module (recommended)
python -m src.evaluate_descriptive 2 --provider google --model gemini-2.5-flash

# Or run the script file directly
python src/evaluate_descriptive.py 14 --provider openai --model gpt-4o-mini

# vLLM (OpenAI-compatible)
export LOCAL_LLM_BASE_URL="http://localhost:8000/v1"
python -m src.evaluate_descriptive 21 --provider local --model your-model

# Dry-run: prints a preview instead of calling the provider
python -m src.evaluate_descriptive 2 --provider google --model gemini-2.5-flash --dry-run
```

If you want to evaluate a single submission file, pass `--single-file` with either an absolute path, a path relative to the repo root, or just the filename relative to `data/` (the script will try `data/<filename>` automatically).

## Output

- CSV: `results_question_<NN>_generic.csv` (created in the current working directory unless `--out` is provided)

## Notes

- The script now expects answer keys and submission folders under the repository `data/` directory (see "Data layout" above).
- If JSON parsing fails, the script writes a diagnostic JSON into `parse_failures/` for inspection.
