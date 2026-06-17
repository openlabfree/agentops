from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from app.models.entities import (
    BrandStory,
    BrandStoryPerson,
    Business,
    BusinessLocation,
    CallToAction,
    ContactChannel,
    ContentSection,
    ContentSectionCallToAction,
    ContentSectionMedia,
    MediaAsset,
    NavigationItem,
    NavigationTarget,
    Person,
    Product,
    ProductCategory,
    Promotion,
    Service,
    ServicePresentation,
)
from app.schemas import api as schemas
from app.utils.page_keys import ROUTE_TO_PAGE_KEY


def media_asset_to_schema(asset: MediaAsset) -> schemas.MediaAsset:
    return schemas.MediaAsset(
        id=asset.id,
        url=asset.url,
        alt_text=asset.alt_text,
        width=asset.width,
        height=asset.height,
        aspect_ratio=asset.aspect_ratio,
        mime_type=asset.mime_type,
    )


def navigation_target_to_schema(target: NavigationTarget) -> schemas.NavigationTarget:
    return schemas.NavigationTarget(type=target.target_type.value, value=target.value)


def navigation_item_to_schema(item: NavigationItem) -> schemas.NavigationItem:
    return schemas.NavigationItem(
        id=item.id,
        label=item.label,
        display_order=item.display_order,
        is_active=item.is_active,
        target=navigation_target_to_schema(item.target),
    )


def call_to_action_to_schema(cta: CallToAction) -> schemas.CallToAction:
    return schemas.CallToAction(
        id=cta.id,
        label=cta.label,
        target=navigation_target_to_schema(cta.target),
    )


def business_location_to_schema(location: BusinessLocation) -> schemas.BusinessLocation:
    return schemas.BusinessLocation(
        city=location.city,
        state=location.state,
        display_label=location.display_label,
    )


def contact_channel_to_schema(channel: ContactChannel) -> schemas.ContactChannel:
    return schemas.ContactChannel(
        channel_type=channel.channel_type.value,
        placement=channel.placement.value,
        value=channel.value,
        is_active=channel.is_active,
    )


def business_to_schema(business: Business) -> schemas.Business:
    return schemas.Business(
        id=business.id,
        trade_name=business.trade_name,
        alternate_name=business.alternate_name,
        monogram=business.monogram,
        tagline=business.tagline,
        brand_identity=(
            schemas.BrandIdentity(
                display_font=business.brand_identity.display_font,
                body_font=business.brand_identity.body_font,
                primary_accent_color=business.brand_identity.primary_accent_color,
                registered_mark=business.brand_identity.registered_mark,
            )
            if business.brand_identity
            else None
        ),
        location=business_location_to_schema(business.location) if business.location else None,
        contact_channels=[contact_channel_to_schema(c) for c in business.contact_channels if c.is_active],
    )


def person_to_schema(person: Person) -> schemas.Person:
    return schemas.Person(id=person.id, name=person.name, role_title=person.role_title)


def brand_story_to_schema(story: BrandStory) -> schemas.BrandStory:
    honored = sorted(story.honored_people, key=lambda hp: hp.display_order)
    return schemas.BrandStory(
        founding_reason=story.founding_reason,
        origin_narrative=story.origin_narrative,
        growth_narrative=story.growth_narrative,
        legacy_brand_reference=story.legacy_brand_reference,
        founder=person_to_schema(story.founder),
        honored_people=[
            schemas.BrandStoryPerson(
                person=person_to_schema(hp.person),
                story_role=hp.story_role.value,
                display_order=hp.display_order,
            )
            for hp in honored
        ],
        portrait=media_asset_to_schema(story.portrait) if story.portrait else None,
    )


def promotion_to_schema(promo: Promotion) -> schemas.Promotion:
    return schemas.Promotion(
        id=promo.id,
        badge_label=promo.badge_label,
        offer_text=promo.offer_text,
        qualifier_label=promo.qualifier_label,
        discount_percent=promo.discount_percent,
        placement=promo.placement,
        is_active=promo.is_active,
        starts_at=_iso_or_none(promo.starts_at),
        ends_at=_iso_or_none(promo.ends_at),
    )


def product_category_to_schema(category: ProductCategory) -> schemas.ProductCategory:
    return schemas.ProductCategory(
        id=category.id,
        name=category.name,
        ui_label=category.ui_label,
        slug=category.slug,
        display_order=category.display_order,
        is_active=category.is_active,
    )


def product_to_schema(product: Product) -> schemas.Product:
    return schemas.Product(
        id=product.id,
        category_id=product.category_id,
        name=product.name,
        price=schemas.Money(
            amount=product.price_amount,
            currency=product.price_currency,
            unit_label=product.unit_label,
        ),
        image=media_asset_to_schema(product.image),
        display_order=product.display_order,
        is_active=product.is_active,
    )


def service_presentation_to_schema(
    presentation: ServicePresentation,
    page_key: str,
) -> schemas.ServicePresentation:
    return schemas.ServicePresentation(
        page_key=page_key,
        description=presentation.description,
        display_order=presentation.display_order,
        image=media_asset_to_schema(presentation.image) if presentation.image else None,
    )


def service_with_presentation_to_schema(
    service: Service,
    presentation: ServicePresentation,
    page_key: str,
) -> schemas.ServiceWithPresentation:
    return schemas.ServiceWithPresentation(
        id=service.id,
        slug=service.slug,
        title=service.title,
        presentation=service_presentation_to_schema(presentation, page_key),
    )


def content_section_to_schema(section: ContentSection) -> schemas.ContentSection:
    media_items = sorted(section.media_items, key=lambda m: m.display_order)
    ctas = sorted(section.call_to_actions, key=lambda c: c.display_order)
    return schemas.ContentSection(
        id=section.id,
        section_key=section.section_key,
        display_order=section.display_order,
        eyebrow=section.eyebrow,
        headline=section.headline,
        body=section.body,
        media=[
            schemas.ContentSectionMedia(
                media=media_asset_to_schema(item.media_asset),
                media_role=item.media_role.value,
                display_order=item.display_order,
            )
            for item in media_items
        ],
        call_to_actions=[call_to_action_to_schema(link.call_to_action) for link in ctas],
    )


def page_summary_from_route(page_id: UUID, route: str, title: str, purpose: str | None) -> schemas.PageSummary:
    page_key = ROUTE_TO_PAGE_KEY[route]
    return schemas.PageSummary(
        id=page_id,
        page_key=page_key,
        route=route,
        title=title,
        purpose=purpose,
    )


def _iso_or_none(value: datetime | None) -> str | None:
    return value.isoformat() if value else None
