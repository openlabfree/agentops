from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app

DATABASE_URL = os.environ.get("DATABASE_URL")
requires_db = pytest.mark.skipif(
    not DATABASE_URL,
    reason="DATABASE_URL not set; integration tests require PostgreSQL",
)

TEST_SECRET = "test-admin-secret"
TEST_ISSUER = "sweet-flower-dev"
TEST_AUDIENCE = "sweet-flower-api"


@pytest.fixture(autouse=True)
def configure_auth(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "auth_dev_jwt_secret", TEST_SECRET)
    monkeypatch.setattr(settings, "auth_mcp_issuer", TEST_ISSUER)
    monkeypatch.setattr(settings, "auth_mcp_audience", TEST_AUDIENCE)
    monkeypatch.setattr(settings, "auth_mcp_jwks_url", None)
    monkeypatch.setattr(settings, "environment", "development")


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def make_token(*roles: str, subject: str = "test-user") -> str:
    payload = {
        "sub": subject,
        "email": f"{subject}@example.com",
        "roles": list(roles),
        "iss": TEST_ISSUER,
        "aud": TEST_AUDIENCE,
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
    }
    return jwt.encode(payload, TEST_SECRET, algorithm="HS256")


def auth_header(*roles: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {make_token(*roles)}"}


def test_admin_products_require_auth(client: TestClient) -> None:
    response = client.get("/api/v1/admin/products")
    assert response.status_code == 401
    assert response.json()["detail"]["code"] == "UNAUTHORIZED"


def test_admin_products_forbidden_for_viewer_delete(client: TestClient) -> None:
    response = client.delete(
        "/api/v1/admin/products/30000001-0000-4000-8000-000000000001",
        headers=auth_header("viewer"),
    )
    assert response.status_code == 403
    assert response.json()["detail"]["code"] == "FORBIDDEN"


@requires_db
def test_admin_list_products(client: TestClient) -> None:
    response = client.get("/api/v1/admin/products", headers=auth_header("viewer"))
    assert response.status_code == 200
    assert len(response.json()["items"]) >= 9


@requires_db
def test_admin_create_and_patch_product(client: TestClient) -> None:
    categories = client.get("/api/v1/product-categories").json()["items"]
    category_id = categories[0]["id"]
    existing = client.get("/api/v1/products").json()["items"][0]
    image_id = existing["image"]["id"]

    create_response = client.post(
        "/api/v1/admin/products",
        headers=auth_header("editor"),
        json={
            "categoryId": category_id,
            "name": "Workshop Test Rose",
            "priceAmount": 42.5,
            "unitLabel": "Bunch",
            "imageId": image_id,
            "displayOrder": 99,
        },
    )
    assert create_response.status_code == 201, create_response.text
    product = create_response.json()
    assert product["name"] == "Workshop Test Rose"
    product_id = product["id"]

    patch_response = client.patch(
        f"/api/v1/admin/products/{product_id}",
        headers=auth_header("editor"),
        json={"priceAmount": 45.0},
    )
    assert patch_response.status_code == 200
    assert patch_response.json()["price"]["amount"] == 45.0

    delete_forbidden = client.delete(
        f"/api/v1/admin/products/{product_id}",
        headers=auth_header("editor"),
    )
    assert delete_forbidden.status_code == 403

    delete_response = client.delete(
        f"/api/v1/admin/products/{product_id}",
        headers=auth_header("admin"),
    )
    assert delete_response.status_code == 204


@requires_db
def test_admin_create_media_asset(client: TestClient) -> None:
    response = client.post(
        "/api/v1/admin/media-assets",
        headers=auth_header("editor"),
        json={
            "url": "https://res.cloudinary.com/demo/image/upload/sample.jpg",
            "altText": "Workshop sample image",
        },
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["altText"] == "Workshop sample image"
    assert body["url"].startswith("https://")


def test_admin_rejects_figma_media_url(client: TestClient) -> None:
    response = client.post(
        "/api/v1/admin/media-assets",
        headers=auth_header("editor"),
        json={
            "url": "https://www.figma.com/api/mcp/asset/abc",
            "altText": "Blocked",
        },
    )
    assert response.status_code == 400
