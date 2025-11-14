import os
import pytest

try:
    from ..core.manager import ProviderFactory
    from ..core.config import ProviderConfig
except Exception:
    from core.manager import ProviderFactory
    from core.config import ProviderConfig


def test_provider_factory_unknown():
    cfg = ProviderConfig(provider="unknown", model="m")
    with pytest.raises(ValueError):
        ProviderFactory.create(cfg)


def test_provider_factory_missing_env():
    cfg = ProviderConfig(provider="huggingface", model="gpt-like")
    old = os.environ.pop("HF_API_KEY", None)
    try:
        with pytest.raises(RuntimeError):
            ProviderFactory.create(cfg)
    finally:
        if old is not None:
            os.environ["HF_API_KEY"] = old
