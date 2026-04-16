from fastapi import APIRouter

from app.api.v1.movie_router import router as movie_router
from app.core.config import settings

api_router = APIRouter(prefix=settings.api_prefix)
api_router.include_router(movie_router)
