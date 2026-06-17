from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.admin import router as admin_router
from app.api.routes.public import router as public_router
from app.config import settings

app = FastAPI(
    title="Sweet Flower Shop API",
    version="1.0.0",
    description="Our Blooms® REST API",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(public_router, prefix="/api/v1")
app.include_router(admin_router, prefix="/api/v1")


@app.get("/")
def root() -> dict[str, str]:
    return {"service": "sweet-flower-shop-api", "docs": "/docs"}
