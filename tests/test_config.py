import pytest
from pydantic import ValidationError
from backend.app.core.config import Settings

def test_settings_validation_missing_vars(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("LANGSMITH_API_KEY", raising=False)
    monkeypatch.delenv("QDRANT_URL", raising=False)
    
    with pytest.raises(ValidationError):
        Settings(_env_file=None)
