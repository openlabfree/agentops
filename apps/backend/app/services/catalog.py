from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session

from app.models.entities import ContactChannelPlacement, ContactChannelType, NavigationTargetType
from app.repositories import (
    BusinessRepository,
    CatalogRepository,
    ContentRepository,
    NavigationRepository,
    PageRepository,
    ServiceRepository,
)
from app.schemas import api as schemas
from app.utils import mappers
from app.utils.page_keys import VALID_PAGE_KEYS, PageKey


class NotFoundError(Exception):
    def __init__(self, message: str = "Resource not found") -> None:
        self.message = message
        super().__init__(message)


class BadRequestError(Exception):
    def __init__(self, message: str = "Invalid request") -> None:
        self.message = message
        super().__init__(message)


class SiteService:
    def __init__(self, db: Session) -> None:
        self.business_repo = BusinessRepository(db)
        self.navigation_repo = NavigationRepository(db)

    def get_site_layout(self) -> schemas.SiteLayout:
        business = self.business_repo.get_primary()
        if not business or not business.location:
            raise NotFoundError("Business profile not found")

        footer_bg = self.business_repo.get_footer_background_image()
        if not footer_bg:
            raise NotFoundError("Footer background image not found")

        footer_channel = next(
            (
                c
                for c in business.contact_channels
                if c.placement == ContactChannelPlacement.footer and c.is_active
            ),
            None,
        )
        if not footer_channel:
            raise NotFoundError("Footer contact channel not found")

        contact_type = (
            NavigationTargetType.mailto
            if footer_channel.channel_type == ContactChannelType.email
            else NavigationTargetType.external_url
        )

        navigation = [
            mappers.navigation_item_to_schema(item)
            for item in self.navigation_repo.list_items(include_inactive=False)
        ]

        return schemas.SiteLayout(
            business=mappers.business_to_schema(business),
            navigation=navigation,
            footer=schemas.Footer(
                monogram=business.monogram,
                location=mappers.business_location_to_schema(business.location),
                contact_link=schemas.NavigationTarget(type=contact_type.value, value=footer_channel.value),
                background_image=mappers.media_asset_to_schema(footer_bg),
            ),
            logo=schemas.SiteLogo(trade_name=business.trade_name, home_route="/"),
        )

    def list_navigation_items(self, *, include_inactive: bool = False) -> schemas.NavigationItemList:
        items = self.navigation_repo.list_items(include_inactive=include_inactive)
        return schemas.NavigationItemList(
            items=[mappers.navigation_item_to_schema(item) for item in items]
        )


class PageService:
    def __init__(self, db: Session) -> None:
        self.page_repo = PageRepository(db)
        self.service_repo = ServiceRepository(db)
        self.catalog_repo = CatalogRepository(db)
        self.content_repo = ContentRepository(db)

    def list_pages(self) -> schemas.PageSummaryList:
        pages = self.page_repo.list_pages()
        return schemas.PageSummaryList(
            items=[
                mappers.page_summary_from_route(p.id, p.route, p.title, p.purpose) for p in pages
            ]
        )

    def get_page_payload(self, page_key: PageKey) -> schemas.PagePayload:
        page = self.page_repo.get_by_page_key(page_key)
        if not page:
            raise NotFoundError(f"Page '{page_key}' not found")
        sections = self.page_repo.list_sections_for_page(page.id)
        return schemas.PagePayload(
            page=mappers.page_summary_from_route(page.id, page.route, page.title, page.purpose),
            sections=[mappers.content_section_to_schema(s) for s in sections],
        )

    def get_home_page(self) -> schemas.HomePagePayload:
        base = self.get_page_payload("home")
        promotion = self.content_repo.get_active_home_promotion()
        services = self._services_for_page("home")
        return schemas.HomePagePayload(
            page=base.page,
            sections=base.sections,
            promotion=mappers.promotion_to_schema(promotion) if promotion else None,
            services=services,
        )

    def get_about_page(self) -> schemas.AboutPagePayload:
        base = self.get_page_payload("about")
        story = self.content_repo.get_brand_story()
        if not story:
            raise NotFoundError("Brand story not found")
        return schemas.AboutPagePayload(
            page=base.page,
            sections=base.sections,
            brand_story=mappers.brand_story_to_schema(story),
        )

    def get_gallery_page(self) -> schemas.GalleryPagePayload:
        base = self.get_page_payload("gallery")
        categories = self.catalog_repo.list_categories(include_inactive=False)
        category = categories[0] if categories else None
        products = self.catalog_repo.list_products(
            category_id=category.id if category else None,
            include_inactive=False,
        )
        return schemas.GalleryPagePayload(
            page=base.page,
            sections=base.sections,
            products=[mappers.product_to_schema(p) for p in products],
            product_category=mappers.product_category_to_schema(category) if category else None,
            services=self._services_for_page("gallery"),
        )

    def _services_for_page(self, page_key: PageKey) -> list[schemas.ServiceWithPresentation]:
        page = self.page_repo.get_by_page_key(page_key)
        if not page:
            raise NotFoundError(f"Page '{page_key}' not found")
        presentations = self.service_repo.list_presentations_for_page(page.id)
        results: list[schemas.ServiceWithPresentation] = []
        for presentation in presentations:
            results.append(
                mappers.service_with_presentation_to_schema(
                    presentation.service,
                    presentation,
                    page_key,
                )
            )
        if len(results) != 3:
            raise NotFoundError(f"Expected 3 services for page '{page_key}', found {len(results)}")
        return results


class CatalogService:
    def __init__(self, db: Session) -> None:
        self.catalog_repo = CatalogRepository(db)

    def list_categories(self, *, include_inactive: bool = False) -> schemas.ProductCategoryList:
        categories = self.catalog_repo.list_categories(include_inactive=include_inactive)
        return schemas.ProductCategoryList(
            items=[mappers.product_category_to_schema(c) for c in categories]
        )

    def list_products(
        self,
        *,
        category_id: UUID | None = None,
        include_inactive: bool = False,
    ) -> schemas.ProductList:
        products = self.catalog_repo.list_products(
            category_id=category_id,
            include_inactive=include_inactive,
        )
        return schemas.ProductList(items=[mappers.product_to_schema(p) for p in products])

    def list_products_by_category(
        self,
        category_id: UUID,
        *,
        include_inactive: bool = False,
    ) -> schemas.ProductList:
        category = self.catalog_repo.get_category(category_id)
        if not category:
            raise NotFoundError("Product category not found")
        return self.list_products(category_id=category_id, include_inactive=include_inactive)

    def get_product(self, product_id: UUID) -> schemas.Product:
        product = self.catalog_repo.get_product(product_id)
        if not product or (not product.is_active):
            raise NotFoundError("Product not found")
        return mappers.product_to_schema(product)


class ServiceCatalogService:
    def __init__(self, db: Session) -> None:
        self.service_repo = ServiceRepository(db)
        self.page_repo = PageRepository(db)

    def list_services(self, page_key: PageKey | None = None) -> schemas.ServiceWithPresentationList:
        if page_key and page_key not in VALID_PAGE_KEYS:
            raise BadRequestError(f"Invalid pageKey: {page_key}")

        effective_key: PageKey = page_key or "home"
        page = self.page_repo.get_by_page_key(effective_key)
        if not page:
            raise NotFoundError(f"Page '{effective_key}' not found")

        presentations = self.service_repo.list_presentations_for_page(page.id)
        return schemas.ServiceWithPresentationList(
            items=[
                mappers.service_with_presentation_to_schema(p.service, p, effective_key)
                for p in presentations
            ]
        )

    def get_service(self, service_id: UUID, page_key: PageKey | None = None) -> schemas.ServiceWithPresentation:
        if page_key and page_key not in VALID_PAGE_KEYS:
            raise BadRequestError(f"Invalid pageKey: {page_key}")

        service = self.service_repo.get_service(service_id)
        if not service:
            raise NotFoundError("Service not found")

        effective_key: PageKey = page_key or "home"
        page = self.page_repo.get_by_page_key(effective_key)
        if not page:
            raise NotFoundError(f"Page '{effective_key}' not found")

        presentation = self.service_repo.get_presentation(service_id, page.id)
        if not presentation:
            raise NotFoundError("Service presentation not found")

        return mappers.service_with_presentation_to_schema(service, presentation, effective_key)


class ContentService:
    def __init__(self, db: Session) -> None:
        self.content_repo = ContentRepository(db)
        self.business_repo = BusinessRepository(db)

    def get_active_promotion(self) -> schemas.Promotion:
        promo = self.content_repo.get_active_home_promotion()
        if not promo:
            raise NotFoundError("No active promotion")
        return mappers.promotion_to_schema(promo)

    def get_brand_story(self) -> schemas.BrandStory:
        story = self.content_repo.get_brand_story()
        if not story:
            raise NotFoundError("Brand story not found")
        return mappers.brand_story_to_schema(story)

    def get_business(self) -> schemas.Business:
        business = self.business_repo.get_primary()
        if not business:
            raise NotFoundError("Business not found")
        return mappers.business_to_schema(business)
