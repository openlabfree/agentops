from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from types import SimpleNamespace
from uuid import UUID

from app.utils import mappers


def _uuid(value: str) -> UUID:
    return UUID(value)


def test_media_asset_to_schema() -> None:
    asset = SimpleNamespace(
        id=_uuid("10000001-0000-4000-8000-000000000001"),
        url="https://example.com/img.jpg",
        alt_text="Hero",
        width=100,
        height=200,
        aspect_ratio=Decimal("0.5"),
        mime_type="image/jpeg",
    )
    result = mappers.media_asset_to_schema(asset)  # type: ignore[arg-type]
    assert result.alt_text == "Hero"
    assert result.width == 100


def test_navigation_target_to_schema() -> None:
    target = SimpleNamespace(target_type=SimpleNamespace(value="internal_route"), value="/about")
    result = mappers.navigation_target_to_schema(target)  # type: ignore[arg-type]
    assert result.type == "internal_route"
    assert result.value == "/about"


def test_navigation_item_to_schema() -> None:
    target = SimpleNamespace(target_type=SimpleNamespace(value="mailto"), value="hello@example.com")
    item = SimpleNamespace(
        id=_uuid("b0000001-0000-4000-8000-000000000001"),
        label="Contact",
        display_order=3,
        is_active=True,
        target=target,
    )
    result = mappers.navigation_item_to_schema(item)  # type: ignore[arg-type]
    assert result.label == "Contact"
    assert result.target.type == "mailto"


def test_product_to_schema() -> None:
    image = SimpleNamespace(
        id=_uuid("10000001-0000-4000-8000-000000000002"),
        url="https://example.com/p.jpg",
        alt_text="Product",
        width=None,
        height=None,
        aspect_ratio=None,
        mime_type=None,
    )
    product = SimpleNamespace(
        id=_uuid("30000001-0000-4000-8000-000000000001"),
        category_id=_uuid("20000001-0000-4000-8000-000000000001"),
        name="Dawn Bloom",
        price_amount=Decimal("55.00"),
        price_currency="USD",
        unit_label="Bunch",
        image=image,
        display_order=1,
        is_active=True,
    )
    result = mappers.product_to_schema(product)  # type: ignore[arg-type]
    assert result.name == "Dawn Bloom"
    assert result.price.amount == Decimal("55.00")


def test_page_summary_from_route() -> None:
    page_id = _uuid("a0000001-0000-4000-8000-000000000001")
    summary = mappers.page_summary_from_route(page_id, "/", "Home", "Landing")
    assert summary.page_key == "home"
    assert summary.route == "/"


def test_promotion_to_schema() -> None:
    promo = SimpleNamespace(
        id=_uuid("f0000001-0000-4000-8000-000000000001"),
        badge_label="New",
        offer_text="10% Off",
        qualifier_label="Special",
        discount_percent=Decimal("10"),
        placement="home_hero",
        is_active=True,
        starts_at=datetime(2025, 1, 1, tzinfo=timezone.utc),
        ends_at=None,
    )
    result = mappers.promotion_to_schema(promo)  # type: ignore[arg-type]
    assert result.placement == "home_hero"
    assert result.starts_at is not None


def test_business_to_schema() -> None:
    business = SimpleNamespace(
        id=_uuid("e0000001-0000-4000-8000-000000000001"),
        trade_name="Our Blooms®",
        alternate_name=None,
        monogram="OB.",
        tagline="Simple magic",
        brand_identity=SimpleNamespace(
            display_font="Caprasimo",
            body_font="Outfit",
            primary_accent_color="#FFC800",
            registered_mark="®",
        ),
        location=SimpleNamespace(city="Miami", state="FL", display_label="Miami, FL"),
        contact_channels=[
            SimpleNamespace(
                channel_type=SimpleNamespace(value="email"),
                placement=SimpleNamespace(value="nav"),
                value="hello@example.com",
                is_active=True,
            )
        ],
    )
    result = mappers.business_to_schema(business)  # type: ignore[arg-type]
    assert result.trade_name == "Our Blooms®"
    assert len(result.contact_channels) == 1


def test_content_section_to_schema() -> None:
    media_asset = SimpleNamespace(
        id=_uuid("10000001-0000-4000-8000-000000000003"),
        url="https://example.com/c.jpg",
        alt_text="Carousel",
        width=None,
        height=None,
        aspect_ratio=None,
        mime_type=None,
    )
    section = SimpleNamespace(
        id=_uuid("c0000001-0000-4000-8000-000000000001"),
        section_key="carousel",
        display_order=3,
        eyebrow=None,
        headline=None,
        body=None,
        media_items=[
            SimpleNamespace(
                media_asset=media_asset,
                media_role=SimpleNamespace(value="carousel_item"),
                display_order=1,
            )
        ],
        call_to_actions=[],
    )
    result = mappers.content_section_to_schema(section)  # type: ignore[arg-type]
    assert result.section_key == "carousel"
    assert len(result.media) == 1
