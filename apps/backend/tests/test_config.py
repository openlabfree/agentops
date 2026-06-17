from app.config import settings


def test_cors_origin_list_parses_comma_separated() -> None:
    original = settings.cors_origins
    settings.cors_origins = "http://localhost:3000, http://localhost:3001"
    assert settings.cors_origin_list == ["http://localhost:3000", "http://localhost:3001"]
    settings.cors_origins = original
