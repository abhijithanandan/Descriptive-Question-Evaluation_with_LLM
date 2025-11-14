"""Compatibility facade for the descriptive evaluator.

This module keeps the public import surface stable for the rest of the
descriptive evaluator code. Implementation is delegated to modules under
`core` and `providers` for better modularity and testability.
"""

from __future__ import annotations

from core.manager import LLMClient as _LLMClient
from core.config import ProviderConfig

# Stable re-exports
LLMClient = _LLMClient

__all__ = ["LLMClient", "ProviderConfig"]
