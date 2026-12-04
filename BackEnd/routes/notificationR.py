"""API Trung tâm thông báo & cảnh báo (TRIS-99, 103, 107, 111)."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from config.database import get_db
from middlewares.authMiddleware import get_current_user, require_roles
from models.role import ADMIN, RECRUITER
from models.user import User
from schemas.auth import MessageOut
from schemas.sprint4 import NotificationListOut, NotificationOut, UnreadCountOut
from services import notificationService

router = APIRouter(prefix="/api/notifications", tags=["Thông báo & Cảnh báo"])


@router.get("", response_model=NotificationListOut)
def list_my_notifications(
    unread_only: bool = False,
    limit: int = Query(default=30, ge=1, le=500),
    keyword: str | None = Query(default=None, max_length=200),
    show_all: bool = False,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Lấy danh sách thông báo của người dùng đang đăng nhập."""
    items, unread_count, total = notificationService.list_notifications(
        db, user, unread_only=unread_only, limit=limit, keyword=keyword, show_all=show_all
    )
    return NotificationListOut(
        items=[NotificationOut.from_notification(n) for n in items],
        unread_count=unread_count,
        total=total,
    )


@router.get("/unread-count", response_model=UnreadCountOut)
def get_unread_count(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Đếm số thông báo chưa đọc (dùng cho badge chuông thông báo)."""
    return UnreadCountOut(unread_count=notificationService.get_unread_count(db, user))


@router.patch("/read-all", response_model=MessageOut)
def mark_all_as_read(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Đánh dấu tất cả thông báo là đã đọc."""
    count = notificationService.mark_all_read(db, user)
    return MessageOut(message=f"Đã đánh dấu đã đọc {count} thông báo")


@router.patch("/{noti_id}/read", response_model=NotificationOut)
def mark_one_as_read(
    noti_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Đánh dấu một thông báo là đã đọc."""
    return NotificationOut.from_notification(notificationService.mark_read(db, user, noti_id))


@router.post("/check-alerts", response_model=MessageOut)
def trigger_recruiter_alerts(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER, ADMIN)),
):
    """Quét và tạo cảnh báo tin sắp hết hạn / hồ sơ quá hạn."""
    if user.role.code == ADMIN:
        cnt = notificationService.generate_all_alerts(db)
    else:
        cnt = notificationService.generate_recruiter_alerts(db, user)
    return MessageOut(message=f"Đã kiểm tra và tạo {cnt} cảnh báo mới")
