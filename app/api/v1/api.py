from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    alerts,
    dashboard,
    family,
    rescue_requests,
    safe_routes,
)

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(alerts.router, prefix="/alerts", tags=["alerts"])
api_router.include_router(rescue_requests.router, prefix="/rescue-requests", tags=["rescue-requests"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
api_router.include_router(safe_routes.router, prefix="/safe-routes", tags=["safe-routes"])
api_router.include_router(family.router, prefix="/family", tags=["family"])
