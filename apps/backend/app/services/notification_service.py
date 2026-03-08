from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import Notification, NotificationType


async def create_notification(
    db: AsyncSession,
    user_id: int,
    notification_type: NotificationType,
    title: str,
    message: str,
    document_id: Optional[int] = None,
) -> Notification:
    notification = Notification(
        user_id=user_id,
        document_id=document_id,
        notification_type=notification_type,
        title=title,
        message=message,
    )
    db.add(notification)
    await db.flush()
    return notification


async def get_user_notifications(
    db: AsyncSession,
    user_id: int,
    page: int = 1,
    page_size: int = 20,
    unread_only: bool = False,
) -> tuple[list[Notification], int, int]:
    query = select(Notification).where(Notification.user_id == user_id)

    if unread_only:
        query = query.where(Notification.is_read == False)  # noqa

    unread_count = (
        await db.execute(
            select(func.count()).where(Notification.user_id == user_id, Notification.is_read == False)  # noqa
        )
    ).scalar_one()

    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar_one()

    query = query.order_by(Notification.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    notifications = list(result.scalars().all())

    return notifications, total, unread_count


async def mark_notification_read(db: AsyncSession, notification_id: int, user_id: int) -> Optional[Notification]:
    from datetime import datetime, timezone

    result = await db.execute(
        select(Notification).where(Notification.id == notification_id, Notification.user_id == user_id)
    )
    notification = result.scalar_one_or_none()
    if notification:
        notification.is_read = True
        notification.read_at = datetime.now(timezone.utc)
        await db.flush()
    return notification


async def mark_all_read(db: AsyncSession, user_id: int) -> int:
    from datetime import datetime, timezone
    from sqlalchemy import update

    result = await db.execute(
        update(Notification)
        .where(Notification.user_id == user_id, Notification.is_read == False)  # noqa
        .values(is_read=True, read_at=datetime.now(timezone.utc))
    )
    return result.rowcount
