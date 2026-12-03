"""Quản lý lưu trữ tệp tải lên (CV PDF/DOCX, ảnh đại diện ứng viên, logo công ty, bản sao CV)."""
import shutil
import uuid
from pathlib import Path

from fastapi import UploadFile

from config.settings import BASE_DIR
from services.errors import AppError

UPLOAD_ROOT = BASE_DIR / "uploads"

CV_MAX_BYTES = 5 * 1024 * 1024      # 5 MB
IMAGE_MAX_BYTES = 2 * 1024 * 1024   # 2 MB

ALLOWED_CV_EXTS = {".pdf", ".docx"}
ALLOWED_CV_MIMES = {
    ".pdf": {"application/pdf", "application/x-pdf"},
    ".docx": {
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/octet-stream",
        "application/zip",
    },
}

ALLOWED_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
ALLOWED_IMAGE_MIMES = {"image/png", "image/jpeg", "image/jpg", "image/webp"}


def ensure_upload_dirs() -> None:
    """Đảm bảo thư mục uploads và các thư mục con tồn tại."""
    for sub in ("cvs", "avatars", "logos", "snapshots"):
        (UPLOAD_ROOT / sub).mkdir(parents=True, exist_ok=True)


def _read_limited(file: UploadFile, max_bytes: int) -> bytes:
    data = file.file.read(max_bytes + 1)
    if not data:
        raise AppError(400, "Tệp tải lên rỗng")
    if len(data) > max_bytes:
        limit_mb = max_bytes // (1024 * 1024)
        raise AppError(400, f"Dung lượng tệp vượt quá giới hạn {limit_mb}MB")
    return data


def save_cv_file(file: UploadFile) -> tuple[str, str, int]:
    """Lưu file CV (PDF/DOCX). Trả về (relative_path, mime_type, file_size)."""
    ensure_upload_dirs()
    filename = file.filename or ""
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_CV_EXTS:
        raise AppError(400, "Chỉ hỗ trợ tệp CV định dạng .pdf hoặc .docx")

    content_type = (file.content_type or "").lower()
    if content_type and content_type not in ALLOWED_CV_MIMES[ext]:
        raise AppError(400, "Loại tệp (MIME type) không hợp lệ cho CV")

    data = _read_limited(file, CV_MAX_BYTES)

    # Kiểm tra magic bytes để tránh giả mạo đuôi file
    if ext == ".pdf" and not data.startswith(b"%PDF"):
        raise AppError(400, "Nội dung tệp không phải PDF hợp lệ")
    if ext == ".docx" and not data.startswith(b"PK"):
        raise AppError(400, "Nội dung tệp không phải DOCX hợp lệ")

    stored_name = f"{uuid.uuid4().hex}{ext}"
    dest = UPLOAD_ROOT / "cvs" / stored_name
    dest.write_bytes(data)

    canonical_mime = (
        "application/pdf"
        if ext == ".pdf"
        else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    return f"cvs/{stored_name}", canonical_mime, len(data)


def save_image_file(file: UploadFile, subdir: str) -> str:
    """Lưu ảnh (avatar hoặc logo). Trả về URL công khai /uploads/{subdir}/{filename}."""
    if subdir not in ("avatars", "logos"):
        raise ValueError("subdir không hợp lệ")
    ensure_upload_dirs()

    filename = file.filename or ""
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_IMAGE_EXTS:
        raise AppError(400, "Chỉ hỗ trợ ảnh định dạng .png, .jpg, .jpeg hoặc .webp")

    content_type = (file.content_type or "").lower()
    if content_type and content_type not in ALLOWED_IMAGE_MIMES:
        raise AppError(400, "Loại tệp ảnh không hợp lệ")

    data = _read_limited(file, IMAGE_MAX_BYTES)
    stored_name = f"{uuid.uuid4().hex}{ext}"
    dest = UPLOAD_ROOT / subdir / stored_name
    dest.write_bytes(data)
    return f"/uploads/{subdir}/{stored_name}"


def resolve_upload_path(relative_path: str) -> Path:
    """Giải quyết đường dẫn tuyệt đối an toàn bên trong UPLOAD_ROOT."""
    target = (UPLOAD_ROOT / relative_path).resolve()
    root = UPLOAD_ROOT.resolve()
    if root not in target.parents and target != root:
        raise AppError(400, "Đường dẫn tệp không hợp lệ")
    return target


def copy_cv_snapshot(source_rel_path: str) -> str:
    """Tạo bản sao CV tại thời điểm ứng tuyển vào thư mục snapshots/."""
    ensure_upload_dirs()
    src = resolve_upload_path(source_rel_path)
    if not src.is_file():
        raise AppError(404, "Tệp CV gốc không còn tồn tại trên máy chủ")
    ext = src.suffix.lower() or ".pdf"
    stored_name = f"{uuid.uuid4().hex}{ext}"
    dest = UPLOAD_ROOT / "snapshots" / stored_name
    shutil.copy2(src, dest)
    return f"snapshots/{stored_name}"


def delete_file(relative_path: str | None) -> None:
    """Xóa tệp đã lưu nếu nằm trong UPLOAD_ROOT."""
    if not relative_path:
        return
    clean = relative_path.lstrip("/")
    if clean.startswith("uploads/"):
        clean = clean[len("uploads/"):]
    try:
        target = resolve_upload_path(clean)
        if target.is_file():
            target.unlink()
    except AppError:
        pass
