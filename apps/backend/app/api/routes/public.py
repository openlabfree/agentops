from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.api import (
    AboutPagePayload,
    BrandStory,
    Business,
    GalleryPagePayload,
    HealthResponse,
    HomePagePayload,
    NavigationItemList,
    PagePayload,
    PageSummaryList,
    Product,
    ProductCategoryList,
    ProductList,
    Promotion,
    ServiceWithPresentation,
    ServiceWithPresentationList,
    SiteLayout,
)
from app.services import (
    BadRequestError,
    CatalogService,
    ContentService,
    NotFoundError,
    PageService,
    ServiceCatalogService,
    SiteService,
)
from app.utils.page_keys import PageKey, VALID_PAGE_KEYS

router = APIRouter()


def _not_found(message: str) -> JSONResponse:
    return JSONResponse(status_code=404, content={"code": "NOT_FOUND", "message": message})


def _bad_request(message: str) -> JSONResponse:
    return JSONResponse(status_code=400, content={"code": "BAD_REQUEST", "message": message})


@router.get("/health", response_model=HealthResponse)
def get_health() -> HealthResponse:
    return HealthResponse()


@router.get("/site-layout", response_model=SiteLayout)
def get_site_layout(db: Session = Depends(get_db)) -> SiteLayout | JSONResponse:
    try:
        return SiteService(db).get_site_layout()
    except NotFoundError as exc:
        return _not_found(exc.message)


@router.get("/navigation-items", response_model=NavigationItemList)
def list_navigation_items(
    include_inactive: bool = Query(default=False, alias="includeInactive"),
    db: Session = Depends(get_db),
) -> NavigationItemList:
    return SiteService(db).list_navigation_items(include_inactive=include_inactive)


@router.get("/pages", response_model=PageSummaryList)
def list_pages(db: Session = Depends(get_db)) -> PageSummaryList:
    return PageService(db).list_pages()


@router.get("/pages/{page_key}", response_model=PagePayload)
def get_page_by_key(page_key: str, db: Session = Depends(get_db)) -> PagePayload | JSONResponse:
    if page_key not in VALID_PAGE_KEYS:
        return _not_found(f"Page '{page_key}' not found")
    try:
        if page_key == "home":
            return PageService(db).get_home_page()
        if page_key == "about":
            return PageService(db).get_about_page()
        if page_key == "gallery":
            return PageService(db).get_gallery_page()
        return PageService(db).get_page_payload(page_key)  # type: ignore[arg-type]
    except NotFoundError as exc:
        return _not_found(exc.message)


@router.get("/home", response_model=HomePagePayload)
def get_home_page(db: Session = Depends(get_db)) -> HomePagePayload | JSONResponse:
    try:
        return PageService(db).get_home_page()
    except NotFoundError as exc:
        return _not_found(exc.message)


@router.get("/about", response_model=AboutPagePayload)
def get_about_page(db: Session = Depends(get_db)) -> AboutPagePayload | JSONResponse:
    try:
        return PageService(db).get_about_page()
    except NotFoundError as exc:
        return _not_found(exc.message)


@router.get("/gallery", response_model=GalleryPagePayload)
def get_gallery_page(db: Session = Depends(get_db)) -> GalleryPagePayload | JSONResponse:
    try:
        return PageService(db).get_gallery_page()
    except NotFoundError as exc:
        return _not_found(exc.message)


@router.get("/product-categories", response_model=ProductCategoryList)
def list_product_categories(
    include_inactive: bool = Query(default=False, alias="includeInactive"),
    db: Session = Depends(get_db),
) -> ProductCategoryList:
    return CatalogService(db).list_categories(include_inactive=include_inactive)


@router.get("/product-categories/{category_id}/products", response_model=ProductList)
def list_products_by_category(
    category_id: UUID,
    include_inactive: bool = Query(default=False, alias="includeInactive"),
    db: Session = Depends(get_db),
) -> ProductList | JSONResponse:
    try:
        return CatalogService(db).list_products_by_category(
            category_id,
            include_inactive=include_inactive,
        )
    except NotFoundError as exc:
        return _not_found(exc.message)


@router.get("/products", response_model=ProductList)
def list_products(
    category_id: UUID | None = Query(default=None, alias="categoryId"),
    include_inactive: bool = Query(default=False, alias="includeInactive"),
    db: Session = Depends(get_db),
) -> ProductList:
    return CatalogService(db).list_products(
        category_id=category_id,
        include_inactive=include_inactive,
    )


@router.get("/products/{product_id}", response_model=Product)
def get_product(product_id: UUID, db: Session = Depends(get_db)) -> Product | JSONResponse:
    try:
        return CatalogService(db).get_product(product_id)
    except NotFoundError as exc:
        return _not_found(exc.message)


@router.get("/services", response_model=ServiceWithPresentationList)
def list_services(
    page_key: str | None = Query(default=None, alias="pageKey"),
    db: Session = Depends(get_db),
) -> ServiceWithPresentationList | JSONResponse:
    try:
        parsed_key: PageKey | None = page_key  # type: ignore[assignment]
        return ServiceCatalogService(db).list_services(page_key=parsed_key)
    except BadRequestError as exc:
        return _bad_request(exc.message)
    except NotFoundError as exc:
        return _not_found(exc.message)


@router.get("/services/{service_id}", response_model=ServiceWithPresentation)
def get_service(
    service_id: UUID,
    page_key: str | None = Query(default=None, alias="pageKey"),
    db: Session = Depends(get_db),
) -> ServiceWithPresentation | JSONResponse:
    try:
        parsed_key: PageKey | None = page_key  # type: ignore[assignment]
        return ServiceCatalogService(db).get_service(service_id, page_key=parsed_key)
    except BadRequestError as exc:
        return _bad_request(exc.message)
    except NotFoundError as exc:
        return _not_found(exc.message)


@router.get("/promotions/active", response_model=Promotion)
def get_active_promotion(db: Session = Depends(get_db)) -> Promotion | JSONResponse:
    try:
        return ContentService(db).get_active_promotion()
    except NotFoundError as exc:
        return _not_found(exc.message)


@router.get("/brand-story", response_model=BrandStory)
def get_brand_story(db: Session = Depends(get_db)) -> BrandStory | JSONResponse:
    try:
        return ContentService(db).get_brand_story()
    except NotFoundError as exc:
        return _not_found(exc.message)


@router.get("/business", response_model=Business)
def get_business(db: Session = Depends(get_db)) -> Business | JSONResponse:
    try:
        return ContentService(db).get_business()
    except NotFoundError as exc:
        return _not_found(exc.message)
