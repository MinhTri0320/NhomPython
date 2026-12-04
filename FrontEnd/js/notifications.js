// ==========================================================================
// NOTIFICATION CENTER MODULE (Sprint 4: TRIS-99, 103, 107, 111)
// ==========================================================================

let notiCache = [];
let notiAllCache = [];
let notiAllMasterCache = [];
let notiUnreadCount = 0;
let notiTotalCount = 0;
let notiOverallTotalCount = 0;
let notiPollTimer = null;

let notiDropdownKeyword = "";
let notiDropdownDebounce = null;

let notiModalFilter = "all"; // "all" | "unread"
let notiModalSort = "desc"; // "desc" | "asc"
let notiModalKeyword = "";
let notiModalDebounce = null;
let notiModalInitialized = false;

const NOTI_ICON_MAP = {
  APPLICATION_STATUS: { icon: "fa-file-circle-check", color: "blue" },
  NEW_APPLICATION: { icon: "fa-user-plus", color: "green" },
  APPLICATION_PENDING: { icon: "fa-hourglass-half", color: "yellow" },
  JOB_EXPIRING: { icon: "fa-calendar-xmark", color: "red" },
  JOB_APPROVED: { icon: "fa-circle-check", color: "green" },
  JOB_REJECTED: { icon: "fa-circle-xmark", color: "red" },
  SYSTEM: { icon: "fa-shield-halved", color: "blue" },
};

function formatNotificationDateTime(isoStr) {
  if (!isoStr) return "";
  const dt = new Date(isoStr);
  if (isNaN(dt.getTime())) return String(isoStr);
  const dd = String(dt.getDate()).padStart(2, "0");
  const mm = String(dt.getMonth() + 1).padStart(2, "0");
  const yyyy = dt.getFullYear();
  const hh = String(dt.getHours()).padStart(2, "0");
  const min = String(dt.getMinutes()).padStart(2, "0");
  return `${dd}/${mm}/${yyyy} ${hh}:${min}`;
}

function formatRelativeTime(isoStr) {
  return formatNotificationDateTime(isoStr);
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
        <div class="noti-search-bar">
          <div class="noti-search-input-wrap">
            <i class="fa-solid fa-magnifying-glass noti-search-icon"></i>
            <input
              type="text"
              class="noti-search-input"
              id="notiDropdownSearch"
              placeholder="Tìm kiếm thông báo..."
              autocomplete="off"
            >
            <button type="button" class="noti-search-clear hidden" id="notiDropdownSearchClear" title="Xóa tìm kiếm">
              <i class="fa-solid fa-xmark"></i>
            </button>
          </div>
        </div>
        <div class="noti-list" id="notiList">
          <div class="noti-empty">Đang tải thông báo...</div>
        </div>
        <div class="noti-dropdown-footer">
          <button type="button" class="noti-view-all-btn" id="notiViewAllBtn">
            <i class="fa-solid fa-clock-rotate-left"></i>
            <span id="notiViewAllLabel">Xem tất cả thông báo</span>
          </button>
        </div>
      </div>
    </div>
  `;

  ensureAllNotificationsModal();

  const bellBtn = document.getElementById("notiBellBtn");
  const dropdown = document.getElementById("notiDropdown");
  const markAllBtn = document.getElementById("notiMarkAllBtn");
  const searchInput = document.getElementById("notiDropdownSearch");
  const searchClearBtn = document.getElementById("notiDropdownSearchClear");
  const viewAllBtn = document.getElementById("notiViewAllBtn");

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

  searchInput?.addEventListener("click", (e) => e.stopPropagation());
  searchInput?.addEventListener("input", () => {
    notiDropdownKeyword = searchInput.value.trim();
    if (searchClearBtn) {
      searchClearBtn.classList.toggle("hidden", !notiDropdownKeyword);
    }
    if (notiDropdownDebounce) clearTimeout(notiDropdownDebounce);
    notiDropdownDebounce = setTimeout(() => {
      loadNotifications();
    }, 250);
  });

  searchClearBtn?.addEventListener("click", (e) => {
    e.stopPropagation();
    if (notiDropdownDebounce) clearTimeout(notiDropdownDebounce);
    notiDropdownKeyword = "";
    if (searchInput) searchInput.value = "";
    searchClearBtn.classList.add("hidden");
    loadNotifications();
    searchInput?.focus();
  });

  markAllBtn?.addEventListener("click", async () => {
    await markAllNotificationsAsRead();
  });

  viewAllBtn?.addEventListener("click", async (e) => {
    e.stopPropagation();
    await openAllNotificationsModal();
  });

  refreshUnreadCount();
  if (notiPollTimer) clearInterval(notiPollTimer);
  notiPollTimer = setInterval(refreshUnreadCount, 30000);
}

function ensureAllNotificationsModal() {
  if (notiModalInitialized && document.getElementById("notiAllModal")) return;
  notiModalInitialized = true;

  if (!document.getElementById("notiAllModal")) {
    const modalEl = document.createElement("div");
    modalEl.id = "notiAllModal";
    modalEl.className = "noti-modal-overlay";
    modalEl.setAttribute("role", "dialog");
    modalEl.setAttribute("aria-modal", "true");
    modalEl.setAttribute("aria-labelledby", "notiModalHeading");
    modalEl.innerHTML = `
      <div class="noti-modal-box" id="notiModalBox">
        <div class="noti-modal-header">
          <div class="noti-modal-title-wrap">
            <div class="noti-modal-title-icon">
              <i class="fa-solid fa-bell"></i>
            </div>
            <div>
              <h3 class="noti-modal-title" id="notiModalHeading">
                Tất cả thông báo
                <span class="noti-modal-count-badge" id="notiModalTotalBadge">0</span>
              </h3>
              <div class="noti-modal-subtitle">Lịch sử toàn bộ thông báo theo ngày, tháng, năm và giờ phút</div>
            </div>
          </div>
          <div class="noti-modal-header-actions">
            <button type="button" class="noti-mark-all-btn" id="notiModalMarkAllBtn">
              <i class="fa-solid fa-check-double"></i> Đọc tất cả
            </button>
            <button type="button" class="modal-close" id="notiModalCloseBtn" title="Đóng">&times;</button>
          </div>
        </div>

        <div class="noti-modal-toolbar">
          <form class="noti-modal-search-form" id="notiModalSearchForm">
            <div class="noti-search-input-wrap noti-modal-search-wrap">
              <i class="fa-solid fa-magnifying-glass noti-search-icon"></i>
              <input
                type="text"
                class="noti-search-input"
                id="notiModalSearchInput"
                placeholder="Tìm kiếm theo tiêu đề, nội dung hoặc ngày giờ..."
                autocomplete="off"
              >
              <button type="button" class="noti-search-clear hidden" id="notiModalSearchClear" title="Xóa từ khóa">
                <i class="fa-solid fa-xmark"></i>
              </button>
            </div>
            <button type="submit" class="btn btn-primary btn-sm">
              <i class="fa-solid fa-magnifying-glass"></i> Tìm kiếm
            </button>
          </form>

          <div class="noti-modal-controls">
            <div class="noti-filter-group">
              <button type="button" class="noti-filter-btn active" id="notiFilterAll" data-filter="all">
                Tất cả
              </button>
              <button type="button" class="noti-filter-btn" id="notiFilterUnread" data-filter="unread">
                Chưa đọc
              </button>
            </div>
            <select class="noti-sort-select" id="notiModalSort" title="Sắp xếp theo thời gian">
              <option value="desc">Mới nhất trước</option>
              <option value="asc">Cũ nhất trước</option>
            </select>
          </div>
        </div>

        <div class="noti-modal-meta" id="notiModalMeta">Đang tải thông báo...</div>

        <div class="noti-modal-list" id="notiModalList">
          <div class="noti-empty">Đang tải danh sách thông báo...</div>
        </div>
      </div>
    `;
    document.body.appendChild(modalEl);
  }

  const modal = document.getElementById("notiAllModal");
  const modalBox = document.getElementById("notiModalBox");
  const closeBtn = document.getElementById("notiModalCloseBtn");
  const markAllBtn = document.getElementById("notiModalMarkAllBtn");
  const searchForm = document.getElementById("notiModalSearchForm");
  const searchInput = document.getElementById("notiModalSearchInput");
  const searchClearBtn = document.getElementById("notiModalSearchClear");
  const filterAllBtn = document.getElementById("notiFilterAll");
  const filterUnreadBtn = document.getElementById("notiFilterUnread");
  const sortSelect = document.getElementById("notiModalSort");

  modalBox?.addEventListener("click", (e) => e.stopPropagation());

  modal?.addEventListener("click", (e) => {
    if (e.target === modal) {
      closeAllNotificationsModal();
    }
  });

  closeBtn?.addEventListener("click", closeAllNotificationsModal);

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && modal?.classList.contains("show")) {
      closeAllNotificationsModal();
    }
  });

  markAllBtn?.addEventListener("click", async () => {
    await markAllNotificationsAsRead();
  });

  searchForm?.addEventListener("submit", (e) => {
    e.preventDefault();
    if (notiModalDebounce) clearTimeout(notiModalDebounce);
    notiModalKeyword = (searchInput?.value || "").trim();
    if (searchClearBtn)
      searchClearBtn.classList.toggle("hidden", !notiModalKeyword);
    loadAllNotifications();
  });

  searchInput?.addEventListener("input", () => {
    notiModalKeyword = searchInput.value.trim();
    if (searchClearBtn) {
      searchClearBtn.classList.toggle("hidden", !notiModalKeyword);
    }
    if (notiModalDebounce) clearTimeout(notiModalDebounce);
    notiModalDebounce = setTimeout(() => {
      loadAllNotifications();
    }, 250);
  });

  searchClearBtn?.addEventListener("click", () => {
    if (notiModalDebounce) clearTimeout(notiModalDebounce);
    notiModalKeyword = "";
    if (searchInput) searchInput.value = "";
    searchClearBtn.classList.add("hidden");
    loadAllNotifications();
    searchInput?.focus();
  });

  const setFilter = (nextFilter) => {
    notiModalFilter = nextFilter;
    filterAllBtn?.classList.toggle("active", nextFilter === "all");
    filterUnreadBtn?.classList.toggle("active", nextFilter === "unread");
    loadAllNotifications();
  };

  filterAllBtn?.addEventListener("click", () => setFilter("all"));
  filterUnreadBtn?.addEventListener("click", () => setFilter("unread"));

  sortSelect?.addEventListener("change", () => {
    notiModalSort = sortSelect.value === "asc" ? "asc" : "desc";
    renderAllNotificationsModal();
  });
}

async function openAllNotificationsModal() {
  ensureAllNotificationsModal();
  document.getElementById("notiDropdown")?.classList.remove("show");

  const modal = document.getElementById("notiAllModal");
  const modalSearchInput = document.getElementById("notiModalSearchInput");
  const modalSearchClear = document.getElementById("notiModalSearchClear");
  const filterAllBtn = document.getElementById("notiFilterAll");
  const filterUnreadBtn = document.getElementById("notiFilterUnread");
  const sortSelect = document.getElementById("notiModalSort");

  notiModalFilter = "all";
  notiModalSort = "desc";
  notiModalKeyword = notiDropdownKeyword || "";

  if (modalSearchInput) modalSearchInput.value = notiModalKeyword;
  if (modalSearchClear)
    modalSearchClear.classList.toggle("hidden", !notiModalKeyword);
  filterAllBtn?.classList.add("active");
  filterUnreadBtn?.classList.remove("active");
  if (sortSelect) sortSelect.value = "desc";

  modal?.classList.add("show");
  await loadAllNotifications();
}

function closeAllNotificationsModal() {
  document.getElementById("notiAllModal")?.classList.remove("show");
}

async function markAllNotificationsAsRead() {
  try {
    await api("/api/notifications/read-all", { method: "PATCH" });
    notiCache = notiCache.map((n) => ({ ...n, is_read: true }));
    notiAllCache = notiAllCache.map((n) => ({ ...n, is_read: true }));
    notiAllMasterCache = notiAllMasterCache.map((n) => ({
      ...n,
      is_read: true,
    }));
    updateUnreadBadge(0);
    renderNotificationList();
    if (document.getElementById("notiAllModal")?.classList.contains("show")) {
      renderAllNotificationsModal();
    }
  } catch (err) {
    console.warn("Lỗi đánh dấu đã đọc:", err.message);
  }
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

function updateViewAllFooterLabel() {
  const labelEl = document.getElementById("notiViewAllLabel");
  if (!labelEl) return;
  const count = notiOverallTotalCount || notiTotalCount;
  labelEl.textContent =
    count > 0 ? `Xem tất cả thông báo (${count})` : "Xem tất cả thông báo";
}

async function loadNotifications() {
  const listEl = document.getElementById("notiList");
  if (!listEl) return;
  try {
    const params = new URLSearchParams({ limit: "25" });
    if (notiDropdownKeyword) {
      params.set("keyword", notiDropdownKeyword);
    }
    const data = await api(`/api/notifications?${params.toString()}`);
    notiCache = data.items || [];
    notiTotalCount = data.total || 0;
    if (!notiDropdownKeyword) {
      notiOverallTotalCount = notiTotalCount;
    }
    updateUnreadBadge(data.unread_count || 0);
    updateViewAllFooterLabel();
    renderNotificationList();
  } catch (err) {
    listEl.innerHTML = `<div class="noti-empty" style="color: var(--danger);">Lỗi tải thông báo: ${escapeHtml(err.message)}</div>`;
  }
}

function renderNotificationList() {
  const listEl = document.getElementById("notiList");
  if (!listEl) return;

  if (!notiCache.length) {
    listEl.innerHTML = notiDropdownKeyword
      ? `
        <div class="noti-empty">
          <i class="fa-solid fa-magnifying-glass" style="font-size: 1.5rem; color: var(--text-light); margin-bottom: 6px; display: block;"></i>
          Không tìm thấy thông báo khớp "${escapeHtml(notiDropdownKeyword)}".
        </div>
      `
      : `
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
      const formattedTime = formatNotificationDateTime(n.created_at);
      return `
        <button type="button" class="noti-item ${n.is_read ? "" : "unread"}" onclick="handleNotificationClick(${n.id})">
          <div class="noti-icon ${cfg.color}">
            <i class="fa-solid ${cfg.icon}"></i>
          </div>
          <div class="noti-body">
            <div class="noti-title">${escapeHtml(n.title)}</div>
            ${n.content ? `<div class="noti-content">${escapeHtml(n.content)}</div>` : ""}
            <div class="noti-time">
              <i class="fa-regular fa-clock"></i> ${escapeHtml(formattedTime)}
            </div>
          </div>
          ${n.is_read ? "" : '<span class="noti-unread-dot" title="Chưa đọc"></span>'}
        </button>
      `;
    })
    .join("");
}

async function loadAllNotifications() {
  const listEl = document.getElementById("notiModalList");
  const metaEl = document.getElementById("notiModalMeta");
  if (!listEl) return;

  listEl.innerHTML = `<div class="noti-empty"><i class="fa-solid fa-spinner fa-spin"></i> Đang tải toàn bộ thông báo...</div>`;
  if (metaEl) metaEl.textContent = "Đang tải dữ liệu thông báo...";

  try {
    const params = new URLSearchParams({ show_all: "true" });
    if (notiModalFilter === "unread") {
      params.set("unread_only", "true");
    }
    if (notiModalKeyword) {
      params.set("keyword", notiModalKeyword);
    }

    const requests = [api(`/api/notifications?${params.toString()}`)];
    const shouldFetchMaster = notiModalKeyword && !notiAllMasterCache.length;
    if (shouldFetchMaster) {
      requests.push(api("/api/notifications?show_all=true"));
    }

    const [data, masterData] = await Promise.all(requests);
    const serverItems = data.items || [];

    if (!notiModalKeyword && notiModalFilter === "all") {
      notiAllMasterCache = serverItems.slice();
      notiOverallTotalCount = data.total || serverItems.length;
      updateViewAllFooterLabel();
    } else if (masterData) {
      notiAllMasterCache = masterData.items || [];
      notiOverallTotalCount = masterData.total || notiAllMasterCache.length;
      updateViewAllFooterLabel();
    }

    let mergedItems = serverItems;
    if (notiModalKeyword && notiAllMasterCache.length) {
      const kwLower = notiModalKeyword.toLowerCase();
      const dateMatched = notiAllMasterCache.filter((n) => {
        if (notiModalFilter === "unread" && n.is_read) return false;
        const dtText = formatNotificationDateTime(n.created_at).toLowerCase();
        const titleText = (n.title || "").toLowerCase();
        const contentText = (n.content || "").toLowerCase();
        return (
          dtText.includes(kwLower) ||
          titleText.includes(kwLower) ||
          contentText.includes(kwLower)
        );
      });

      const byId = new Map();
      serverItems.forEach((n) => byId.set(n.id, n));
      dateMatched.forEach((n) => {
        if (!byId.has(n.id)) byId.set(n.id, n);
      });
      mergedItems = Array.from(byId.values());
    }

    notiAllCache = mergedItems;
    updateUnreadBadge(data.unread_count || 0);
    renderAllNotificationsModal();
  } catch (err) {
    listEl.innerHTML = `<div class="noti-empty" style="color: var(--danger);">Lỗi tải thông báo: ${escapeHtml(err.message)}</div>`;
    if (metaEl) metaEl.textContent = "Không thể tải danh sách thông báo.";
  }
}

function renderAllNotificationsModal() {
  const listEl = document.getElementById("notiModalList");
  const metaEl = document.getElementById("notiModalMeta");
  const badgeEl = document.getElementById("notiModalTotalBadge");
  if (!listEl) return;

  const sorted = notiAllCache.slice().sort((a, b) => {
    const tA = a.created_at ? new Date(a.created_at).getTime() : 0;
    const tB = b.created_at ? new Date(b.created_at).getTime() : 0;
    if (tA !== tB) {
      return notiModalSort === "asc" ? tA - tB : tB - tA;
    }
    return notiModalSort === "asc" ? a.id - b.id : b.id - a.id;
  });

  if (badgeEl) {
    badgeEl.textContent = String(sorted.length);
  }

  if (metaEl) {
    if (notiModalKeyword) {
      metaEl.innerHTML = `Tìm thấy <strong>${sorted.length}</strong> thông báo cho "<strong>${escapeHtml(notiModalKeyword)}</strong>"${notiModalFilter === "unread" ? " (Chưa đọc)" : ""}`;
    } else if (notiModalFilter === "unread") {
      metaEl.innerHTML = `Hiển thị <strong>${sorted.length}</strong> thông báo chưa đọc`;
    } else {
      metaEl.innerHTML = `Hiển thị <strong>${sorted.length}</strong> thông báo từ trước đến nay`;
    }
  }

  if (!sorted.length) {
    listEl.innerHTML = `
      <div class="noti-empty" style="padding: 44px 16px;">
        <i class="fa-regular fa-bell-slash" style="font-size: 2rem; color: var(--text-light); margin-bottom: 10px; display: block;"></i>
        ${
          notiModalKeyword
            ? `Không tìm thấy thông báo nào phù hợp với từ khóa "${escapeHtml(notiModalKeyword)}".`
            : notiModalFilter === "unread"
              ? "Bạn đã đọc hết tất cả thông báo."
              : "Bạn chưa có thông báo nào từ trước đến nay."
        }
      </div>
    `;
    return;
  }

  listEl.innerHTML = sorted
    .map((n) => {
      const cfg = NOTI_ICON_MAP[n.type] || { icon: "fa-bell", color: "blue" };
      const formattedTime = formatNotificationDateTime(n.created_at);
      return `
        <button type="button" class="noti-modal-item ${n.is_read ? "" : "unread"}" onclick="handleNotificationClick(${n.id})">
          <div class="noti-icon ${cfg.color}">
            <i class="fa-solid ${cfg.icon}"></i>
          </div>
          <div class="noti-body">
            <div class="noti-modal-item-top">
              <div class="noti-title">${escapeHtml(n.title)}</div>
              <span class="noti-status-pill ${n.is_read ? "read" : "unread"}">
                ${n.is_read ? "Đã đọc" : "Chưa đọc"}
              </span>
            </div>
            ${n.content ? `<div class="noti-modal-content">${escapeHtml(n.content)}</div>` : ""}
            <div class="noti-time">
              <i class="fa-regular fa-clock"></i> ${escapeHtml(formattedTime)}
            </div>
          </div>
        </button>
      `;
    })
    .join("");
}

async function handleNotificationClick(notiId) {
  const item =
    notiCache.find((n) => n.id === notiId) ||
    notiAllCache.find((n) => n.id === notiId) ||
    notiAllMasterCache.find((n) => n.id === notiId);

  if (item && !item.is_read) {
    try {
      await api(`/api/notifications/${notiId}/read`, { method: "PATCH" });
      [notiCache, notiAllCache, notiAllMasterCache].forEach((list) => {
        const match = list.find((n) => n.id === notiId);
        if (match) match.is_read = true;
      });
      updateUnreadBadge(Math.max(0, notiUnreadCount - 1));
      renderNotificationList();
      if (document.getElementById("notiAllModal")?.classList.contains("show")) {
        renderAllNotificationsModal();
      }
    } catch {
      // ignore
    }
  }

  document.getElementById("notiDropdown")?.classList.remove("show");
  closeAllNotificationsModal();
  if (!item) return;

  const user = getUser();
  const role = user?.role;
  let targetTab = "overview";
  if (item.type === "APPLICATION_STATUS" && role === "CANDIDATE") {
    targetTab = "applications";
  } else if (
    ["NEW_APPLICATION", "APPLICATION_PENDING"].includes(item.type) &&
    role === "RECRUITER"
  ) {
    targetTab = "candidate-apps";
  } else if (
    ["JOB_EXPIRING", "JOB_APPROVED", "JOB_REJECTED", "SYSTEM"].includes(
      item.type,
    ) &&
    role === "RECRUITER"
  ) {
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
