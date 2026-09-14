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


def make_evaluation_schema(max_marks: float = 13.0) -> type[BaseModel]:
    """Create a DescriptiveEvaluation schema with the correct score bounds."""

    class DescriptiveEvaluation(BaseModel):
        """Schema for descriptive question evaluation results."""

        score: float = Field(
            ...,
            ge=0.0,
            le=max_marks,
            description=f"Awarded score for the submission (0-{int(max_marks) if max_marks == int(max_marks) else max_marks}).",
        )
        breakdown: str = Field(
            ...,
            min_length=1,
            description="Concise explanation of how the score was determined.",
        )

    return DescriptiveEvaluation


# Default schema for backward compatibility
DescriptiveEvaluation = make_evaluation_schema(14.0)
