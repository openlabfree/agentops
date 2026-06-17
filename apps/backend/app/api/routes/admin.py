from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from auth_proxy import AuthContext

from app.auth.deps import get_request_id, require_permission
from app.db.session import get_db
from app.repositories.admin import ConflictError
from app.schemas import admin as admin_schemas
from app.schemas import api as schemas
from app.services.admin import (
    AdminCatalogService,
    AdminContentService,
    AdminMediaService,
    AdminServiceCatalogService,
)
from app.services.audit import AuditService
from app.services.catalog import BadRequestError, NotFoundError

router = APIRouter(prefix="/admin", tags=["Admin"])


def _not_found(message: str) -> JSONResponse:
    return JSONResponse(status_code=404, content={"code": "NOT_FOUND", "message": message})


def _bad_request(message: str) -> JSONResponse:
    return JSONResponse(status_code=400, content={"code": "BAD_REQUEST", "message": message})


def _conflict(message: str) -> JSONResponse:
    return JSONResponse(status_code=409, content={"code": "CONFLICT", "message": message})


@router.get("/products", response_model=schemas.ProductList)
def admin_list_products(
    include_inactive: bool = Query(default=False, alias="includeInactive"),
    db: Session = Depends(get_db),
    _auth: AuthContext = Depends(require_permission("catalog:read")),
) -> schemas.ProductList:
    return AdminCatalogService(db).list_products(include_inactive=include_inactive)


@router.get("/products/{product_id}", response_model=schemas.Product)
def admin_get_product(
    product_id: UUID,
    db: Session = Depends(get_db),
    _auth: AuthContext = Depends(require_permission("catalog:read")),
) -> schemas.Product | JSONResponse:
    try:
        return AdminCatalogService(db).get_product(product_id)
    except NotFoundError as exc:
        return _not_found(exc.message)


@router.post("/products", response_model=schemas.Product, status_code=201)
def admin_create_product(
    payload: admin_schemas.ProductCreate,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_permission("catalog:write")),
) -> schemas.Product | JSONResponse:
    service = AdminCatalogService(db)
    audit = AuditService(db)
    try:
        product = service.create_product(payload)
    except BadRequestError as exc:
        audit.log_failure(
            request=request,
            auth=auth,
            event_type="product.created",
            action="create",
            resource_type="product",
            metadata={"error": exc.message},
        )
        return _bad_request(exc.message)
    except ConflictError as exc:
        audit.log_failure(
            request=request,
            auth=auth,
            event_type="product.created",
            action="create",
            resource_type="product",
            metadata={"error": exc.message},
        )
        return _conflict(exc.message)

    audit.log_success(
        request=request,
        auth=auth,
        event_type="product.created",
        action="create",
        resource_type="product",
        resource_id=product.id,
        request_id=get_request_id(request),
        metadata={"name": product.name},
    )
    return product


@router.patch("/products/{product_id}", response_model=schemas.Product)
def admin_update_product(
    product_id: UUID,
    payload: admin_schemas.ProductUpdate,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_permission("catalog:write")),
) -> schemas.Product | JSONResponse:
    service = AdminCatalogService(db)
    audit = AuditService(db)
    try:
        product = service.update_product(product_id, payload)
    except NotFoundError as exc:
        return _not_found(exc.message)
    except BadRequestError as exc:
        audit.log_failure(
            request=request,
            auth=auth,
            event_type="product.updated",
            action="update",
            resource_type="product",
            resource_id=product_id,
            metadata={"error": exc.message},
        )
        return _bad_request(exc.message)
    except ConflictError as exc:
        audit.log_failure(
            request=request,
            auth=auth,
            event_type="product.updated",
            action="update",
            resource_type="product",
            resource_id=product_id,
            metadata={"error": exc.message},
        )
        return _conflict(exc.message)

    audit.log_success(
        request=request,
        auth=auth,
        event_type="product.updated",
        action="update",
        resource_type="product",
        resource_id=product.id,
        request_id=get_request_id(request),
    )
    return product


@router.delete("/products/{product_id}", status_code=204, response_class=Response)
def admin_delete_product(
    product_id: UUID,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_permission("catalog:delete")),
) -> None:
    service = AdminCatalogService(db)
    audit = AuditService(db)
    try:
        service.delete_product(product_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": exc.message}) from exc

    audit.log_success(
        request=request,
        auth=auth,
        event_type="product.deleted",
        action="delete",
        resource_type="product",
        resource_id=product_id,
        request_id=get_request_id(request),
    )


@router.post("/media-assets", response_model=schemas.MediaAsset, status_code=201)
def admin_create_media_asset(
    payload: admin_schemas.MediaAssetCreate,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_permission("media:write")),
) -> schemas.MediaAsset | JSONResponse:
    service = AdminMediaService(db)
    audit = AuditService(db)
    try:
        asset = service.create_media_asset(payload)
    except BadRequestError as exc:
        audit.log_failure(
            request=request,
            auth=auth,
            event_type="upload.rejected",
            action="create",
            resource_type="media_asset",
            metadata={"error": exc.message},
        )
        return _bad_request(exc.message)

    audit.log_success(
        request=request,
        auth=auth,
        event_type="media_asset.created",
        action="create",
        resource_type="media_asset",
        resource_id=asset.id,
        request_id=get_request_id(request),
    )
    return asset


@router.put("/services/{service_id}/presentations", response_model=schemas.ServicePresentation)
def admin_upsert_service_presentation(
    service_id: UUID,
    payload: admin_schemas.ServicePresentationUpsert,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_permission("services:write")),
) -> schemas.ServicePresentation | JSONResponse:
    service = AdminServiceCatalogService(db)
    audit = AuditService(db)
    try:
        presentation, created = service.upsert_service_presentation(service_id, payload)
    except NotFoundError as exc:
        return _not_found(exc.message)
    except BadRequestError as exc:
        audit.log_failure(
            request=request,
            auth=auth,
            event_type="service_presentation.upserted",
            action="upsert",
            resource_type="service_presentation",
            metadata={"error": exc.message},
        )
        return _bad_request(exc.message)
    except ConflictError as exc:
        audit.log_failure(
            request=request,
            auth=auth,
            event_type="service_presentation.upserted",
            action="upsert",
            resource_type="service_presentation",
            metadata={"error": exc.message},
        )
        return _conflict(exc.message)

    response.status_code = 201 if created else 200
    audit.log_success(
        request=request,
        auth=auth,
        event_type="service_presentation.upserted",
        action="upsert",
        resource_type="service_presentation",
        resource_id=service_id,
        request_id=get_request_id(request),
        metadata={"pageKey": payload.page_key, "created": created},
    )
    return presentation


@router.post("/promotions", response_model=schemas.Promotion, status_code=201)
def admin_create_promotion(
    payload: admin_schemas.PromotionCreate,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_permission("promotions:write")),
) -> schemas.Promotion | JSONResponse:
    service = AdminContentService(db)
    audit = AuditService(db)
    try:
        promo = service.create_promotion(payload)
    except NotFoundError as exc:
        return _not_found(exc.message)
    except BadRequestError as exc:
        return _bad_request(exc.message)
    except ConflictError as exc:
        audit.log_failure(
            request=request,
            auth=auth,
            event_type="promotion.created",
            action="create",
            resource_type="promotion",
            metadata={"error": exc.message},
        )
        return _conflict(exc.message)

    audit.log_success(
        request=request,
        auth=auth,
        event_type="promotion.created",
        action="create",
        resource_type="promotion",
        resource_id=promo.id,
        request_id=get_request_id(request),
    )
    return promo


@router.patch("/promotions/{promotion_id}", response_model=schemas.Promotion)
def admin_update_promotion(
    promotion_id: UUID,
    payload: admin_schemas.PromotionUpdate,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_permission("promotions:write")),
) -> schemas.Promotion | JSONResponse:
    service = AdminContentService(db)
    audit = AuditService(db)
    try:
        promo = service.update_promotion(promotion_id, payload)
    except NotFoundError as exc:
        return _not_found(exc.message)
    except BadRequestError as exc:
        return _bad_request(exc.message)
    except ConflictError as exc:
        audit.log_failure(
            request=request,
            auth=auth,
            event_type="promotion.updated",
            action="update",
            resource_type="promotion",
            resource_id=promotion_id,
            metadata={"error": exc.message},
        )
        return _conflict(exc.message)

    audit.log_success(
        request=request,
        auth=auth,
        event_type="promotion.updated",
        action="update",
        resource_type="promotion",
        resource_id=promo.id,
        request_id=get_request_id(request),
    )
    return promo


@router.delete("/promotions/{promotion_id}", status_code=204, response_class=Response)
def admin_delete_promotion(
    promotion_id: UUID,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_permission("promotions:delete")),
) -> None:
    service = AdminContentService(db)
    audit = AuditService(db)
    try:
        service.delete_promotion(promotion_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": exc.message}) from exc

    audit.log_success(
        request=request,
        auth=auth,
        event_type="promotion.deleted",
        action="delete",
        resource_type="promotion",
        resource_id=promotion_id,
        request_id=get_request_id(request),
    )


@router.patch("/content-sections/{section_id}", response_model=schemas.ContentSection)
def admin_update_content_section(
    section_id: UUID,
    payload: admin_schemas.ContentSectionUpdate,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_permission("content:write")),
) -> schemas.ContentSection | JSONResponse:
    service = AdminContentService(db)
    audit = AuditService(db)
    try:
        section = service.update_content_section(section_id, payload)
    except NotFoundError as exc:
        return _not_found(exc.message)
    except BadRequestError as exc:
        audit.log_failure(
            request=request,
            auth=auth,
            event_type="content_section.updated",
            action="update",
            resource_type="content_section",
            resource_id=section_id,
            metadata={"error": exc.message},
        )
        return _bad_request(exc.message)
    except ConflictError as exc:
        audit.log_failure(
            request=request,
            auth=auth,
            event_type="content_section.updated",
            action="update",
            resource_type="content_section",
            resource_id=section_id,
            metadata={"error": exc.message},
        )
        return _conflict(exc.message)

    audit.log_success(
        request=request,
        auth=auth,
        event_type="content_section.updated",
        action="update",
        resource_type="content_section",
        resource_id=section.id,
        request_id=get_request_id(request),
    )
    return section
