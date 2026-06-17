from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.entities import (
    CallToAction,
    ContentSection,
    ContentSectionCallToAction,
    ContentSectionMedia,
    MediaAsset,
    Product,
    Promotion,
    ServicePresentation,
)
from app.repositories.catalog import CatalogRepository


class ConflictError(Exception):
    def __init__(self, message: str = "Conflict") -> None:
        self.message = message
        super().__init__(message)


class MediaRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_media_asset(self, media_id: UUID) -> MediaAsset | None:
        return self.db.get(MediaAsset, media_id)

    def create_media_asset(
        self,
        *,
        url: str,
        alt_text: str,
        width: int | None,
        height: int | None,
        aspect_ratio: Decimal | None,
        mime_type: str | None,
    ) -> MediaAsset:
        asset = MediaAsset(
            id=uuid4(),
            url=url,
            alt_text=alt_text,
            width=width,
            height=height,
            aspect_ratio=aspect_ratio,
            mime_type=mime_type,
        )
        self.db.add(asset)
        self.db.commit()
        self.db.refresh(asset)
        return asset


class CatalogAdminRepository(CatalogRepository):
    def product_name_exists(self, category_id: UUID, name: str, *, exclude_id: UUID | None = None) -> bool:
        stmt = select(Product.id).where(Product.category_id == category_id, Product.name == name)
        if exclude_id:
            stmt = stmt.where(Product.id != exclude_id)
        return self.db.scalars(stmt).first() is not None

    def product_display_order_exists(
        self, category_id: UUID, display_order: int, *, exclude_id: UUID | None = None
    ) -> bool:
        stmt = select(Product.id).where(
            Product.category_id == category_id,
            Product.display_order == display_order,
        )
        if exclude_id:
            stmt = stmt.where(Product.id != exclude_id)
        return self.db.scalars(stmt).first() is not None

    def create_product(
        self,
        *,
        category_id: UUID,
        name: str,
        price_amount: Decimal,
        price_currency: str,
        unit_label: str,
        image_id: UUID,
        display_order: int,
        is_active: bool,
    ) -> Product:
        product = Product(
            id=uuid4(),
            category_id=category_id,
            name=name,
            price_amount=price_amount,
            price_currency=price_currency,
            unit_label=unit_label,
            image_id=image_id,
            display_order=display_order,
            is_active=is_active,
        )
        self.db.add(product)
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError("Product conflicts with existing data") from exc
        self.db.refresh(product)
        return self.get_product(product.id)  # type: ignore[return-value]

    def update_product(self, product: Product, updates: dict) -> Product:
        for key, value in updates.items():
            setattr(product, key, value)
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError("Product conflicts with existing data") from exc
        self.db.refresh(product)
        return self.get_product(product.id)  # type: ignore[return-value]

    def delete_product(self, product: Product) -> None:
        self.db.delete(product)
        self.db.commit()


class ContentAdminRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_promotion(self, promotion_id: UUID) -> Promotion | None:
        return self.db.get(Promotion, promotion_id)

    def count_active_home_hero(self, business_id: UUID, *, exclude_id: UUID | None = None) -> int:
        stmt = select(Promotion).where(
            Promotion.business_id == business_id,
            Promotion.placement == "home_hero",
            Promotion.is_active.is_(True),
        )
        if exclude_id:
            stmt = stmt.where(Promotion.id != exclude_id)
        return len(list(self.db.scalars(stmt).all()))

    def create_promotion(
        self,
        *,
        business_id: UUID,
        badge_label: str,
        offer_text: str,
        qualifier_label: str | None,
        discount_percent: Decimal | None,
        placement: str,
        is_active: bool,
        starts_at: datetime | None,
        ends_at: datetime | None,
    ) -> Promotion:
        promo = Promotion(
            id=uuid4(),
            business_id=business_id,
            badge_label=badge_label,
            offer_text=offer_text,
            qualifier_label=qualifier_label,
            discount_percent=discount_percent,
            placement=placement,
            is_active=is_active,
            starts_at=starts_at,
            ends_at=ends_at,
        )
        self.db.add(promo)
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError("Promotion conflicts with existing data") from exc
        self.db.refresh(promo)
        return promo

    def update_promotion(self, promo: Promotion, updates: dict) -> Promotion:
        for key, value in updates.items():
            setattr(promo, key, value)
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError("Promotion conflicts with existing data") from exc
        self.db.refresh(promo)
        return promo

    def delete_promotion(self, promo: Promotion) -> None:
        self.db.delete(promo)
        self.db.commit()

    def get_content_section(self, section_id: UUID) -> ContentSection | None:
        stmt = (
            select(ContentSection)
            .where(ContentSection.id == section_id)
            .options(
                selectinload(ContentSection.media_items).joinedload(ContentSectionMedia.media_asset),
                selectinload(ContentSection.call_to_actions)
                .joinedload(ContentSectionCallToAction.call_to_action)
                .joinedload(CallToAction.target),
            )
        )
        return self.db.scalars(stmt).first()

    def update_content_section(self, section: ContentSection, updates: dict) -> ContentSection:
        for key, value in updates.items():
            setattr(section, key, value)
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError("Content section conflicts with existing data") from exc
        return self.get_content_section(section.id)  # type: ignore[return-value]


class ServiceAdminRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def upsert_presentation(
        self,
        *,
        service_id: UUID,
        page_id: UUID,
        description: str,
        display_order: int | None,
        image_id: UUID | None,
    ) -> tuple[ServicePresentation, bool]:
        existing = self.db.scalars(
            select(ServicePresentation).where(
                ServicePresentation.service_id == service_id,
                ServicePresentation.page_id == page_id,
            )
        ).first()
        if existing:
            existing.description = description
            existing.display_order = display_order
            existing.image_id = image_id
            try:
                self.db.commit()
            except IntegrityError as exc:
                self.db.rollback()
                raise ConflictError("Service presentation conflicts with existing data") from exc
            self.db.refresh(existing)
            return existing, False

        presentation = ServicePresentation(
            id=uuid4(),
            service_id=service_id,
            page_id=page_id,
            description=description,
            display_order=display_order,
            image_id=image_id,
        )
        self.db.add(presentation)
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError("Service presentation conflicts with existing data") from exc
        self.db.refresh(presentation)
        return presentation, True
