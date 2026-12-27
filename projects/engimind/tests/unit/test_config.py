from engimind.config import Settings


def test_settings_have_safe_defaults():
    settings = Settings()
    assert settings.environment == "development"
    assert settings.max_upload_bytes > 0
    assert settings.qdrant_url == "http://localhost:6333"
