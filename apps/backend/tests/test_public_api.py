import os

import pytest
from fastapi.testclient import TestClient

from app.main import app

DATABASE_URL = os.environ.get("DATABASE_URL")
requires_db = pytest.mark.skipif(
    not DATABASE_URL,
    reason="DATABASE_URL not set; integration tests require PostgreSQL",
)


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def test_health(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@requires_db
def test_site_layout(client: TestClient) -> None:
    response = client.get("/api/v1/site-layout")
    assert response.status_code == 200
    body = response.json()
    assert "business" in body
    assert "navigation" in body
    assert "footer" in body
    assert len(body["navigation"]) >= 3


@requires_db
def test_home_page(client: TestClient) -> None:
    response = client.get("/api/v1/home")
    assert response.status_code == 200
    body = response.json()
    assert body["page"]["pageKey"] == "home"
    assert len(body["services"]) == 3


@requires_db
def test_gallery_products(client: TestClient) -> None:
    response = client.get("/api/v1/gallery")
    assert response.status_code == 200
    body = response.json()
    assert body["page"]["pageKey"] == "gallery"
    assert isinstance(body["products"], list)
    assert len(body["products"]) == 9


@requires_db
def test_list_products(client: TestClient) -> None:
    response = client.get("/api/v1/products")
    assert response.status_code == 200
    assert len(response.json()["items"]) == 9


@requires_db
def test_active_promotion(client: TestClient) -> None:
    response = client.get("/api/v1/promotions/active")
    assert response.status_code == 200
    assert response.json()["placement"] == "home_hero"


def test_unknown_page_returns_404(client: TestClient) -> None:
    response = client.get("/api/v1/pages/unknown")
    assert response.status_code == 404
