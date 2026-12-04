// ==========================================================================
// NOTIFICATION CENTER MODULE (Sprint 4: TRIS-99, 103, 107, 111)
// ==========================================================================

let notiCache = [];
let notiUnreadCount = 0;
let notiPollTimer = null;

const NOTI_ICON_MAP = {
  APPLICATION_STATUS: { icon: "fa-file-circle-check", color: "blue" },
  NEW_APPLICATION: { icon: "fa-user-plus", color: "green" },
  APPLICATION_PENDING: { icon: "fa-hourglass-half", color: "yellow" },
  JOB_EXPIRING: { icon: "fa-calendar-xmark", color: "red" },
  JOB_APPROVED: { icon: "fa-circle-check", color: "green" },
  JOB_REJECTED: { icon: "fa-circle-xmark", color: "red" },
  SYSTEM: { icon: "fa-shield-halved", color: "blue" },
};

function formatRelativeTime(isoStr) {
  if (!isoStr) return "";
  const dt = new Date(isoStr);
  if (isNaN(dt.getTime())) return isoStr;
  const diffSec = Math.floor((Date.now() - dt.getTime()) / 1000);
  if (diffSec < 60) return "Vừa xong";
  if (diffSec < 3600) return Math.floor(diffSec / 60) + " phút trước";
  if (diffSec < 86400) return Math.floor(diffSec / 3600) + " giờ trước";
  return dt.toLocaleDateString("vi-VN") + " " + dt.toLocaleTimeString("vi-VN", { hour: "2-digit", minute: "2-digit" });
}

function initNotificationCenter(containerId = "notificationBellWrap") {
  const wrap = document.getElementById(containerId);
  if (!wrap || !getToken()) return;

  wrap.innerHTML = `
    <div class="noti-wrapper" id="notiWrapper">
      <button type="button" class="noti-bell-btn" id="notiBellBtn" title="Trung tâm thông báo">
        <i class="fa-regular fa-bell"></i>
        <span class="noti-badge hidden" id="notiBadge">0</span>
      </button>
      <div class="noti-dropdown" id="notiDropdown">
        <div class="noti-dropdown-header">
          <div class="noti-dropdown-title">
            <i class="fa-solid fa-bell" style="color: var(--primary);"></i>
            <span>Thông báo</span>
          </div>
          <button type="button" class="noti-mark-all-btn" id="notiMarkAllBtn">
            <i class="fa-solid fa-check-double"></i> Đọc tất cả
          </button>
        </div>
        <div class="noti-list" id="notiList">
          <div class="noti-empty">Đang tải thông báo...</div>
        </div>
      </div>
    </div>
  `;

  const bellBtn = document.getElementById("notiBellBtn");
  const dropdown = document.getElementById("notiDropdown");
  const markAllBtn = document.getElementById("notiMarkAllBtn");

  bellBtn?.addEventListener("click", async (e) => {
    e.stopPropagation();
    const isOpen = dropdown.classList.toggle("show");
    if (isOpen) {
      await loadNotifications();
    }
  });

  dropdown?.addEventListener("click", (e) => e.stopPropagation());

  document.addEventListener("click", () => {
    dropdown?.classList.remove("show");
  });

  markAllBtn?.addEventListener("click", async () => {
    try {
      await api("/api/notifications/read-all", { method: "PATCH" });
      notiCache = notiCache.map((n) => ({ ...n, is_read: true }));
      updateUnreadBadge(0);
      renderNotificationList();
    } catch (err) {
      console.warn("Lỗi đánh dấu đã đọc:", err.message);
    }
  });

  refreshUnreadCount();
  if (notiPollTimer) clearInterval(notiPollTimer);
  notiPollTimer = setInterval(refreshUnreadCount, 30000);
}

async function refreshUnreadCount() {
  if (!getToken()) return;
  try {
    const res = await api("/api/notifications/unread-count");
    updateUnreadBadge(res.unread_count || 0);
  } catch {
    // Im lặng khi mất kết nối tạm thời
  }
}

function updateUnreadBadge(count) {
  notiUnreadCount = Math.max(0, Number(count) || 0);
  const badge = document.getElementById("notiBadge");
  if (!badge) return;
  if (notiUnreadCount > 0) {
    badge.textContent = notiUnreadCount > 99 ? "99+" : String(notiUnreadCount);
    badge.classList.remove("hidden");
  } else {
    badge.classList.add("hidden");
  }
}

async function loadNotifications() {
  const listEl = document.getElementById("notiList");
  if (!listEl) return;
  try {
    const data = await api("/api/notifications?limit=25");
    notiCache = data.items || [];
    updateUnreadBadge(data.unread_count || 0);
    renderNotificationList();
  } catch (err) {
    listEl.innerHTML = `<div class="noti-empty" style="color: var(--danger);">Lỗi tải thông báo: ${escapeHtml(err.message)}</div>`;
  }
}

function renderNotificationList() {
  const listEl = document.getElementById("notiList");
  if (!listEl) return;

  if (!notiCache.length) {
    listEl.innerHTML = `
      <div class="noti-empty">
        <i class="fa-regular fa-bell-slash" style="font-size: 1.6rem; color: var(--text-light); margin-bottom: 6px; display: block;"></i>
        Bạn chưa có thông báo nào.
      </div>
    `;
    return;
  }

  listEl.innerHTML = notiCache
    .map((n) => {
      const cfg = NOTI_ICON_MAP[n.type] || { icon: "fa-bell", color: "blue" };
      return `
        <button type="button" class="noti-item ${n.is_read ? "" : "unread"}" onclick="handleNotificationClick(${n.id})">
          <div class="noti-icon ${cfg.color}">
            <i class="fa-solid ${cfg.icon}"></i>
          </div>
          <div class="noti-body">
            <div class="noti-title">${escapeHtml(n.title)}</div>
            ${n.content ? `<div class="noti-content">${escapeHtml(n.content)}</div>` : ""}
            <div class="noti-time">${formatRelativeTime(n.created_at)}</div>
          </div>
          ${n.is_read ? "" : '<span class="noti-unread-dot" title="Chưa đọc"></span>'}
        </button>
      `;
    })
    .join("");
}

async function handleNotificationClick(notiId) {
  const item = notiCache.find((n) => n.id === notiId);
  if (item && !item.is_read) {
    try {
      await api(`/api/notifications/${notiId}/read`, { method: "PATCH" });
      item.is_read = true;
      updateUnreadBadge(Math.max(0, notiUnreadCount - 1));
      renderNotificationList();
    } catch {
      // ignore
    }
  }

  document.getElementById("notiDropdown")?.classList.remove("show");
  if (!item) return;

  const user = getUser();
  const role = user?.role;
  let targetTab = "overview";
  if (item.type === "APPLICATION_STATUS" && role === "CANDIDATE") {
    targetTab = "applications";
  } else if (["NEW_APPLICATION", "APPLICATION_PENDING"].includes(item.type) && role === "RECRUITER") {
    targetTab = "candidate-apps";
  } else if (["JOB_EXPIRING", "JOB_APPROVED", "JOB_REJECTED", "SYSTEM"].includes(item.type) && role === "RECRUITER") {
    targetTab = "manage-jobs";
  } else if (role === "ADMIN") {
    if ((item.title || "").toLowerCase().includes("báo cáo vi phạm")) {
      targetTab = "system-logs";
    } else if (item.ref_type === "JOB") {
      targetTab = "moderate-jobs";
    }
  }

  if (typeof switchTab === "function") {
    switchTab(targetTab);
  } else {
    window.location.href = `dashboard.html#${targetTab}`;
  }
}
