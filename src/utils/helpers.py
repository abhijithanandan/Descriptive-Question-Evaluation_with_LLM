from __future__ import annotations
import json
import os
from pathlib import Path
from typing import Any, Dict, List


def load_config(data_dir: str | Path) -> Dict[str, Any]:
    """Load config.json from the data directory."""
    config_path = Path(data_dir) / "config.json"
    if not config_path.exists():
        raise FileNotFoundError(
            f"Config file not found at '{config_path}'. "
            "Create a data/config.json with at least: "
            '{"questions": {"<NN>": {"max_marks": <int>}}}'
        )
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_question_config(data_dir: str | Path, question_number: str) -> Dict[str, Any]:
    """Return the config dict for a specific question number (e.g. '14')."""
    cfg = load_config(data_dir)
    q_key = str(int(question_number))  # normalize "02" -> "2", "14" -> "14"
    questions = cfg.get("questions", {})
    if q_key not in questions:
        raise KeyError(
            f"Question '{q_key}' not found in config.json. "
            f"Available: {list(questions.keys())}"
        )
    return questions[q_key]


def discover_roll_numbers(submissions_dir: str | Path) -> List[str]:
    """Auto-detect unique roll numbers from submission filenames in the given directory."""
    submissions_dir = Path(submissions_dir)
    if not submissions_dir.is_dir():
        return []
    roll_numbers = set()
    for f in submissions_dir.iterdir():
        if f.suffix.lower() == ".md":
            roll_numbers.add(f.stem.lower())
    return sorted(roll_numbers)


def get_system_prompt(rubric: str, max_marks: float) -> str:
    max_marks_int = int(max_marks) if max_marks == int(max_marks) else max_marks
    return (
        "You are an expert AI examiner for a university-level course. "
        "Your task is to evaluate a student's answer based on the provided rubric.\n\n"
        "Questions and Evaluation Rubric:\n"
        "---\n"
        f"{rubric}\n"
        "---\n\n"
        "Instructions:\n"
        "1. Carefully read the student's answer.\n"
        "2. Compare it against the rubric to determine the score.\n"
        "3. Provide a final score and a concise, point-by-point breakdown explaining how you arrived at the score. "
        "Mention what the student did well and where they missed points.\n"
        "4. Your response MUST be a single, valid JSON object. Do not include any other text, code blocks, or formatting outside of this JSON object.\n"
        "5. Be generous in giving marks, even if the answer is partially correct. Do not penalize minor mistakes or grammar.\n\n"
        "JSON Output Format:\n"
        "{\n"
        f'  "score": <float, the total score out of {max_marks_int}, must be between 0 and {max_marks_int}>,\n'
        '  "breakdown": "<string, a detailed explanation for the score>"\n'
        "}\n\n"
        "Evaluate the following student's answer:\n"
    )
