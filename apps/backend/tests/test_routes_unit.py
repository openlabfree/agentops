from __future__ import annotations

from unittest.mock import patch
from uuid import UUID

from fastapi.testclient import TestClient

from app.main import app
from app.schemas.api import (
    Business,
    HealthResponse,
    NavigationItemList,
    PageSummary,
    PageSummaryList,
    ProductList,
    Promotion,
    SiteLayout,
)
from app.services.catalog import NotFoundError


def test_site_layout_not_found() -> None:
    client = TestClient(app)
    with patch("app.api.routes.public.SiteService") as svc:
        svc.return_value.get_site_layout.side_effect = NotFoundError("missing")
        response = client.get("/api/v1/site-layout")
    assert response.status_code == 404
    assert response.json()["code"] == "NOT_FOUND"


def test_list_pages() -> None:
    client = TestClient(app)
    page = PageSummary(
        id=UUID("a0000001-0000-4000-8000-000000000001"),
        page_key="home",
        route="/",
        title="Home",
    )
    with patch("app.api.routes.public.PageService") as svc:
        svc.return_value.list_pages.return_value = PageSummaryList(items=[page])
        response = client.get("/api/v1/pages")
    assert response.status_code == 200
    assert response.json()["items"][0]["pageKey"] == "home"


def test_promotion_not_found() -> None:
    client = TestClient(app)
    with patch("app.api.routes.public.ContentService") as svc:
        svc.return_value.get_active_promotion.side_effect = NotFoundError("none")
        response = client.get("/api/v1/promotions/active")
    assert response.status_code == 404


def test_list_products_route() -> None:
    client = TestClient(app)
    with patch("app.api.routes.public.CatalogService") as svc:
        svc.return_value.list_products.return_value = ProductList(items=[])
        response = client.get("/api/v1/products")
    assert response.status_code == 200
    assert response.json()["items"] == []


def test_navigation_items_route() -> None:
    client = TestClient(app)
    with patch("app.api.routes.public.SiteService") as svc:
        svc.return_value.list_navigation_items.return_value = NavigationItemList(items=[])
        response = client.get("/api/v1/navigation-items")
    assert response.status_code == 200


def test_services_bad_request() -> None:
    from app.services.catalog import BadRequestError

    client = TestClient(app)
    with patch("app.api.routes.public.ServiceCatalogService") as svc:
        svc.return_value.list_services.side_effect = BadRequestError("bad pageKey")
        response = client.get("/api/v1/services?pageKey=invalid")
    assert response.status_code == 400
    assert response.json()["code"] == "BAD_REQUEST"
