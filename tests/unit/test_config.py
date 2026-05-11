# tests/unit/test_config.py
import pytest
from src.config.settings import Settings, get_settings


def test_settings_default_values():
    settings = Settings()
    assert settings.app_host == "0.0.0.0"
    assert settings.app_port == 8000
    assert settings.debug == False


def test_settings_from_env(monkeypatch):
    monkeypatch.setenv("LLM_MODEL_NAME", "gpt-4o")
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    monkeypatch.setenv("LLM_BASE_URL", "https://api.test.com/v1")

    settings = Settings()
    assert settings.llm_model_name == "gpt-4o"
    assert settings.llm_api_key == "test-key"
    assert settings.llm_base_url == "https://api.test.com/v1"


def test_get_settings_cached():
    settings1 = get_settings()
    settings2 = get_settings()
    assert settings1 is settings2


def test_settings_database_url():
    settings = Settings()
    assert "sqlite" in settings.database_url


def test_settings_embedding_config():
    settings = Settings()
    assert settings.embedding_model_name == "all-MiniLM-L6-v2"
    assert settings.embedding_device == "cpu"
