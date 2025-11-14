from __future__ import annotations
from pydantic import BaseModel, Field
from typing import List


# Example Pydantic models for Structured Outputs (from OpenAI docs)
class Step(BaseModel):
    explanation: str
    output: str


class MathReasoning(BaseModel):
    steps: List[Step]
    final_answer: str


# Standard schema for descriptive evaluation used across evaluators
class DescriptiveEvaluation(BaseModel):
    """Schema for descriptive question evaluation results.

    - score: numeric score between 0 and 14 (inclusive)
    - breakdown: concise explanation string
    """

    score: float = Field(
        ...,
        ge=0.0,
        le=14.0,
        description="Awarded score for the submission (0-14).",
    )
    breakdown: str = Field(
        ...,
        min_length=1,
        description="Concise explanation of how the score was determined.",
    )
