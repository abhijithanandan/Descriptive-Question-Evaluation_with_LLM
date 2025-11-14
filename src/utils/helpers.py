from __future__ import annotations
from typing import List


def generate_student_roll_numbers() -> List[str]:
    batch1 = [f"cb.ai.u4aid23{str(i).zfill(3)}" for i in range(1, 70)]
    batch2 = [f"cb.ai.u4aid23{str(i).zfill(3)}" for i in range(101, 168)]
    return sorted(batch1 + batch2)


def get_system_prompt(rubric: str) -> str:
    return (
        "You are an expert AI examiner for a university-level computer science course. "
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
        '  "score": <float, the total score out of 14, must be between 0 and 14>,\n'
        '  "breakdown": "<string, a detailed explanation for the score>"\n'
        "}\n\n"
        "Evaluate the following student's answer:\n"
    )
