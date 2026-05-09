from fastapi import APIRouter

from app.api.endpoints import auth, categories, dashboard, extensions


api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(categories.router)
api_router.include_router(dashboard.router)
api_router.include_router(extensions.router)
