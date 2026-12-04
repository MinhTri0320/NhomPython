// ==========================================================================
// DASHBOARD SHELL & RBAC ROUTER (Sprint 1 & 2)
// ==========================================================================

let currentUser = null;
let currentTab = "overview";

// Cấu hình menu sidebar theo từng vai trò (Role-Based Access Control)
const ROLE_MENUS = {
  CANDIDATE: [
    { id: "overview", label: "Tổng quan", icon: "fa-gauge-high" },
    { id: "profile", label: "Hồ sơ cá nhân & CV", icon: "fa-id-card" },
    { id: "applications", label: "Việc đã ứng tuyển", icon: "fa-paper-plane" },
    { id: "saved-jobs", label: "Việc làm đã lưu", icon: "fa-bookmark" },
  ],
  RECRUITER: [
    { id: "overview", label: "Tổng quan tuyển dụng", icon: "fa-chart-pie" },
    { id: "manage-jobs", label: "Quản lý tin tuyển dụng", icon: "fa-list-check" },
    { id: "candidate-apps", label: "Hồ sơ ứng viên", icon: "fa-users" },
    { id: "company-profile", label: "Thông tin công ty", icon: "fa-building" },
  ],
  ADMIN: [
    { id: "overview", label: "Tổng quan hệ thống", icon: "fa-chart-line" },
    { id: "moderate-jobs", label: "Quản lý & duyệt tin", icon: "fa-shield-halved" },
    { id: "manage-users", label: "Quản lý người dùng", icon: "fa-users-gear" },
    { id: "manage-catalog", label: "Ngành nghề & Địa điểm", icon: "fa-tags" },
    { id: "system-logs", label: "Xử lý vi phạm & Cảnh báo", icon: "fa-triangle-exclamation" },
  ]
};

// Mở / đóng modal dùng chung (#appModal)
function openAppModal(titleHtml, bodyHtml, maxWidth = "640px") {
  const modal = document.getElementById("appModal");
  const content = document.getElementById("appModalContent");
  const titleEl = document.getElementById("appModalTitle");
  const bodyEl = document.getElementById("appModalBody");
  if (!modal || !content || !titleEl || !bodyEl) return;

  content.style.maxWidth = maxWidth;
  titleEl.innerHTML = titleHtml;
  bodyEl.innerHTML = bodyHtml;
  modal.classList.add("show");
}

function closeAppModal() {
  document.getElementById("appModal")?.classList.remove("show");
}

// Khởi chạy Dashboard
async function initDashboard() {
  if (!getToken()) {
    window.location.href = "login.html";
    return;
  }

  try {
    currentUser = await api("/api/auth/me");
    localStorage.setItem("user", JSON.stringify(currentUser));
  } catch (err) {
    clearSession();
    window.location.href = "login.html";
    return;
  }

  // Cập nhật thông tin Header & Sidebar
  const initial = (currentUser.full_name || "U").charAt(0).toUpperCase();
  document.getElementById("topAvatar").textContent = initial;
  document.getElementById("sideAvatar").textContent = initial;
  document.getElementById("topUserName").textContent = currentUser.full_name;
  document.getElementById("sideUserName").textContent = currentUser.full_name;
  document.getElementById("sideUserEmail").textContent = currentUser.email;

  const roleBadgeClass =
    currentUser.role === "ADMIN"
      ? "badge-danger"
      : currentUser.role === "RECRUITER"
        ? "badge-warning"
        : "badge-primary";
  const roleName = ROLE_NAMES[currentUser.role] || currentUser.role;

  const topRoleEl = document.getElementById("topUserRole");
  topRoleEl.className = "badge " + roleBadgeClass;
  topRoleEl.textContent = roleName;

  if (!currentUser.email_verified) {
    document.getElementById("verifyBox").classList.remove("hidden");
  }

  buildSidebarMenu(currentUser.role);
  if (typeof initNotificationCenter === "function") {
    initNotificationCenter("notificationBellWrap");
  }

  const hash = window.location.hash.replace("#", "");
  switchTab(hash || "overview");
}

function buildSidebarMenu(role) {
  const menuContainer = document.getElementById("sidebarMenu");
  menuContainer.innerHTML = "";

  const items = ROLE_MENUS[role] || ROLE_MENUS.CANDIDATE;
  items.forEach((item) => {
    const li = document.createElement("li");
    li.innerHTML = `
      <button class="sidebar-menu-btn" data-tab="${item.id}" id="tabBtn_${item.id}">
        <i class="fa-solid ${item.icon}"></i>
        <span>${item.label}</span>
      </button>
    `;
    li.querySelector("button").addEventListener("click", () => switchTab(item.id));
    menuContainer.appendChild(li);
  });
}

function switchTab(tabId) {
  currentTab = tabId;
  window.location.hash = tabId;

  document.querySelectorAll(".sidebar-menu-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.getAttribute("data-tab") === tabId);
  });

  const content = document.getElementById("dashboardContent");
  const viewTitle = document.getElementById("viewTitle");
  const viewSubtitle = document.getElementById("viewSubtitle");
  const viewActions = document.getElementById("viewActions");
  viewActions.innerHTML = "";

  if (currentUser.role === "ADMIN") {
    renderAdminViews(tabId, content, viewTitle, viewSubtitle, viewActions);
  } else if (currentUser.role === "RECRUITER") {
    renderRecruiterViews(tabId, content, viewTitle, viewSubtitle, viewActions);
  } else {
    renderCandidateViews(tabId, content, viewTitle, viewSubtitle, viewActions);
  }
}

document.getElementById("resendBtn")?.addEventListener("click", async () => {
  const box = document.getElementById("verifyMsg");
  try {
    const data = await api("/api/auth/resend-verification", { method: "POST" });
    showMessage(box, data.message || "Đã gửi lại email xác thực!", true);
  } catch (err) {
    showMessage(box, err.message, false);
  }
});

document.getElementById("logoutBtn")?.addEventListener("click", logout);

// Đóng modal khi click ra nền mờ
document.getElementById("appModal")?.addEventListener("click", (e) => {
  if (e.target.id === "appModal") closeAppModal();
});

document.addEventListener("DOMContentLoaded", initDashboard);
