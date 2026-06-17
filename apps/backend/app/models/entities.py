import enum
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import (
    Boolean,
    CHAR,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY, INET, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class ContactChannelType(str, enum.Enum):
    email = "email"
    external_url = "external_url"


class ContactChannelPlacement(str, enum.Enum):
    nav = "nav"
    footer = "footer"


class NavigationTargetType(str, enum.Enum):
    internal_route = "internal_route"
    mailto = "mailto"
    external_url = "external_url"


class MediaRole(str, enum.Enum):
    logo = "logo"
    hero = "hero"
    carousel_item = "carousel_item"
    feature = "feature"
    portrait = "portrait"
    grid_item = "grid_item"
    breaker = "breaker"
    product = "product"
    service = "service"
    footer = "footer"
    promo = "promo"
    other = "other"


class PersonStoryRole(str, enum.Enum):
    founder = "founder"
    honored = "honored"


class MediaAsset(Base):
    __tablename__ = "media_assets"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    alt_text: Mapped[str] = mapped_column(Text, nullable=False)
    width: Mapped[Optional[int]] = mapped_column(Integer)
    height: Mapped[Optional[int]] = mapped_column(Integer)
    aspect_ratio: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 4))
    mime_type: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Page(Base):
    __tablename__ = "pages"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    route: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    purpose: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    content_sections: Mapped[list["ContentSection"]] = relationship(back_populates="page")


class NavigationTarget(Base):
    __tablename__ = "navigation_targets"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    target_type: Mapped[NavigationTargetType] = mapped_column(
        SAEnum(NavigationTargetType, name="navigation_target_type", create_type=False),
        nullable=False,
    )
    value: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class NavigationItem(Base):
    __tablename__ = "navigation_items"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    label: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    target_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("navigation_targets.id"), nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    target: Mapped[NavigationTarget] = relationship()


class CallToAction(Base):
    __tablename__ = "call_to_actions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    label: Mapped[str] = mapped_column(Text, nullable=False)
    target_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("navigation_targets.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    target: Mapped[NavigationTarget] = relationship()


class Business(Base):
    __tablename__ = "businesses"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    trade_name: Mapped[str] = mapped_column(Text, nullable=False)
    alternate_name: Mapped[Optional[str]] = mapped_column(Text)
    monogram: Mapped[str] = mapped_column(Text, nullable=False)
    tagline: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    brand_identity: Mapped[Optional["BrandIdentity"]] = relationship(back_populates="business", uselist=False)
    location: Mapped[Optional["BusinessLocation"]] = relationship(back_populates="business", uselist=False)
    contact_channels: Mapped[list["ContactChannel"]] = relationship(back_populates="business")
    brand_story: Mapped[Optional["BrandStory"]] = relationship(back_populates="business", uselist=False)


class BrandIdentity(Base):
    __tablename__ = "brand_identities"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    business_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("businesses.id"), nullable=False, unique=True)
    display_font: Mapped[str] = mapped_column(Text, nullable=False)
    body_font: Mapped[str] = mapped_column(Text, nullable=False)
    primary_accent_color: Mapped[str] = mapped_column(CHAR(7), nullable=False)
    registered_mark: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    business: Mapped[Business] = relationship(back_populates="brand_identity")


class BusinessLocation(Base):
    __tablename__ = "business_locations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    business_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("businesses.id"), nullable=False, unique=True)
    city: Mapped[str] = mapped_column(Text, nullable=False)
    state: Mapped[str] = mapped_column(CHAR(2), nullable=False)
    display_label: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    business: Mapped[Business] = relationship(back_populates="location")


class ContactChannel(Base):
    __tablename__ = "contact_channels"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    business_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("businesses.id"), nullable=False)
    channel_type: Mapped[ContactChannelType] = mapped_column(
        SAEnum(ContactChannelType, name="contact_channel_type", create_type=False),
        nullable=False,
    )
    placement: Mapped[ContactChannelPlacement] = mapped_column(
        SAEnum(ContactChannelPlacement, name="contact_channel_placement", create_type=False),
        nullable=False,
    )
    value: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    business: Mapped[Business] = relationship(back_populates="contact_channels")


class Person(Base):
    __tablename__ = "people"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    role_title: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class BrandStory(Base):
    __tablename__ = "brand_stories"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    business_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("businesses.id"), nullable=False, unique=True)
    founder_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("people.id"), nullable=False)
    founding_reason: Mapped[str] = mapped_column(Text, nullable=False)
    origin_narrative: Mapped[str] = mapped_column(Text, nullable=False)
    growth_narrative: Mapped[str] = mapped_column(Text, nullable=False)
    legacy_brand_reference: Mapped[Optional[str]] = mapped_column(Text)
    portrait_media_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("media_assets.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    business: Mapped[Business] = relationship(back_populates="brand_story")
    founder: Mapped[Person] = relationship(foreign_keys=[founder_id])
    portrait: Mapped[Optional[MediaAsset]] = relationship(foreign_keys=[portrait_media_id])
    honored_people: Mapped[list["BrandStoryPerson"]] = relationship(back_populates="brand_story")


class BrandStoryPerson(Base):
    __tablename__ = "brand_story_people"

    brand_story_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("brand_stories.id"), primary_key=True)
    person_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("people.id"), primary_key=True)
    story_role: Mapped[PersonStoryRole] = mapped_column(
        SAEnum(PersonStoryRole, name="person_story_role", create_type=False),
        nullable=False,
    )
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    brand_story: Mapped[BrandStory] = relationship(back_populates="honored_people")
    person: Mapped[Person] = relationship()


class ProductCategory(Base):
    __tablename__ = "product_categories"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    ui_label: Mapped[str] = mapped_column(Text, nullable=False)
    slug: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    products: Mapped[list["Product"]] = relationship(back_populates="category")


class Product(Base):
    __tablename__ = "products"
    __table_args__ = (UniqueConstraint("category_id", "name"), UniqueConstraint("category_id", "display_order"))

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    category_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("product_categories.id"), nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    price_amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    price_currency: Mapped[str] = mapped_column(CHAR(3), nullable=False, default="USD")
    unit_label: Mapped[str] = mapped_column(Text, nullable=False, default="Bunch")
    image_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("media_assets.id"), nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    category: Mapped[ProductCategory] = relationship(back_populates="products")
    image: Mapped[MediaAsset] = relationship()


class Service(Base):
    __tablename__ = "services"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    slug: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    title: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    presentations: Mapped[list["ServicePresentation"]] = relationship(back_populates="service")


class ServicePresentation(Base):
    __tablename__ = "service_presentations"
    __table_args__ = (UniqueConstraint("service_id", "page_id"), UniqueConstraint("page_id", "display_order"))

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    service_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("services.id"), nullable=False)
    page_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("pages.id"), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    display_order: Mapped[Optional[int]] = mapped_column(Integer)
    image_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("media_assets.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    service: Mapped[Service] = relationship(back_populates="presentations")
    page: Mapped[Page] = relationship()
    image: Mapped[Optional[MediaAsset]] = relationship()


class Promotion(Base):
    __tablename__ = "promotions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    business_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("businesses.id"), nullable=False)
    badge_label: Mapped[str] = mapped_column(Text, nullable=False)
    offer_text: Mapped[str] = mapped_column(Text, nullable=False)
    qualifier_label: Mapped[Optional[str]] = mapped_column(Text)
    discount_percent: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2))
    placement: Mapped[str] = mapped_column(Text, nullable=False, default="home_hero")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    starts_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    ends_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class ContentSection(Base):
    __tablename__ = "content_sections"
    __table_args__ = (UniqueConstraint("page_id", "section_key"), UniqueConstraint("page_id", "display_order"))

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    page_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("pages.id"), nullable=False)
    section_key: Mapped[str] = mapped_column(Text, nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)
    eyebrow: Mapped[Optional[str]] = mapped_column(Text)
    headline: Mapped[Optional[str]] = mapped_column(Text)
    body: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    page: Mapped[Page] = relationship(back_populates="content_sections")
    media_items: Mapped[list["ContentSectionMedia"]] = relationship(back_populates="content_section")
    call_to_actions: Mapped[list["ContentSectionCallToAction"]] = relationship(back_populates="content_section")


class ContentSectionMedia(Base):
    __tablename__ = "content_section_media"
    __table_args__ = (UniqueConstraint("content_section_id", "display_order"),)

    content_section_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("content_sections.id"), primary_key=True
    )
    media_asset_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("media_assets.id"), primary_key=True)
    media_role: Mapped[MediaRole] = mapped_column(
        SAEnum(MediaRole, name="media_role", create_type=False),
        nullable=False,
        default=MediaRole.other,
    )
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    content_section: Mapped[ContentSection] = relationship(back_populates="media_items")
    media_asset: Mapped[MediaAsset] = relationship()


class ContentSectionCallToAction(Base):
    __tablename__ = "content_section_call_to_actions"

    content_section_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("content_sections.id"), primary_key=True
    )
    call_to_action_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("call_to_actions.id"), primary_key=True)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    content_section: Mapped[ContentSection] = relationship(back_populates="call_to_actions")
    call_to_action: Mapped[CallToAction] = relationship()


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    event_type: Mapped[str] = mapped_column(Text, nullable=False)
    actor_subject: Mapped[str] = mapped_column(Text, nullable=False)
    actor_email: Mapped[Optional[str]] = mapped_column(Text)
    actor_roles: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False, default=list)
    resource_type: Mapped[Optional[str]] = mapped_column(Text)
    resource_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True))
    action: Mapped[str] = mapped_column(Text, nullable=False)
    outcome: Mapped[str] = mapped_column(Text, nullable=False)
    http_method: Mapped[Optional[str]] = mapped_column(Text)
    http_path: Mapped[Optional[str]] = mapped_column(Text)
    client_ip: Mapped[Optional[str]] = mapped_column(INET)
    user_agent: Mapped[Optional[str]] = mapped_column(Text)
    request_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True))
    metadata_json: Mapped[dict] = mapped_column("metadata", JSONB, nullable=False, default=dict)
