from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy.orm import Session

from app.config import settings
from app.repositories.admin import (
    CatalogAdminRepository,
    ConflictError,
    ContentAdminRepository,
    MediaRepository,
    ServiceAdminRepository,
)
from app.repositories.catalog import BusinessRepository
from app.repositories.catalog import PageRepository, ServiceRepository
from app.schemas import admin as admin_schemas
from app.schemas import api as schemas
from app.services.audit import validate_media_url
from app.services.catalog import BadRequestError, NotFoundError
from app.utils import mappers
from app.utils.page_keys import PAGE_KEY_TO_ROUTE, VALID_PAGE_KEYS, PageKey


def _parse_datetime(value: str | None) -> datetime | None:
    if value is None:
        return None
    normalized = value.replace("Z", "+00:00")
    return datetime.fromisoformat(normalized)


class AdminCatalogService:
    def __init__(self, db: Session) -> None:
        self.repo = CatalogAdminRepository(db)
        self.media_repo = MediaRepository(db)

    def list_products(self, *, include_inactive: bool = False) -> schemas.ProductList:
        products = self.repo.list_products(include_inactive=include_inactive)
        return schemas.ProductList(items=[mappers.product_to_schema(p) for p in products])

    def get_product(self, product_id: UUID) -> schemas.Product:
        product = self.repo.get_product(product_id)
        if not product:
            raise NotFoundError("Product not found")
        return mappers.product_to_schema(product)

    def create_product(self, payload: admin_schemas.ProductCreate) -> schemas.Product:
        category = self.repo.get_category(payload.category_id)
        if not category:
            raise BadRequestError("Product category not found")

        image = self.media_repo.get_media_asset(payload.image_id)
        if not image:
            raise BadRequestError("Image not found")

        if self.repo.product_name_exists(payload.category_id, payload.name):
            raise ConflictError("Product name already exists in category")

        if self.repo.product_display_order_exists(payload.category_id, payload.display_order):
            raise ConflictError("Display order already exists in category")

        product = self.repo.create_product(
            category_id=payload.category_id,
            name=payload.name,
            price_amount=payload.price_amount,
            price_currency=payload.price_currency,
            unit_label=payload.unit_label,
            image_id=payload.image_id,
            display_order=payload.display_order,
            is_active=payload.is_active,
        )
        return mappers.product_to_schema(product)

    def update_product(self, product_id: UUID, payload: admin_schemas.ProductUpdate) -> schemas.Product:
        product = self.repo.get_product(product_id)
        if not product:
            raise NotFoundError("Product not found")

        updates: dict = {}
        if payload.name is not None:
            if self.repo.product_name_exists(product.category_id, payload.name, exclude_id=product_id):
                raise ConflictError("Product name already exists in category")
            updates["name"] = payload.name
        if payload.price_amount is not None:
            updates["price_amount"] = payload.price_amount
        if payload.price_currency is not None:
            updates["price_currency"] = payload.price_currency
        if payload.unit_label is not None:
            updates["unit_label"] = payload.unit_label
        if payload.image_id is not None:
            image = self.media_repo.get_media_asset(payload.image_id)
            if not image:
                raise BadRequestError("Image not found")
            updates["image_id"] = payload.image_id
        if payload.display_order is not None:
            if self.repo.product_display_order_exists(
                product.category_id, payload.display_order, exclude_id=product_id
            ):
                raise ConflictError("Display order already exists in category")
            updates["display_order"] = payload.display_order
        if payload.is_active is not None:
            updates["is_active"] = payload.is_active

        if not updates:
            raise BadRequestError("No fields to update")

        updated = self.repo.update_product(product, updates)
        return mappers.product_to_schema(updated)

    def delete_product(self, product_id: UUID) -> None:
        product = self.repo.get_product(product_id)
        if not product:
            raise NotFoundError("Product not found")
        self.repo.delete_product(product)


class AdminMediaService:
    def __init__(self, db: Session) -> None:
        self.repo = MediaRepository(db)

    def create_media_asset(self, payload: admin_schemas.MediaAssetCreate) -> schemas.MediaAsset:
        try:
            validate_media_url(payload.url, environment=settings.environment)
        except ValueError as exc:
            raise BadRequestError(str(exc)) from exc

        asset = self.repo.create_media_asset(
            url=payload.url,
            alt_text=payload.alt_text,
            width=payload.width,
            height=payload.height,
            aspect_ratio=payload.aspect_ratio,
            mime_type=payload.mime_type,
        )
        return mappers.media_asset_to_schema(asset)


class AdminContentService:
    def __init__(self, db: Session) -> None:
        self.repo = ContentAdminRepository(db)
        self.business_repo = BusinessRepository(db)

    def create_promotion(self, payload: admin_schemas.PromotionCreate) -> schemas.Promotion:
        business = self.business_repo.get_primary()
        if not business:
            raise NotFoundError("Business not found")

        if payload.placement == "home_hero" and payload.is_active:
            if self.repo.count_active_home_hero(business.id) > 0:
                raise ConflictError("An active home hero promotion already exists")

        promo = self.repo.create_promotion(
            business_id=business.id,
            badge_label=payload.badge_label,
            offer_text=payload.offer_text,
            qualifier_label=payload.qualifier_label,
            discount_percent=payload.discount_percent,
            placement=payload.placement,
            is_active=payload.is_active,
            starts_at=_parse_datetime(payload.starts_at),
            ends_at=_parse_datetime(payload.ends_at),
        )
        return mappers.promotion_to_schema(promo)

    def update_promotion(self, promotion_id: UUID, payload: admin_schemas.PromotionUpdate) -> schemas.Promotion:
        promo = self.repo.get_promotion(promotion_id)
        if not promo:
            raise NotFoundError("Promotion not found")

        updates: dict = {}
        if payload.badge_label is not None:
            updates["badge_label"] = payload.badge_label
        if payload.offer_text is not None:
            updates["offer_text"] = payload.offer_text
        if payload.qualifier_label is not None:
            updates["qualifier_label"] = payload.qualifier_label
        if payload.discount_percent is not None:
            updates["discount_percent"] = payload.discount_percent
        if payload.placement is not None:
            updates["placement"] = payload.placement
        if payload.is_active is not None:
            updates["is_active"] = payload.is_active
        if payload.starts_at is not None:
            updates["starts_at"] = _parse_datetime(payload.starts_at)
        if payload.ends_at is not None:
            updates["ends_at"] = _parse_datetime(payload.ends_at)

        if not updates:
            raise BadRequestError("No fields to update")

        placement = updates.get("placement", promo.placement)
        is_active = updates.get("is_active", promo.is_active)
        if placement == "home_hero" and is_active:
            if self.repo.count_active_home_hero(promo.business_id, exclude_id=promotion_id) > 0:
                raise ConflictError("An active home hero promotion already exists")

        updated = self.repo.update_promotion(promo, updates)
        return mappers.promotion_to_schema(updated)

    def delete_promotion(self, promotion_id: UUID) -> None:
        promo = self.repo.get_promotion(promotion_id)
        if not promo:
            raise NotFoundError("Promotion not found")
        self.repo.delete_promotion(promo)

    def update_content_section(
        self, section_id: UUID, payload: admin_schemas.ContentSectionUpdate
    ) -> schemas.ContentSection:
        section = self.repo.get_content_section(section_id)
        if not section:
            raise NotFoundError("Content section not found")

        updates: dict = {}
        if payload.eyebrow is not None:
            updates["eyebrow"] = payload.eyebrow
        if payload.headline is not None:
            updates["headline"] = payload.headline
        if payload.body is not None:
            updates["body"] = payload.body
        if payload.display_order is not None:
            updates["display_order"] = payload.display_order

        if not updates:
            raise BadRequestError("No fields to update")

        updated = self.repo.update_content_section(section, updates)
        return mappers.content_section_to_schema(updated)


class AdminServiceCatalogService:
    def __init__(self, db: Session) -> None:
        self.repo = ServiceAdminRepository(db)
        self.service_repo = ServiceRepository(db)
        self.page_repo = PageRepository(db)

    def upsert_service_presentation(
        self, service_id: UUID, payload: admin_schemas.ServicePresentationUpsert
    ) -> tuple[schemas.ServicePresentation, bool]:
        if payload.page_key not in VALID_PAGE_KEYS:
            raise BadRequestError(f"Invalid pageKey: {payload.page_key}")

        service = self.service_repo.get_service(service_id)
        if not service:
            raise NotFoundError("Service not found")

        page = self.page_repo.get_by_route(PAGE_KEY_TO_ROUTE[payload.page_key])  # type: ignore[index]
        if not page:
            raise NotFoundError(f"Page '{payload.page_key}' not found")

        page_key: PageKey = payload.page_key  # type: ignore[assignment]
        if page_key == "home":
            if payload.display_order is None or payload.display_order < 1 or payload.display_order > 3:
                raise BadRequestError("displayOrder must be between 1 and 3 for home page")

        presentation, created = self.repo.upsert_presentation(
            service_id=service_id,
            page_id=page.id,
            description=payload.description,
            display_order=payload.display_order,
            image_id=payload.image_id,
        )
        return mappers.service_presentation_to_schema(presentation, page_key), created
