from fastapi import APIRouter
from .auth import router as auth_router
from .channels import router as channels_router
from .metrics import router as metrics_router
from .analytics import router as analytics_router
from .platforms import router as platforms_router
from .insights import router as insights_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(channels_router)
api_router.include_router(metrics_router)
api_router.include_router(analytics_router)
api_router.include_router(platforms_router)
api_router.include_router(insights_router)
