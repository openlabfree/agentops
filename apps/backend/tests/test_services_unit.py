from __future__ import annotations

from unittest.mock import MagicMock, patch
from uuid import UUID

import pytest

from app.services.catalog import (
    BadRequestError,
    CatalogService,
    ContentService,
    NotFoundError,
    PageService,
    ServiceCatalogService,
    SiteService,
)


def test_site_service_raises_when_business_missing() -> None:
    db = MagicMock()
    with patch("app.services.catalog.BusinessRepository") as repo_cls:
        repo_cls.return_value.get_primary.return_value = None
        with pytest.raises(NotFoundError):
            SiteService(db).get_site_layout()


def test_catalog_service_product_not_found() -> None:
    db = MagicMock()
    with patch("app.services.catalog.CatalogRepository") as repo_cls:
        repo_cls.return_value.get_product.return_value = None
        with pytest.raises(NotFoundError):
            CatalogService(db).get_product(UUID("30000001-0000-4000-8000-000000000099"))


def test_service_catalog_invalid_page_key() -> None:
    db = MagicMock()
    with pytest.raises(BadRequestError):
        ServiceCatalogService(db).list_services(page_key="invalid")  # type: ignore[arg-type]


def test_content_service_no_promotion() -> None:
    db = MagicMock()
    with patch("app.services.catalog.ContentRepository") as repo_cls:
        repo_cls.return_value.get_active_home_promotion.return_value = None
        with pytest.raises(NotFoundError):
            ContentService(db).get_active_promotion()


def test_page_service_unknown_page() -> None:
    db = MagicMock()
    with patch("app.services.catalog.PageRepository") as repo_cls:
        repo_cls.return_value.get_by_page_key.return_value = None
        with pytest.raises(NotFoundError):
            PageService(db).get_page_payload("home")
