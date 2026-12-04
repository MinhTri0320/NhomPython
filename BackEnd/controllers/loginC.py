from sqlalchemy import select
from sqlalchemy.orm import Session

from models.candidateProfile import CandidateProfile
from models.company import Company
from models.role import CANDIDATE, RECRUITER
from models.user import User
from schemas.auth import ChangePasswordIn, LoginIn, MessageOut, RefreshIn, TokenOut, UpdateProfileIn, UserOut
from services import authService, tokenService
from services.security import create_access_token


def get_user_avatar(db: Session, user: User) -> str | None:
    """Lấy URL ảnh đại diện ứng viên hoặc logo công ty của nhà tuyển dụng."""
    role_code = user.role.code if user.role else ""
    if role_code == CANDIDATE:
        return db.scalar(select(CandidateProfile.avatar_url).where(CandidateProfile.user_id == user.id))
    if role_code == RECRUITER:
        return db.scalar(select(Company.logo_url).where(Company.owner_id == user.id))
    return None


def _build_token_out(db: Session, user: User, refresh_token: str) -> TokenOut:
    return TokenOut(
        access_token=create_access_token(user.id, user.role.code),
        refresh_token=refresh_token,
        user=UserOut.from_user(user, avatar_url=get_user_avatar(db, user)),
    )


def login_user(db: Session, data: LoginIn, ip: str | None, user_agent: str | None = None) -> TokenOut:
    user = authService.authenticate(db, data.email, data.password, ip)
    refresh = tokenService.issue_refresh_token(db, user, ip, user_agent)
    return _build_token_out(db, user, refresh)


def refresh_session(db: Session, data: RefreshIn, ip: str | None, user_agent: str | None = None) -> TokenOut:
    user, new_refresh = tokenService.rotate_refresh_token(db, data.refresh_token, ip, user_agent)
    return _build_token_out(db, user, new_refresh)


def logout_user(db: Session, data: RefreshIn) -> MessageOut:
    tokenService.revoke_refresh_token(db, data.refresh_token)
    return MessageOut(message="Đã đăng xuất")


def change_password_user(db: Session, user: User, data: ChangePasswordIn) -> MessageOut:
    authService.change_password(db, user, data.old_password, data.new_password)
    return MessageOut(message="Đổi mật khẩu thành công")


def update_user_profile(db: Session, user: User, data: UpdateProfileIn) -> UserOut:
    updated = authService.update_profile(db, user, data.full_name)
    return UserOut.from_user(updated, avatar_url=get_user_avatar(db, updated))


def get_me_out(db: Session, user: User) -> UserOut:
    return UserOut.from_user(user, avatar_url=get_user_avatar(db, user))
