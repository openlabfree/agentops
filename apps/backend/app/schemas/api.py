from __future__ import annotations

from decimal import Decimal
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class ApiModel(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        alias_generator=to_camel,
        from_attributes=True,
    )


class ErrorResponse(ApiModel):
    code: str
    message: str
    details: dict[str, Any] | None = None


class HealthResponse(ApiModel):
    status: Literal["ok"] = "ok"


class Money(ApiModel):
    amount: Decimal = Field(ge=Decimal("0.01"))
    currency: str = Field(min_length=3, max_length=3)
    unit_label: str = Field(min_length=1)


class MediaAsset(ApiModel):
    id: UUID
    url: str
    alt_text: str = Field(min_length=1)
    width: int | None = Field(default=None, ge=1)
    height: int | None = Field(default=None, ge=1)
    aspect_ratio: Decimal | None = None
    mime_type: str | None = None


class NavigationTarget(ApiModel):
    type: str
    value: str = Field(min_length=1)


class NavigationItem(ApiModel):
    id: UUID
    label: str
    display_order: int = Field(ge=1)
    is_active: bool = True
    target: NavigationTarget


class CallToAction(ApiModel):
    id: UUID
    label: str
    target: NavigationTarget


class BrandIdentity(ApiModel):
    display_font: str
    body_font: str
    primary_accent_color: str
    registered_mark: str | None = None


class BusinessLocation(ApiModel):
    city: str
    state: str = Field(min_length=2, max_length=2)
    display_label: str


class ContactChannel(ApiModel):
    channel_type: str
    placement: str
    value: str = Field(min_length=1)
    is_active: bool = True


class Business(ApiModel):
    id: UUID
    trade_name: str
    alternate_name: str | None = None
    monogram: str
    tagline: str | None = None
    brand_identity: BrandIdentity | None = None
    location: BusinessLocation | None = None
    contact_channels: list[ContactChannel] = Field(default_factory=list)


class Person(ApiModel):
    id: UUID
    name: str
    role_title: str | None = None


class BrandStoryPerson(ApiModel):
    person: Person
    story_role: str
    display_order: int = Field(ge=1)


class BrandStory(ApiModel):
    founding_reason: str
    origin_narrative: str
    growth_narrative: str
    legacy_brand_reference: str | None = None
    founder: Person
    honored_people: list[BrandStoryPerson] = Field(default_factory=list)
    portrait: MediaAsset | None = None


class Promotion(ApiModel):
    id: UUID
    badge_label: str
    offer_text: str
    qualifier_label: str | None = None
    discount_percent: Decimal | None = Field(default=None, ge=0, le=100)
    placement: str
    is_active: bool
    starts_at: str | None = None
    ends_at: str | None = None


class ProductCategory(ApiModel):
    id: UUID
    name: str
    ui_label: str
    slug: str
    display_order: int = Field(ge=1)
    is_active: bool = True


class Product(ApiModel):
    id: UUID
    category_id: UUID | None = None
    name: str
    price: Money
    image: MediaAsset
    display_order: int = Field(ge=1)
    is_active: bool


class Service(ApiModel):
    id: UUID
    slug: str
    title: str


class ServicePresentation(ApiModel):
    page_key: str
    description: str = Field(min_length=1)
    display_order: int | None = Field(default=None, ge=1)
    image: MediaAsset | None = None


class ServiceWithPresentation(Service):
    presentation: ServicePresentation


class ContentSectionMedia(ApiModel):
    media: MediaAsset
    media_role: str
    display_order: int = Field(ge=1)


class ContentSection(ApiModel):
    id: UUID
    section_key: str
    display_order: int = Field(ge=1)
    eyebrow: str | None = None
    headline: str | None = None
    body: str | None = None
    media: list[ContentSectionMedia] = Field(default_factory=list)
    call_to_actions: list[CallToAction] = Field(default_factory=list)


class Footer(ApiModel):
    monogram: str
    location: BusinessLocation
    contact_link: NavigationTarget
    background_image: MediaAsset


class SiteLogo(ApiModel):
    trade_name: str
    home_route: str = "/"


class SiteLayout(ApiModel):
    business: Business
    navigation: list[NavigationItem]
    footer: Footer
    logo: SiteLogo | None = None


class PageSummary(ApiModel):
    id: UUID
    page_key: str
    route: str
    title: str
    purpose: str | None = None


class PagePayload(ApiModel):
    page: PageSummary
    sections: list[ContentSection]


class HomePagePayload(PagePayload):
    promotion: Promotion | None = None
    services: list[ServiceWithPresentation] = Field(min_length=3, max_length=3)


class AboutPagePayload(PagePayload):
    brand_story: BrandStory


class GalleryPagePayload(PagePayload):
    products: list[Product] = Field(default_factory=list)
    product_category: ProductCategory | None = None
    services: list[ServiceWithPresentation] = Field(min_length=3, max_length=3)


class ItemList(ApiModel):
    items: list[Any]


class NavigationItemList(ApiModel):
    items: list[NavigationItem]


class PageSummaryList(ApiModel):
    items: list[PageSummary]


class ProductCategoryList(ApiModel):
    items: list[ProductCategory]


class ProductList(ApiModel):
    items: list[Product]


class ServiceWithPresentationList(ApiModel):
    items: list[ServiceWithPresentation]
