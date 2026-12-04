"""Quên và đặt lại mật khẩu (Story 17)."""
from sqlalchemy.orm import Session

from config.settings import settings
from schemas.auth import ForgotPasswordIn, ForgotPasswordOut, MessageOut, ResetPasswordIn
from services import tokenService


def forgot_password(db: Session, data: ForgotPasswordIn) -> ForgotPasswordOut:
    raw_token = tokenService.request_password_reset(db, data.email)
    return ForgotPasswordOut(
        message=f"Đã tạo liên kết đặt lại mật khẩu (hiệu lực {settings.RESET_PASSWORD_MINUTES} phút, dùng 1 lần).",
        reset_token=raw_token,
        reset_url=f"reset-password.html?token={raw_token}",
        expires_minutes=settings.RESET_PASSWORD_MINUTES,
    )


def reset_password(db: Session, data: ResetPasswordIn) -> MessageOut:
    tokenService.reset_password(db, data.token, data.new_password)
    return MessageOut(message="Đặt lại mật khẩu thành công, hãy đăng nhập bằng mật khẩu mới")
