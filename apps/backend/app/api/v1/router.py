from fastapi import APIRouter

from app.api.v1.endpoints import admin, audit, auth, comments, documents, notifications, workflow

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router)
api_router.include_router(documents.router)
api_router.include_router(workflow.router)
api_router.include_router(comments.router)
api_router.include_router(notifications.router)
api_router.include_router(audit.router)
api_router.include_router(admin.router)
