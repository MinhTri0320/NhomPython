// ==========================================================================
// API CLIENT & AUTHENTICATION MANAGER (Sprint 1 & 2 - FrontEnd)
// ==========================================================================

const API_URL = "http://127.0.0.1:8000";

// Tên hiển thị các vai trò trong hệ thống
const ROLE_NAMES = {
  CANDIDATE: "Ứng viên",
  RECRUITER: "Nhà tuyển dụng",
  ADMIN: "Quản trị viên"
};

// Trạng thái ứng tuyển (Sprint 3: TRIS-83, TRIS-87, TRIS-95)
const APP_STATUS_NAMES = {
  SUBMITTED: { label: "Đã nộp", badge: "badge-primary" },
  VIEWED: { label: "NTD đã xem", badge: "badge-warning" },
  INTERVIEW: { label: "Mời phỏng vấn", badge: "badge-primary" },
  HIRED: { label: "Trúng tuyển", badge: "badge-success" },
  REJECTED: { label: "Từ chối", badge: "badge-danger" },
  WITHDRAWN: { label: "Đã rút đơn", badge: "badge-neutral" }
};

// Trạng thái tin tuyển dụng (Sprint 2: TRIS-47, TRIS-51, TRIS-59)
const JOB_STATUS_NAMES = {
  DRAFT: { label: "Bản nháp", badge: "badge-neutral" },
  PENDING: { label: "Chờ duyệt", badge: "badge-warning" },
  APPROVED: { label: "Đang hiển thị", badge: "badge-success" },
  REJECTED: { label: "Bị từ chối", badge: "badge-danger" },
  HIDDEN: { label: "Đang ẩn", badge: "badge-neutral" },
  CLOSED: { label: "Đã đóng", badge: "badge-danger" }
};

// Hình thức làm việc
const JOB_TYPE_NAMES = {
  FULL_TIME: "Toàn thời gian",
  PART_TIME: "Bán thời gian",
  INTERN: "Thực tập",
  CONTRACT: "Hợp đồng",
  FREELANCE: "Tự do (Freelance)"
};

// Mức độ kỹ năng (TRIS-35)
const SKILL_LEVEL_NAMES = {
  BEGINNER: { label: "Cơ bản", badge: "badge-neutral" },
  INTERMEDIATE: { label: "Trung bình", badge: "badge-primary" },
  ADVANCED: { label: "Thành thạo", badge: "badge-success" },
  EXPERT: { label: "Chuyên gia", badge: "badge-warning" }
};

// Loại yêu cầu công việc (TRIS-55)
const REQ_TYPE_NAMES = {
  SKILL: "Kỹ năng",
  EXPERIENCE: "Kinh nghiệm",
  DEGREE: "Bằng cấp",
  LANGUAGE: "Ngoại ngữ",
  OTHER: "Khác"
};

// Giới tính
const GENDER_NAMES = {
  MALE: "Nam",
  FEMALE: "Nữ",
  OTHER: "Khác"
};

// Quản lý phiên làm việc (localStorage khi Ghi nhớ đăng nhập, sessionStorage khi không chọn)
function getSessionStorage() {
  if (localStorage.getItem("token") || localStorage.getItem("refresh_token")) {
    return localStorage;
  }
  if (sessionStorage.getItem("token") || sessionStorage.getItem("refresh_token")) {
    return sessionStorage;
  }
  return localStorage;
}

function isRememberedSession() {
  if (localStorage.getItem("token") || localStorage.getItem("refresh_token")) {
    return true;
  }
  if (sessionStorage.getItem("token") || sessionStorage.getItem("refresh_token")) {
    return false;
  }
  return true;
}

function saveSession(data, remember = null) {
  const useLocal = remember === null ? isRememberedSession() : Boolean(remember);
  const target = useLocal ? localStorage : sessionStorage;
  const other = useLocal ? sessionStorage : localStorage;

  other.removeItem("token");
  other.removeItem("refresh_token");
  other.removeItem("user");

  if (data.access_token) target.setItem("token", data.access_token);
  if (data.refresh_token) target.setItem("refresh_token", data.refresh_token);
  if (data.user) target.setItem("user", JSON.stringify(data.user));
}

function saveUser(user) {
  if (!user) return;
  getSessionStorage().setItem("user", JSON.stringify(user));
}

function clearSession() {
  localStorage.removeItem("token");
  localStorage.removeItem("refresh_token");
  localStorage.removeItem("user");
  sessionStorage.removeItem("token");
  sessionStorage.removeItem("refresh_token");
  sessionStorage.removeItem("user");
}

function getToken() {
  return localStorage.getItem("token") || sessionStorage.getItem("token");
}

function getRefreshToken() {
  return localStorage.getItem("refresh_token") || sessionStorage.getItem("refresh_token");
}

function getUser() {
  try {
    const raw = localStorage.getItem("user") || sessionStorage.getItem("user");
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

function isLoggedIn() {
  return !!getToken();
}

function hasRole(role) {
  const u = getUser();
  return u && u.role === role;
}

// Kiểm tra quyền truy cập trang
function requireAuth(allowedRoles = []) {
  const token = getToken();
  const user = getUser();
  if (!token || !user) {
    window.location.href = "login.html";
    return false;
  }
  if (allowedRoles.length > 0 && !allowedRoles.includes(user.role)) {
    alert("Bạn không có quyền truy cập trang này!");
    window.location.href = "dashboard.html";
    return false;
  }
  return true;
}

// Đăng xuất: gửi yêu cầu thu hồi refresh token tới BackEnd và xóa storage
async function logout() {
  const rt = getRefreshToken();
  if (rt) {
    try {
      await fetch(API_URL + "/api/auth/logout", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh_token: rt }),
      });
    } catch (e) {
      // Dù mất kết nối BackEnd vẫn xóa phiên ở client
    }
  }
  clearSession();
  window.location.href = "login.html";
}

function errorText(data, status) {
  if (data && typeof data.detail === "string") return data.detail;
  if (data && Array.isArray(data.detail)) return data.detail.map((d) => d.msg).join("; ");
  return "Lỗi máy chủ (" + status + ")";
}

// Tự động làm mới access token khi hết hạn (HTTP 401)
let refreshing = null;
function tryRefresh() {
  const rt = getRefreshToken();
  if (!rt) return Promise.resolve(false);
  if (!refreshing) {
    refreshing = (async () => {
      try {
        const res = await fetch(API_URL + "/api/auth/refresh", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ refresh_token: rt }),
        });
        if (!res.ok) return false;
        saveSession(await res.json());
        return true;
      } catch (e) {
        return false;
      } finally {
        refreshing = null;
      }
    })();
  }
  return refreshing;
}

const NO_REFRESH_PATHS = ["/api/auth/login", "/api/auth/refresh"];

// Hàm gọi API trung tâm (hỗ trợ cả JSON và FormData upload file)
async function api(path, options = {}, canRetry = true) {
  const isFormData = options.body instanceof FormData;
  const headers = { ...(options.headers || {}) };
  if (!isFormData && !headers["Content-Type"]) {
    headers["Content-Type"] = "application/json";
  }
  const token = getToken();
  if (token) headers.Authorization = "Bearer " + token;

  let res;
  try {
    res = await fetch(API_URL + path, { ...options, headers });
  } catch (e) {
    throw new Error("Không kết nối được BackEnd (FastAPI: http://127.0.0.1:8000). Hãy đảm bảo server đang chạy!");
  }

  // Access token hết hạn -> thử làm mới bằng refresh token rồi thử lại
  if (res.status === 401 && canRetry && token && !NO_REFRESH_PATHS.includes(path)) {
    if (await tryRefresh()) {
      return api(path, options, false);
    }
  }

  let data = null;
  try {
    data = await res.json();
  } catch (e) {
    // Không có phản hồi JSON
  }

  if (!res.ok) {
    throw new Error(errorText(data, res.status));
  }
  return data;
}

// Tải xuống file có xác thực (dùng cho CV PDF/DOCX)
async function apiDownload(path, filename = "download", canRetry = true) {
  const headers = {};
  const token = getToken();
  if (token) headers.Authorization = "Bearer " + token;

  let res;
  try {
    res = await fetch(API_URL + path, { headers });
  } catch (e) {
    throw new Error("Không kết nối được BackEnd!");
  }

  if (res.status === 401 && canRetry && token) {
    if (await tryRefresh()) {
      return apiDownload(path, filename, false);
    }
  }

  if (!res.ok) {
    let data = null;
    try { data = await res.json(); } catch {}
    throw new Error(errorText(data, res.status));
  }

  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

// Xem trực tiếp file (PDF mở tab mới, DOCX tự tải về) có xác thực JWT
async function apiViewBlob(path, filename = "cv.pdf", canRetry = true) {
  const headers = {};
  const token = getToken();
  if (token) headers.Authorization = "Bearer " + token;

  let res;
  try {
    res = await fetch(API_URL + path, { headers });
  } catch (e) {
    throw new Error("Không kết nối được BackEnd!");
  }

  if (res.status === 401 && canRetry && token) {
    if (await tryRefresh()) {
      return apiViewBlob(path, filename, false);
    }
  }

  if (!res.ok) {
    let data = null;
    try { data = await res.json(); } catch {}
    throw new Error(errorText(data, res.status));
  }

  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  if (blob.type === "application/pdf" || (filename && filename.toLowerCase().endsWith(".pdf"))) {
    window.open(url, "_blank");
    setTimeout(() => URL.revokeObjectURL(url), 60000);
  } else {
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }
}

// Tiện ích hiển thị thông báo
function showMessage(el, text, ok = true) {
  if (!el) return;
  el.textContent = text;
  el.className = "msg " + (ok ? "ok" : "error");
  el.style.display = "flex";
}

function getQueryParam(name) {
  return new URLSearchParams(window.location.search).get(name);
}

function escapeHtml(text) {
  if (text === null || text === undefined) return "";
  const map = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;" };
  return text.toString().replace(/[&<>"']/g, (m) => map[m]);
}

// Định dạng tiền tệ VND (ví dụ: 15,000,000 VNĐ)
function formatCurrency(num) {
  if (!num) return "Thỏa thuận";
  return new Intl.NumberFormat("vi-VN", { style: "currency", currency: "VND" }).format(num);
}

// Định dạng khoảng lương (triệu VNĐ)
function formatSalaryRange(minVal, maxVal) {
  if (!minVal && !maxVal) return "Thỏa thuận";
  const fmt = (v) => v >= 1000000 ? (v / 1000000).toFixed(v % 1000000 === 0 ? 0 : 1) + " triệu" : formatCurrency(v);
  if (minVal && maxVal) return fmt(minVal) + " - " + fmt(maxVal);
  if (minVal) return "Từ " + fmt(minVal);
  return "Đến " + fmt(maxVal);
}

// Định dạng ngày hiển thị (DD/MM/YYYY)
function formatDate(dateStr) {
  if (!dateStr) return "";
  try {
    const d = new Date(dateStr);
    if (isNaN(d.getTime())) return dateStr;
    return d.toLocaleDateString("vi-VN");
  } catch {
    return dateStr;
  }
}

// Định dạng dung lượng file
function formatFileSize(bytes) {
  if (!bytes) return "0 B";
  if (bytes < 1024) return bytes + " B";
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " KB";
  return (bytes / (1024 * 1024)).toFixed(2) + " MB";
}

// Trả về URL đầy đủ cho ảnh tĩnh upload ở BackEnd
function resolveMediaUrl(url) {
  if (!url) return "";
  if (url.startsWith("http://") || url.startsWith("https://")) return url;
  return API_URL + url;
}

// Render ảnh đại diện vào phần tử .user-avatar (nếu chưa có ảnh thì hiện chữ cái đầu)
function renderUserAvatar(el, fullName, avatarUrl) {
  if (!el) return;
  const initial = (fullName || "U").charAt(0).toUpperCase();
  if (avatarUrl) {
    el.innerHTML = `<img src="${escapeHtml(resolveMediaUrl(avatarUrl))}" alt="${escapeHtml(initial)}">`;
  } else {
    el.textContent = initial;
  }
}

// Popup xác nhận / thông báo nhỏ gọn dùng chung toàn hệ thống
function ensureAppConfirmModal() {
  let overlay = document.getElementById("appConfirmModal");
  if (!overlay) {
    overlay = document.createElement("div");
    overlay.id = "appConfirmModal";
    overlay.className = "confirm-modal-overlay";
    overlay.setAttribute("role", "dialog");
    overlay.setAttribute("aria-modal", "true");
    overlay.innerHTML = `
      <div class="confirm-modal-box">
        <div class="confirm-modal-icon primary" id="appConfirmIcon">
          <i class="fa-solid fa-circle-question"></i>
        </div>
        <h3 class="confirm-modal-title" id="appConfirmTitle">Xác nhận thao tác</h3>
        <p class="confirm-modal-message" id="appConfirmMessage"></p>
        <div class="confirm-modal-actions">
          <button type="button" class="btn btn-secondary" id="appConfirmCancelBtn">Hủy</button>
          <button type="button" class="btn btn-primary" id="appConfirmOkBtn">Xác nhận</button>
        </div>
      </div>
    `;
    document.body.appendChild(overlay);
  }
  return overlay;
}

function showConfirmDialog({
  title = "Xác nhận thao tác",
  message = "",
  confirmText = "Xác nhận",
  cancelText = "Hủy",
  variant = "primary",
  icon = "fa-circle-question",
} = {}) {
  return new Promise((resolve) => {
    const overlay = ensureAppConfirmModal();
    const iconWrap = document.getElementById("appConfirmIcon");
    const titleEl = document.getElementById("appConfirmTitle");
    const msgEl = document.getElementById("appConfirmMessage");
    const cancelBtn = document.getElementById("appConfirmCancelBtn");
    const okBtn = document.getElementById("appConfirmOkBtn");

    const allowedVariants = ["primary", "danger", "warning", "success"];
    const v = allowedVariants.includes(variant) ? variant : "primary";

    iconWrap.className = `confirm-modal-icon ${v}`;
    iconWrap.innerHTML = `<i class="fa-solid ${escapeHtml(icon)}"></i>`;
    titleEl.textContent = title;
    msgEl.textContent = message;

    cancelBtn.classList.remove("hidden");
    cancelBtn.textContent = cancelText;
    okBtn.className = `btn btn-${v}`;
    okBtn.textContent = confirmText;

    let settled = false;
    const cleanup = (result) => {
      if (settled) return;
      settled = true;
      overlay.classList.remove("show");
      document.removeEventListener("keydown", onKeyDown);
      overlay.removeEventListener("click", onOverlayClick);
      cancelBtn.removeEventListener("click", onCancel);
      okBtn.removeEventListener("click", onOk);
      resolve(result);
    };

    const onCancel = () => cleanup(false);
    const onOk = () => cleanup(true);
    const onOverlayClick = (e) => {
      if (e.target === overlay) cleanup(false);
    };
    const onKeyDown = (e) => {
      if (e.key === "Escape") cleanup(false);
    };

    cancelBtn.addEventListener("click", onCancel);
    okBtn.addEventListener("click", onOk);
    overlay.addEventListener("click", onOverlayClick);
    document.addEventListener("keydown", onKeyDown);

    overlay.classList.add("show");
    (v === "danger" ? cancelBtn : okBtn).focus();
  });
}

function showAlertDialog({
  title = "Thông báo",
  message = "",
  buttonText = "Đóng",
  variant = "danger",
  icon = "fa-circle-exclamation",
} = {}) {
  return new Promise((resolve) => {
    const overlay = ensureAppConfirmModal();
    const iconWrap = document.getElementById("appConfirmIcon");
    const titleEl = document.getElementById("appConfirmTitle");
    const msgEl = document.getElementById("appConfirmMessage");
    const cancelBtn = document.getElementById("appConfirmCancelBtn");
    const okBtn = document.getElementById("appConfirmOkBtn");

    const allowedVariants = ["primary", "danger", "warning", "success"];
    const v = allowedVariants.includes(variant) ? variant : "danger";

    iconWrap.className = `confirm-modal-icon ${v}`;
    iconWrap.innerHTML = `<i class="fa-solid ${escapeHtml(icon)}"></i>`;
    titleEl.textContent = title;
    msgEl.textContent = message;

    cancelBtn.classList.add("hidden");
    okBtn.className = `btn btn-${v}`;
    okBtn.textContent = buttonText;

    let settled = false;
    const cleanup = () => {
      if (settled) return;
      settled = true;
      overlay.classList.remove("show");
      document.removeEventListener("keydown", onKeyDown);
      overlay.removeEventListener("click", onOverlayClick);
      okBtn.removeEventListener("click", onOk);
      resolve();
    };

    const onOk = () => cleanup();
    const onOverlayClick = (e) => {
      if (e.target === overlay) cleanup();
    };
    const onKeyDown = (e) => {
      if (e.key === "Escape") cleanup();
    };

    okBtn.addEventListener("click", onOk);
    overlay.addEventListener("click", onOverlayClick);
    document.addEventListener("keydown", onKeyDown);

    overlay.classList.add("show");
    okBtn.focus();
  });
}
