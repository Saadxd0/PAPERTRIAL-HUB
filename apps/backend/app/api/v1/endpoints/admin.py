from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import require_roles
from app.db.session import get_db
from app.models.audit_log import AuditAction
from app.models.user import User, UserRole
from app.schemas.user import UserAdminUpdate, UserResponse
from app.services.audit_service import create_audit_log
from app.services.user_service import get_user_by_id, list_users, update_user

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/users", response_model=list[UserResponse])
async def list_all_users(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    skip: int = 0,
    limit: int = 50,
):
    return await list_users(db, skip=skip, limit=limit)


@router.patch("/users/{user_id}", response_model=UserResponse)
async def admin_update_user(
    user_id: int,
    update_data: UserAdminUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    user = await get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user = await update_user(db, user, update_data)
    await create_audit_log(
        db, AuditAction.ADMIN_USER_UPDATED,
        f"Admin '{current_user.username}' updated user '{user.username}'",
        user_id=current_user.id,
        metadata=update_data.model_dump(exclude_unset=True),
    )
    return user
