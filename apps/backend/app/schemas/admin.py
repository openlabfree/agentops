from __future__ import annotations

from decimal import Decimal
from typing import Annotated
from uuid import UUID

from pydantic import ConfigDict, Field, HttpUrl, field_validator

from app.schemas.api import ApiModel


class WriteModel(ApiModel):
    model_config = ConfigDict(
        populate_by_name=True,
        extra="forbid",
    )


class ProductCreate(WriteModel):
    category_id: UUID
    name: str = Field(min_length=1, max_length=200)
    price_amount: Decimal = Field(ge=Decimal("0.01"))
    price_currency: str = Field(default="USD", min_length=3, max_length=3)
    unit_label: str = Field(default="Bunch", min_length=1)
    image_id: UUID
    display_order: int = Field(ge=1)
    is_active: bool = True

    @field_validator("name", "unit_label", mode="before")
    @classmethod
    def strip_strings(cls, value: str) -> str:
        if isinstance(value, str):
            value = value.strip()
        if not value:
            raise ValueError("Must not be empty")
        return value

    @field_validator("price_currency")
    @classmethod
    def validate_currency(cls, value: str) -> str:
        upper = value.upper()
        if not upper.isalpha() or len(upper) != 3:
            raise ValueError("Must be a 3-letter ISO 4217 currency code")
        return upper


class ProductUpdate(WriteModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    price_amount: Decimal | None = Field(default=None, ge=Decimal("0.01"))
    price_currency: str | None = Field(default=None, min_length=3, max_length=3)
    unit_label: str | None = Field(default=None, min_length=1)
    image_id: UUID | None = None
    display_order: int | None = Field(default=None, ge=1)
    is_active: bool | None = None

    @field_validator("name", "unit_label", mode="before")
    @classmethod
    def strip_optional_strings(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if isinstance(value, str):
            value = value.strip()
        if not value:
            raise ValueError("Must not be empty")
        return value

    @field_validator("price_currency")
    @classmethod
    def validate_currency(cls, value: str | None) -> str | None:
        if value is None:
            return None
        upper = value.upper()
        if not upper.isalpha() or len(upper) != 3:
            raise ValueError("Must be a 3-letter ISO 4217 currency code")
        return upper


class MediaAssetCreate(WriteModel):
    url: Annotated[str, Field(max_length=2048)]
    alt_text: str = Field(min_length=1, max_length=500)
    width: int | None = Field(default=None, ge=1)
    height: int | None = Field(default=None, ge=1)
    aspect_ratio: Decimal | None = None
    mime_type: str | None = None

    @field_validator("url")
    @classmethod
    def validate_url(cls, value: str) -> str:
        HttpUrl(value)
        return value

    @field_validator("alt_text", mode="before")
    @classmethod
    def strip_alt_text(cls, value: str) -> str:
        if isinstance(value, str):
            value = value.strip()
        if not value:
            raise ValueError("Must not be empty")
        return value


class PromotionCreate(WriteModel):
    badge_label: str = Field(min_length=1)
    offer_text: str = Field(min_length=1, max_length=500)
    qualifier_label: str | None = None
    discount_percent: Decimal | None = Field(default=None, ge=0, le=100)
    placement: str = "home_hero"
    is_active: bool = True
    starts_at: str | None = None
    ends_at: str | None = None


class PromotionUpdate(WriteModel):
    badge_label: str | None = Field(default=None, min_length=1)
    offer_text: str | None = Field(default=None, min_length=1, max_length=500)
    qualifier_label: str | None = None
    discount_percent: Decimal | None = Field(default=None, ge=0, le=100)
    placement: str | None = None
    is_active: bool | None = None
    starts_at: str | None = None
    ends_at: str | None = None


class ServicePresentationUpsert(WriteModel):
    page_key: str
    description: str = Field(min_length=1)
    display_order: int | None = Field(default=None, ge=1)
    image_id: UUID | None = None


class ContentSectionUpdate(WriteModel):
    eyebrow: str | None = None
    headline: str | None = Field(default=None, max_length=500)
    body: str | None = Field(default=None, max_length=10000)
    display_order: int | None = Field(default=None, ge=1)
