from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.entities import (
    BrandStory,
    BrandStoryPerson,
    Business,
    CallToAction,
    ContentSection,
    ContentSectionCallToAction,
    ContentSectionMedia,
    MediaAsset,
    NavigationItem,
    Page,
    Product,
    ProductCategory,
    Promotion,
    Service,
    ServicePresentation,
)
from app.utils.page_keys import FOOTER_BACKGROUND_MEDIA_URL_FRAGMENT, PAGE_KEY_TO_ROUTE, PageKey


class BusinessRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_primary(self) -> Business | None:
        stmt = (
            select(Business)
            .options(
                joinedload(Business.brand_identity),
                joinedload(Business.location),
                selectinload(Business.contact_channels),
            )
            .limit(1)
        )
        return self.db.scalars(stmt).first()

    def get_footer_background_image(self) -> MediaAsset | None:
        stmt = (
            select(MediaAsset)
            .where(MediaAsset.url.ilike(f"%{FOOTER_BACKGROUND_MEDIA_URL_FRAGMENT}%"))
            .limit(1)
        )
        return self.db.scalars(stmt).first()


class NavigationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_items(self, *, include_inactive: bool = False) -> list[NavigationItem]:
        stmt = (
            select(NavigationItem)
            .options(joinedload(NavigationItem.target))
            .order_by(NavigationItem.display_order)
        )
        if not include_inactive:
            stmt = stmt.where(NavigationItem.is_active.is_(True))
        return list(self.db.scalars(stmt).unique().all())


class PageRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_pages(self) -> list[Page]:
        return list(self.db.scalars(select(Page).order_by(Page.route)).all())

    def get_by_route(self, route: str) -> Page | None:
        return self.db.scalars(select(Page).where(Page.route == route)).first()

    def get_by_page_key(self, page_key: PageKey) -> Page | None:
        return self.get_by_route(PAGE_KEY_TO_ROUTE[page_key])

    def list_sections_for_page(self, page_id: UUID) -> list[ContentSection]:
        stmt = (
            select(ContentSection)
            .where(ContentSection.page_id == page_id)
            .options(
                selectinload(ContentSection.media_items).joinedload(ContentSectionMedia.media_asset),
                selectinload(ContentSection.call_to_actions)
                .joinedload(ContentSectionCallToAction.call_to_action)
                .joinedload(CallToAction.target),
            )
            .order_by(ContentSection.display_order)
        )
        return list(self.db.scalars(stmt).unique().all())


class CatalogRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_categories(self, *, include_inactive: bool = False) -> list[ProductCategory]:
        stmt = select(ProductCategory).order_by(ProductCategory.display_order)
        if not include_inactive:
            stmt = stmt.where(ProductCategory.is_active.is_(True))
        return list(self.db.scalars(stmt).all())

    def get_category(self, category_id: UUID) -> ProductCategory | None:
        return self.db.get(ProductCategory, category_id)

    def list_products(
        self,
        *,
        category_id: UUID | None = None,
        include_inactive: bool = False,
    ) -> list[Product]:
        stmt = select(Product).options(joinedload(Product.image)).order_by(Product.display_order)
        if category_id:
            stmt = stmt.where(Product.category_id == category_id)
        if not include_inactive:
            stmt = stmt.where(Product.is_active.is_(True))
        return list(self.db.scalars(stmt).unique().all())

    def get_product(self, product_id: UUID) -> Product | None:
        stmt = select(Product).options(joinedload(Product.image)).where(Product.id == product_id)
        return self.db.scalars(stmt).first()


class ServiceRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_services(self) -> list[Service]:
        return list(self.db.scalars(select(Service).order_by(Service.title)).all())

    def get_service(self, service_id: UUID) -> Service | None:
        return self.db.get(Service, service_id)

    def list_presentations_for_page(self, page_id: UUID) -> list[ServicePresentation]:
        stmt = (
            select(ServicePresentation)
            .where(ServicePresentation.page_id == page_id)
            .options(joinedload(ServicePresentation.service), joinedload(ServicePresentation.image))
            .order_by(ServicePresentation.display_order.nulls_last(), ServicePresentation.service_id)
        )
        return list(self.db.scalars(stmt).unique().all())

    def get_presentation(self, service_id: UUID, page_id: UUID) -> ServicePresentation | None:
        stmt = (
            select(ServicePresentation)
            .where(
                ServicePresentation.service_id == service_id,
                ServicePresentation.page_id == page_id,
            )
            .options(joinedload(ServicePresentation.service), joinedload(ServicePresentation.image))
        )
        return self.db.scalars(stmt).first()


class ContentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_active_home_promotion(self) -> Promotion | None:
        now = datetime.now(timezone.utc)
        stmt = (
            select(Promotion)
            .where(Promotion.placement == "home_hero", Promotion.is_active.is_(True))
            .order_by(Promotion.created_at.desc())
        )
        for promo in self.db.scalars(stmt).all():
            if promo.starts_at and promo.starts_at > now:
                continue
            if promo.ends_at and promo.ends_at < now:
                continue
            return promo
        return None

    def get_brand_story(self) -> BrandStory | None:
        stmt = (
            select(BrandStory)
            .options(
                joinedload(BrandStory.founder),
                joinedload(BrandStory.portrait),
                selectinload(BrandStory.honored_people).joinedload(BrandStoryPerson.person),
            )
        )
        return self.db.scalars(stmt).first()
