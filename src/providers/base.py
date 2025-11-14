from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class BaseProvider(ABC):
    """Abstract provider interface for descriptive evaluator."""

    cfg: Any

    @classmethod
    @abstractmethod
    def from_env(cls, cfg: Any) -> "BaseProvider":
        raise NotImplementedError()

    @abstractmethod
    def generate(
        self,
        system_prompt: str,
        user_content: str,
        response_format: Optional[Dict] = None,
    ) -> Any:
        raise NotImplementedError()

    def generate_json(
        self, system_prompt: str, user_content: str, schema: Optional[Any] = None
    ) -> Any:
        return self.generate(
            system_prompt,
            user_content,
            response_format=(schema or {"type": "json_object"}),
        )
