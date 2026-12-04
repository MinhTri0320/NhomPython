// ==========================================================================
// ADMIN DASHBOARD MODULE (Sprint 1, 2 & Sprint 4: TRIS-59, 119, 123, 126, 130, 134)
// ==========================================================================

let adminJobFilterStatus = "PENDING";
let adminJobKeyword = "";
let adminJobsCache = [];
let adminUsersCache = [];
let adminCatalogCache = [];
let adminReportsCache = [];
let adminUserKeyword = "";
let adminUserRoleFilter = "";
let adminUserActiveFilter = "";
let adminCatalogSubTab = "categories"; // categories | locations
let adminReportFilterStatus = "OPEN";

async function renderAdminViews(tabId, container, title, subtitle, actions) {
  // ------------------------------------------------------------------
  // TRIS-126: QUẢN LÝ NGƯỜI DÙNG (XEM / KHÓA / MỞ / ĐỔI VAI TRÒ)
  // ------------------------------------------------------------------
  if (tabId === "manage-users") {
    title.textContent = "Quản lý người dùng hệ thống";
    subtitle.textContent = "Tìm kiếm, xem chi tiết, khóa/mở khóa tài khoản và phân quyền vai trò";
    actions.innerHTML = `
      <button class="btn btn-secondary btn-sm" onclick="switchTab('manage-users')">
        <i class="fa-solid fa-rotate"></i> Làm mới
      </button>
    `;

    container.innerHTML = `
      <div class="card">
        <div class="filter-bar" style="gap: 10px; flex-wrap: wrap;">
          <div class="d-flex gap-2" style="flex: 1; min-width: 240px; flex-wrap: wrap;">
            <input type="text" id="adminUserSearch" class="form-control" style="max-width: 260px; padding: 7px 12px;" placeholder="Tìm theo tên hoặc email..." value="${escapeHtml(adminUserKeyword)}">
            <select id="adminUserRoleSel" class="form-select" style="width: auto; padding: 7px 12px;">
              <option value="">Tất cả vai trò</option>
              <option value="CANDIDATE" ${adminUserRoleFilter === "CANDIDATE" ? "selected" : ""}>Ứng viên</option>
              <option value="RECRUITER" ${adminUserRoleFilter === "RECRUITER" ? "selected" : ""}>Nhà tuyển dụng</option>
              <option value="ADMIN" ${adminUserRoleFilter === "ADMIN" ? "selected" : ""}>Quản trị viên</option>
            </select>
            <select id="adminUserActiveSel" class="form-select" style="width: auto; padding: 7px 12px;">
              <option value="">Tất cả trạng thái</option>
              <option value="true" ${adminUserActiveFilter === "true" ? "selected" : ""}>Đang hoạt động</option>
              <option value="false" ${adminUserActiveFilter === "false" ? "selected" : ""}>Đã khóa</option>
            </select>
            <button class="btn btn-primary btn-sm" id="adminUserFilterBtn">
              <i class="fa-solid fa-magnifying-glass"></i> Lọc
            </button>
          </div>
          <div id="adminUserCount" style="font-size: 0.85rem; color: var(--text-muted);"></div>
        </div>

        <div class="table-responsive">
          <table id="userTable">
            <thead>
              <tr>
                <th>ID</th>
                <th>Họ tên</th>
                <th>Email</th>
                <th>Vai trò</th>
                <th>Trạng thái</th>
                <th>Thao tác</th>
              </tr>
            </thead>
            <tbody id="userTableBody">
              <tr><td colspan="6" class="text-center" style="padding: 24px;">Đang tải dữ liệu từ máy chủ...</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    `;

    const applyFilter = () => {
      adminUserKeyword = document.getElementById("adminUserSearch")?.value.trim() || "";
      adminUserRoleFilter = document.getElementById("adminUserRoleSel")?.value || "";
      adminUserActiveFilter = document.getElementById("adminUserActiveSel")?.value || "";
      switchTab("manage-users");
    };
    document.getElementById("adminUserFilterBtn")?.addEventListener("click", applyFilter);
    document.getElementById("adminUserSearch")?.addEventListener("keydown", (e) => {
      if (e.key === "Enter") applyFilter();
    });
    document.getElementById("adminUserRoleSel")?.addEventListener("change", applyFilter);
    document.getElementById("adminUserActiveSel")?.addEventListener("change", applyFilter);

    try {
      const qs = new URLSearchParams();
      if (adminUserKeyword) qs.set("keyword", adminUserKeyword);
      if (adminUserRoleFilter) qs.set("role", adminUserRoleFilter);
      if (adminUserActiveFilter) qs.set("is_active", adminUserActiveFilter);
      const qStr = qs.toString() ? "?" + qs.toString() : "";

      const users = await api("/api/admin/users" + qStr);
      adminUsersCache = users;
      const tbody = document.getElementById("userTableBody");
      const countEl = document.getElementById("adminUserCount");
      if (countEl) countEl.innerHTML = `Tìm thấy <strong>${users.length}</strong> người dùng`;
      tbody.innerHTML = "";

      if (users.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" class="text-center" style="padding: 24px;">Không tìm thấy người dùng phù hợp.</td></tr>';
        return;
      }

      users.forEach((u) => {
        const tr = document.createElement("tr");
        const roleBadge = u.role === "ADMIN" ? "badge-danger" : (u.role === "RECRUITER" ? "badge-warning" : "badge-primary");
        const activeBadge = u.is_active
          ? '<span class="badge badge-success">Hoạt động</span>'
          : '<span class="badge badge-danger">Đã khóa</span>';
        const isSelf = currentUser && currentUser.id === u.id;

        const actionHtml = isSelf
          ? `<button class="btn btn-secondary btn-sm" onclick="openUserDetailModal(${u.id})"><i class="fa-regular fa-eye"></i> Chi tiết</button>
             <span style="font-size: 0.78rem; color: var(--text-muted); margin-left: 6px;">(Chính bạn)</span>`
          : `<div class="d-flex gap-2" style="flex-wrap: wrap;">
               <button class="btn btn-secondary btn-sm" onclick="openUserDetailModal(${u.id})" title="Xem chi tiết">
                 <i class="fa-regular fa-eye"></i>
               </button>
               <button class="btn btn-outline btn-sm" onclick="openChangeRoleModal(${u.id})" title="Đổi vai trò">
                 <i class="fa-solid fa-user-tag"></i> Đổi vai trò
               </button>
               <button class="btn ${u.is_active ? 'btn-danger' : 'btn-success'} btn-sm" onclick="toggleUserStatus(${u.id})">
                 <i class="fa-solid ${u.is_active ? 'fa-lock' : 'fa-lock-open'}"></i> ${u.is_active ? 'Khóa' : 'Mở khóa'}
               </button>
             </div>`;

        tr.innerHTML = `
          <td><strong>#${u.id}</strong></td>
          <td><strong>${escapeHtml(u.full_name)}</strong></td>
          <td>${escapeHtml(u.email)}</td>
          <td><span class="badge ${roleBadge}">${ROLE_NAMES[u.role] || u.role}</span></td>
          <td>${activeBadge}</td>
          <td>${actionHtml}</td>
        `;
        tbody.appendChild(tr);
      });
    } catch (err) {
      document.getElementById("userTableBody").innerHTML = `
        <tr><td colspan="6" class="text-center" style="color: var(--danger)">Không thể tải dữ liệu: ${escapeHtml(err.message)}</td></tr>
      `;
    }
    return;
  }

  // ------------------------------------------------------------------
  // TRIS-130: QUẢN LÝ DANH MỤC NGÀNH NGHỀ & ĐỊA ĐIỂM
  // ------------------------------------------------------------------
  if (tabId === "manage-catalog") {
    title.textContent = "Quản lý Danh mục Ngành nghề & Địa điểm";
    subtitle.textContent = "Thêm, sửa, ẩn/hiện hoặc xóa danh mục dùng chung toàn hệ thống";
    actions.innerHTML = `
      <button class="btn btn-primary btn-sm" onclick="openCatalogModal('${adminCatalogSubTab}')">
        <i class="fa-solid fa-plus"></i> Thêm ${adminCatalogSubTab === "categories" ? "ngành nghề" : "địa điểm"}
      </button>
    `;

    container.innerHTML = `<div class="card text-center" style="padding: 36px;"><i class="fa-solid fa-spinner fa-spin"></i> Đang tải danh mục...</div>`;

    let items = [];
    try {
      const endpoint = adminCatalogSubTab === "categories" ? "/api/admin/categories" : "/api/admin/locations";
      items = await api(endpoint);
      adminCatalogCache = items;
    } catch (err) {
      container.innerHTML = `<div class="msg error" style="display:flex;">Không tải được danh mục: ${escapeHtml(err.message)}</div>`;
      return;
    }

    container.innerHTML = `
      <div class="subtab-bar">
        <button class="subtab-btn ${adminCatalogSubTab === "categories" ? "active" : ""}" onclick="adminCatalogSubTab='categories'; switchTab('manage-catalog')">
          <i class="fa-solid fa-layer-group"></i> Ngành nghề
        </button>
        <button class="subtab-btn ${adminCatalogSubTab === "locations" ? "active" : ""}" onclick="adminCatalogSubTab='locations'; switchTab('manage-catalog')">
          <i class="fa-solid fa-location-dot"></i> Địa điểm
        </button>
      </div>

      <div class="card">
        <div class="table-responsive">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Tên ${adminCatalogSubTab === "categories" ? "ngành nghề" : "địa điểm"}</th>
                <th>Slug</th>
                <th>Số tin sử dụng</th>
                <th>Trạng thái</th>
                <th>Thao tác</th>
              </tr>
            </thead>
            <tbody>
              ${items.length === 0
                ? '<tr><td colspan="6" class="text-center">Chưa có dữ liệu.</td></tr>'
                : items.map((it) => `
                  <tr>
                    <td><strong>#${it.id}</strong></td>
                    <td><strong>${escapeHtml(it.name)}</strong></td>
                    <td><code style="font-size:0.82rem; color: var(--secondary);">${escapeHtml(it.slug)}</code></td>
                    <td><span class="badge badge-primary">${it.job_count} tin</span></td>
                    <td>
                      <span class="badge ${it.is_active ? 'badge-success' : 'badge-neutral'}">
                        ${it.is_active ? 'Đang hiển thị' : 'Đang ẩn'}
                      </span>
                    </td>
                    <td>
                      <div class="d-flex gap-2">
                        <button class="btn btn-secondary btn-sm" onclick="openCatalogModal('${adminCatalogSubTab}', ${it.id})">
                          <i class="fa-solid fa-pen"></i> Sửa
                        </button>
                        <button class="btn btn-danger btn-sm" onclick="deleteCatalogItem('${adminCatalogSubTab}', ${it.id})" ${it.job_count > 0 ? 'disabled title="Đang có tin sử dụng, hãy dùng Sửa để Ẩn"' : ''}>
                          <i class="fa-solid fa-trash"></i>
                        </button>
                      </div>
                    </td>
                  </tr>
                `).join("")
              }
            </tbody>
          </table>
        </div>
      </div>
    `;
    return;
  }

  // ------------------------------------------------------------------
  // TRIS-59 & TRIS-134: QUẢN LÝ & PHÊ DUYỆT TIN TUYỂN DỤNG
  // ------------------------------------------------------------------
  if (tabId === "moderate-jobs") {
    title.textContent = "Quản lý & Phê duyệt tin tuyển dụng";
    subtitle.textContent = "Kiểm duyệt, ẩn, đóng hoặc xem toàn bộ tin tuyển dụng trên hệ thống";
    actions.innerHTML = `
      <button class="btn btn-secondary btn-sm" onclick="switchTab('moderate-jobs')">
        <i class="fa-solid fa-rotate"></i> Làm mới
      </button>
    `;

    container.innerHTML = `<div class="card text-center" style="padding: 36px;"><i class="fa-solid fa-spinner fa-spin"></i> Đang tải danh sách kiểm duyệt...</div>`;

    try {
      const qs = new URLSearchParams();
      if (adminJobFilterStatus) qs.set("status", adminJobFilterStatus);
      if (adminJobKeyword) qs.set("keyword", adminJobKeyword);
      const q = qs.toString() ? "?" + qs.toString() : "";
      adminJobsCache = await api("/api/admin/jobs" + q);
    } catch (err) {
      container.innerHTML = `<div class="msg error" style="display:flex;">Không tải được danh sách tin: ${escapeHtml(err.message)}</div>`;
      return;
    }

    const filterOpts = [
      { val: "PENDING", label: "Chờ duyệt (PENDING)" },
      { val: "", label: "Tất cả tin" },
      { val: "APPROVED", label: "Đã duyệt" },
      { val: "REJECTED", label: "Đã từ chối" },
      { val: "HIDDEN", label: "Đang ẩn" },
      { val: "CLOSED", label: "Đã đóng" },
    ];

    container.innerHTML = `
      <div class="card">
        <div class="filter-bar" style="gap: 10px; flex-wrap: wrap;">
          <div class="d-flex align-center gap-2" style="flex: 1; min-width: 240px; flex-wrap: wrap;">
            <input type="text" id="adminJobSearch" class="form-control" style="max-width: 260px; padding: 6px 12px;" placeholder="Tìm theo tiêu đề hoặc công ty..." value="${escapeHtml(adminJobKeyword)}">
            <select class="form-select" style="width: auto; padding: 6px 12px;" id="adminJobFilter">
              ${filterOpts.map((o) => `<option value="${o.val}" ${adminJobFilterStatus === o.val ? 'selected' : ''}>${o.label}</option>`).join("")}
            </select>
            <button class="btn btn-primary btn-sm" id="adminJobFilterBtn">
              <i class="fa-solid fa-magnifying-glass"></i> Lọc
            </button>
          </div>
          <div style="font-size: 0.85rem; color: var(--text-muted);">Tìm thấy <strong>${adminJobsCache.length}</strong> tin tuyển dụng</div>
        </div>

        ${adminJobsCache.length === 0
          ? `<div class="empty-state">
              <i class="fa-solid fa-check-double" style="font-size: 2rem; color: var(--success); margin-bottom: 10px;"></i>
              <p>Không có tin tuyển dụng nào trong mục này.</p>
            </div>`
          : `<div class="table-responsive">
              <table>
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Tiêu đề tin</th>
                    <th>Doanh nghiệp</th>
                    <th>Ngành / Địa điểm</th>
                    <th>Hạn nộp</th>
                    <th>Trạng thái</th>
                    <th>Thao tác</th>
                  </tr>
                </thead>
                <tbody>
                  ${adminJobsCache.map((j) => {
                    const st = JOB_STATUS_NAMES[j.status] || { label: j.status, badge: "badge-neutral" };
                    return `
                      <tr>
                        <td><strong>#${j.id}</strong></td>
                        <td>
                          <strong>${escapeHtml(j.title)}</strong>
                          <div style="font-size: 0.78rem; color: var(--text-muted);">${formatSalaryRange(j.salary_min, j.salary_max)} &bull; ${JOB_TYPE_NAMES[j.job_type] || j.job_type}</div>
                          ${j.status === 'PENDING' && j.moderation_note
                            ? `<div style="font-size: 0.78rem; color: var(--warning); margin-top: 3px;"><i class="fa-solid fa-triangle-exclamation"></i> ${escapeHtml(j.moderation_note)}</div>`
                            : ""}
                        </td>
                        <td>${escapeHtml(j.company_name)}</td>
                        <td>${escapeHtml(j.category_name)}<div style="font-size: 0.8rem; color: var(--text-muted);">${escapeHtml(j.location_name)}</div></td>
                        <td>${formatDate(j.deadline)}</td>
                        <td><span class="badge ${st.badge}">${st.label}</span></td>
                        <td>
                          <div class="d-flex gap-2" style="flex-wrap: wrap;">
                            <button class="btn btn-primary btn-sm" onclick="openModerateJobModal(${j.id})">
                              <i class="fa-solid fa-magnifying-glass"></i> Xem & Xử lý
                            </button>
                            ${j.status === 'APPROVED' ? `
                              <button class="btn btn-secondary btn-sm" onclick="adminChangeJobStatus(${j.id}, 'HIDDEN')" title="Tạm ẩn tin"><i class="fa-solid fa-eye-slash"></i></button>
                            ` : ""}
                            ${j.status === 'HIDDEN' ? `
                              <button class="btn btn-success btn-sm" onclick="adminChangeJobStatus(${j.id}, 'APPROVED')" title="Hiện lại tin"><i class="fa-solid fa-eye"></i></button>
                            ` : ""}
                            ${j.status !== 'CLOSED' && j.status !== 'DRAFT' ? `
                              <button class="btn btn-secondary btn-sm" onclick="adminChangeJobStatus(${j.id}, 'CLOSED')" title="Đóng tin"><i class="fa-solid fa-lock"></i></button>
                            ` : ""}
                            <button class="btn btn-danger btn-sm" onclick="adminDeleteJob(${j.id})" title="Xóa tin">
                              <i class="fa-solid fa-trash"></i>
                            </button>
                          </div>
                        </td>
                      </tr>
                    `;
                  }).join("")}
                </tbody>
              </table>
            </div>`
        }
      </div>
    `;

    const applyJobFilter = () => {
      adminJobKeyword = document.getElementById("adminJobSearch")?.value.trim() || "";
      adminJobFilterStatus = document.getElementById("adminJobFilter")?.value || "";
      switchTab("moderate-jobs");
    };
    document.getElementById("adminJobFilter")?.addEventListener("change", applyJobFilter);
    document.getElementById("adminJobFilterBtn")?.addEventListener("click", applyJobFilter);
    document.getElementById("adminJobSearch")?.addEventListener("keydown", (e) => {
      if (e.key === "Enter") applyJobFilter();
    });
    return;
  }

  // ------------------------------------------------------------------
  // TRIS-134: XỬ LÝ BÁO CÁO VI PHẠM & CẢNH BÁO HỆ THỐNG
  // ------------------------------------------------------------------
  if (tabId === "system-logs") {
    title.textContent = "Xử lý vi phạm & Cảnh báo hệ thống";
    subtitle.textContent = "Tiếp nhận báo cáo vi phạm tin tuyển dụng và quét cảnh báo tự động";
    actions.innerHTML = `
      <button class="btn btn-primary btn-sm" onclick="scanAllSystemAlerts()">
        <i class="fa-solid fa-bell"></i> Quét cảnh báo toàn hệ thống
      </button>
    `;

    container.innerHTML = `<div class="card text-center" style="padding: 36px;"><i class="fa-solid fa-spinner fa-spin"></i> Đang tải danh sách báo cáo vi phạm...</div>`;

    let reports = [];
    try {
      const q = adminReportFilterStatus ? `?status=${encodeURIComponent(adminReportFilterStatus)}` : "";
      reports = await api("/api/admin/reports" + q);
      adminReportsCache = reports;
    } catch (err) {
      container.innerHTML = `<div class="msg error" style="display:flex;">Không tải được báo cáo vi phạm: ${escapeHtml(err.message)}</div>`;
      return;
    }

    const repStatusBadges = {
      OPEN: { label: "Chờ xử lý", badge: "badge-danger" },
      RESOLVED: { label: "Đã xử lý", badge: "badge-success" },
      DISMISSED: { label: "Đã bỏ qua", badge: "badge-neutral" },
    };

    container.innerHTML = `
      <div id="adminAlertScanMsg" class="msg" style="margin-bottom: 16px;"></div>

      <div class="card">
        <div class="filter-bar">
          <div class="d-flex align-center gap-2">
            <label style="font-size: 0.9rem; font-weight: 600;">Trạng thái báo cáo:</label>
            <select class="form-select" style="width: auto; padding: 6px 12px;" id="adminReportFilter">
              <option value="OPEN" ${adminReportFilterStatus === "OPEN" ? "selected" : ""}>Chờ xử lý (OPEN)</option>
              <option value="" ${adminReportFilterStatus === "" ? "selected" : ""}>Tất cả báo cáo</option>
              <option value="RESOLVED" ${adminReportFilterStatus === "RESOLVED" ? "selected" : ""}>Đã xử lý</option>
              <option value="DISMISSED" ${adminReportFilterStatus === "DISMISSED" ? "selected" : ""}>Đã bỏ qua</option>
            </select>
          </div>
          <div style="font-size: 0.85rem; color: var(--text-muted);">Tổng: <strong>${reports.length}</strong> báo cáo</div>
        </div>

        ${reports.length === 0
          ? `<div class="empty-state">
              <i class="fa-solid fa-shield-check" style="font-size: 2rem; color: var(--success); margin-bottom: 10px;"></i>
              <p>Không có báo cáo vi phạm nào trong mục này.</p>
            </div>`
          : `<div class="table-responsive">
              <table>
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Tin tuyển dụng</th>
                    <th>Người báo cáo</th>
                    <th>Lý do vi phạm</th>
                    <th>Trạng thái</th>
                    <th>Thao tác</th>
                  </tr>
                </thead>
                <tbody>
                  ${reports.map((r) => {
                    const st = repStatusBadges[r.status] || { label: r.status, badge: "badge-neutral" };
                    const jSt = JOB_STATUS_NAMES[r.job_status] || { label: r.job_status, badge: "badge-neutral" };
                    return `
                      <tr>
                        <td><strong>#${r.id}</strong></td>
                        <td>
                          <strong>${escapeHtml(r.job_title)}</strong>
                          <div style="font-size: 0.78rem; color: var(--text-muted);">
                            ${escapeHtml(r.company_name)} &bull; <span class="badge ${jSt.badge}">${jSt.label}</span>
                          </div>
                        </td>
                        <td>
                          <div>${escapeHtml(r.reporter_name)}</div>
                          <div style="font-size: 0.78rem; color: var(--text-muted);">${formatDate(r.created_at)}</div>
                        </td>
                        <td style="max-width: 260px;">${escapeHtml(r.reason)}</td>
                        <td><span class="badge ${st.badge}">${st.label}</span></td>
                        <td>
                          <div class="d-flex gap-2">
                            <button class="btn btn-secondary btn-sm" onclick="openModerateJobModal(${r.job_id})" title="Xem tin">
                              <i class="fa-regular fa-eye"></i>
                            </button>
                            ${r.status === "OPEN" ? `
                              <button class="btn btn-primary btn-sm" onclick="openHandleReportModal(${r.id})">
                                <i class="fa-solid fa-gavel"></i> Xử lý
                              </button>
                            ` : `<span style="font-size: 0.78rem; color: var(--text-muted);">${escapeHtml(r.handler_name || "")}</span>`}
                          </div>
                        </td>
                      </tr>
                    `;
                  }).join("")}
                </tbody>
              </table>
            </div>`
        }
      </div>

      <div class="card">
        <div class="card-header">
          <div class="card-title"><i class="fa-solid fa-shield-halved"></i> Chính sách bảo mật & cảnh báo tự động</div>
        </div>
        <p style="color: var(--text-muted); font-size: 0.9rem; line-height: 1.7;">
          • Khóa tạm đăng nhập sai nhiều lần: tối đa 5 lần / 15 phút.<br>
          • Cảnh báo tự động: hệ thống nhắc Nhà tuyển dụng khi tin sắp hết hạn (&le; 7 ngày) và hồ sơ chờ xử lý quá 3 ngày.<br>
          • Xử lý vi phạm: Admin có thể tạm ẩn, đóng hoặc từ chối tin vi phạm kèm thông báo trực tiếp tới Nhà tuyển dụng.
        </p>
      </div>
    `;

    document.getElementById("adminReportFilter")?.addEventListener("change", (e) => {
      adminReportFilterStatus = e.target.value;
      switchTab("system-logs");
    });
    return;
  }

  // ------------------------------------------------------------------
  // TRIS-119 & TRIS-123: OVERVIEW ADMIN (TOÀN HỆ THỐNG + XUẤT BÁO CÁO)
  // ------------------------------------------------------------------
  title.textContent = "Dashboard Quản trị Toàn hệ thống";
  subtitle.textContent = "Thống kê người dùng, tin tuyển dụng, ngành nghề và xử lý vi phạm";
  actions.innerHTML = `
    <div class="d-flex gap-2">
      <button class="btn btn-secondary btn-sm" onclick="exportAdminReport('excel')">
        <i class="fa-solid fa-file-excel" style="color: var(--success);"></i> Xuất Excel
      </button>
      <button class="btn btn-secondary btn-sm" onclick="exportAdminReport('pdf')">
        <i class="fa-solid fa-file-pdf" style="color: var(--danger);"></i> Xuất PDF
      </button>
    </div>
  `;
  container.innerHTML = `<div class="card text-center" style="padding: 36px;"><i class="fa-solid fa-spinner fa-spin"></i> Đang tải thống kê toàn hệ thống...</div>`;

  let dash = null;
  try {
    dash = await api("/api/admin/dashboard");
  } catch (err) {
    container.innerHTML = `<div class="msg error" style="display:flex;">Lỗi tải thống kê: ${escapeHtml(err.message)}</div>`;
    return;
  }

  const maxCatJobs = Math.max(1, ...(dash.category_stats || []).map((c) => c.total_jobs));
  const maxAppCnt = Math.max(1, dash.app_submitted, dash.app_viewed, dash.app_interview, dash.app_hired, dash.app_rejected);
  const appBars = [
    { label: "Đã nộp (SUBMITTED)", val: dash.app_submitted, cls: "blue" },
    { label: "NTD đã xem (VIEWED)", val: dash.app_viewed, cls: "yellow" },
    { label: "Mời phỏng vấn (INTERVIEW)", val: dash.app_interview, cls: "blue" },
    { label: "Trúng tuyển (HIRED)", val: dash.app_hired, cls: "green" },
    { label: "Từ chối (REJECTED)", val: dash.app_rejected, cls: "red" },
  ];

  container.innerHTML = `
    <div class="stat-grid">
      <div class="stat-card">
        <div class="stat-icon blue"><i class="fa-solid fa-users"></i></div>
        <div>
          <div class="stat-val">${dash.total_users}</div>
          <div class="stat-lbl">${dash.total_candidates} Ứng viên &bull; ${dash.total_recruiters} NTD</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon green"><i class="fa-solid fa-briefcase"></i></div>
        <div>
          <div class="stat-val">${dash.jobs_approved} / ${dash.total_jobs}</div>
          <div class="stat-lbl">Tin hiển thị (${dash.jobs_pending} chờ duyệt)</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon yellow"><i class="fa-solid fa-file-signature"></i></div>
        <div>
          <div class="stat-val">${dash.total_applications}</div>
          <div class="stat-lbl">Tổng hồ sơ (${dash.app_hired} trúng tuyển)</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon red"><i class="fa-solid fa-flag"></i></div>
        <div>
          <div class="stat-val">${dash.open_reports}</div>
          <div class="stat-lbl">Báo cáo vi phạm đang mở</div>
        </div>
      </div>
    </div>

    ${(dash.jobs_pending > 0 || dash.open_reports > 0) ? `
      <div class="notice-box" style="flex-wrap: wrap; gap: 12px;">
        <div class="d-flex align-center gap-2">
          <i class="fa-solid fa-circle-exclamation"></i>
          <div>
            Cần xử lý: <strong>${dash.jobs_pending} tin tuyển dụng</strong> chờ duyệt và
            <strong>${dash.open_reports} báo cáo vi phạm</strong> đang mở.
          </div>
        </div>
        <div class="d-flex gap-2">
          ${dash.jobs_pending > 0 ? `<button class="btn btn-primary btn-sm" onclick="adminJobFilterStatus='PENDING'; switchTab('moderate-jobs')">Duyệt tin ngay</button>` : ""}
          ${dash.open_reports > 0 ? `<button class="btn btn-danger btn-sm" onclick="adminReportFilterStatus='OPEN'; switchTab('system-logs')">Xử lý vi phạm</button>` : ""}
        </div>
      </div>
    ` : ""}

    <div class="chart-grid-2">
      <div class="card" style="margin-bottom: 0;">
        <div class="card-header">
          <div class="card-title"><i class="fa-solid fa-chart-bar"></i> Trạng thái hồ sơ toàn hệ thống</div>
        </div>
        <div class="funnel-list">
          ${appBars.map((b) => `
            <div class="funnel-row">
              <div class="funnel-meta">
                <span>${b.label}</span>
                <strong>${b.val}</strong>
              </div>
              <div class="funnel-track">
                <div class="funnel-fill ${b.cls}" style="width: ${Math.round((b.val / maxAppCnt) * 100)}%;"></div>
              </div>
            </div>
          `).join("")}
        </div>
      </div>

      <div class="card" style="margin-bottom: 0;">
        <div class="card-header">
          <div class="card-title"><i class="fa-solid fa-bolt"></i> Truy cập nhanh quản trị</div>
        </div>
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px;">
          <button class="btn btn-primary btn-sm" onclick="adminJobFilterStatus='PENDING'; switchTab('moderate-jobs')">
            <i class="fa-solid fa-shield-halved"></i> Duyệt tin (${dash.jobs_pending})
          </button>
          <button class="btn btn-secondary btn-sm" onclick="switchTab('manage-users')">
            <i class="fa-solid fa-users-gear"></i> Người dùng (${dash.total_users})
          </button>
          <button class="btn btn-secondary btn-sm" onclick="switchTab('manage-catalog')">
            <i class="fa-solid fa-tags"></i> Ngành & Địa điểm
          </button>
          <button class="btn btn-secondary btn-sm" onclick="switchTab('system-logs')">
            <i class="fa-solid fa-flag"></i> Vi phạm (${dash.open_reports})
          </button>
        </div>
        <div style="margin-top: 16px; padding-top: 14px; border-top: 1px solid var(--border); font-size: 0.86rem; color: var(--text-muted);">
          Tài khoản hoạt động: <strong>${dash.active_users}</strong> &bull;
          Đã khóa: <strong>${dash.locked_users}</strong>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <div class="card-title"><i class="fa-solid fa-layer-group"></i> Thống kê theo ngành nghề (v_category_stats)</div>
        <button class="btn btn-secondary btn-sm" onclick="switchTab('manage-catalog')">Quản lý danh mục &rarr;</button>
      </div>
      <div class="table-responsive">
        <table>
          <thead>
            <tr>
              <th>Ngành nghề</th>
              <th>Tổng tin</th>
              <th>Đang hiển thị</th>
              <th>Tổng hồ sơ</th>
              <th>Trúng tuyển</th>
              <th style="width: 180px;">Tỷ trọng tin</th>
            </tr>
          </thead>
          <tbody>
            ${(dash.category_stats || []).map((c) => `
              <tr>
                <td><strong>${escapeHtml(c.category_name)}</strong></td>
                <td>${c.total_jobs}</td>
                <td><span class="badge badge-success">${c.active_jobs}</span></td>
                <td>${c.total_applications}</td>
                <td><span class="badge badge-primary">${c.total_hired}</span></td>
                <td>
                  <div class="funnel-track">
                    <div class="funnel-fill blue" style="width: ${Math.round((c.total_jobs / maxCatJobs) * 100)}%;"></div>
                  </div>
                </td>
              </tr>
            `).join("")}
          </tbody>
        </table>
      </div>
    </div>
  `;
}

// --- TRIS-123: Xuất báo cáo Admin ---
async function exportAdminReport(format) {
  const ext = format === "pdf" ? "pdf" : "xlsx";
  try {
    await apiDownload(`/api/admin/reports/export?format=${format}`, `bao_cao_he_thong_admin.${ext}`);
  } catch (err) {
    await showAlertDialog({ title: "Lỗi xuất báo cáo", message: err.message });
  }
}

// --- TRIS-126: Chi tiết & Đổi vai trò người dùng ---
async function openUserDetailModal(userId) {
  try {
    const u = await api(`/api/admin/users/${userId}`);
    const roleBadge = u.role === "ADMIN" ? "badge-danger" : (u.role === "RECRUITER" ? "badge-warning" : "badge-primary");
    openAppModal(
      `<i class="fa-solid fa-user"></i> Chi tiết người dùng #${u.id}`,
      `
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px; font-size: 0.92rem;">
          <div><strong>Họ tên:</strong> ${escapeHtml(u.full_name)}</div>
          <div><strong>Email:</strong> ${escapeHtml(u.email)}</div>
          <div><strong>Vai trò:</strong> <span class="badge ${roleBadge}">${ROLE_NAMES[u.role] || u.role}</span></div>
          <div><strong>Trạng thái:</strong> ${u.is_active ? '<span class="badge badge-success">Hoạt động</span>' : '<span class="badge badge-danger">Đã khóa</span>'}</div>
          <div><strong>Ngày tạo:</strong> ${formatDate(u.created_at)}</div>
          <div><strong>Đăng nhập cuối:</strong> ${u.last_login_at ? formatDate(u.last_login_at) : 'Chưa ghi nhận'}</div>
          ${u.company_name ? `<div><strong>Công ty:</strong> ${escapeHtml(u.company_name)} (${u.total_jobs} tin)</div>` : `<div><strong>Đơn đã nộp:</strong> ${u.total_applications}</div>`}
        </div>
        <div class="d-flex justify-between mt-4">
          <button class="btn btn-secondary" onclick="closeAppModal()">Đóng</button>
        </div>
      `
    );
  } catch (err) {
    await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
  }
}

function openChangeRoleModal(userId) {
  const user = adminUsersCache.find((u) => u.id === userId);
  if (!user) return;
  openAppModal(
    `<i class="fa-solid fa-user-tag"></i> Đổi vai trò tài khoản #${userId}`,
    `
      <div id="roleChangeMsg" class="msg"></div>
      <p style="margin-bottom: 14px; font-size: 0.92rem;">Chọn vai trò mới cho tài khoản <strong>${escapeHtml(user.full_name)}</strong>:</p>
      <div class="form-group">
        <label class="form-label">Vai trò</label>
        <select class="form-select" id="newRoleSelect">
          <option value="CANDIDATE" ${user.role === "CANDIDATE" ? "selected" : ""}>Ứng viên (CANDIDATE)</option>
          <option value="RECRUITER" ${user.role === "RECRUITER" ? "selected" : ""}>Nhà tuyển dụng (RECRUITER)</option>
          <option value="ADMIN" ${user.role === "ADMIN" ? "selected" : ""}>Quản trị viên (ADMIN)</option>
        </select>
      </div>
      <div class="d-flex justify-between mt-3">
        <button class="btn btn-secondary" onclick="closeAppModal()">Hủy</button>
        <button class="btn btn-primary" onclick="submitChangeUserRole(${userId})">
          <i class="fa-solid fa-check"></i> Lưu thay đổi
        </button>
      </div>
    `,
    "480px"
  );
}

async function submitChangeUserRole(userId) {
  const newRole = document.getElementById("newRoleSelect")?.value;
  const msgEl = document.getElementById("roleChangeMsg");
  try {
    await api(`/api/admin/users/${userId}/role`, {
      method: "PATCH",
      body: JSON.stringify({ role: newRole }),
    });
    closeAppModal();
    switchTab("manage-users");
  } catch (err) {
    showMessage(msgEl, err.message, false);
  }
}

// --- TRIS-130: Modal Thêm/Sửa danh mục ---
function openCatalogModal(kind, itemId = null) {
  const item = itemId ? adminCatalogCache.find((c) => c.id === itemId) : null;
  const isCat = kind === "categories";
  const label = isCat ? "ngành nghề" : "địa điểm";
  openAppModal(
    `<i class="fa-solid fa-tags"></i> ${item ? "Cập nhật" : "Thêm"} ${label}`,
    `
      <div id="catModalMsg" class="msg"></div>
      <div class="form-group">
        <label class="form-label">Tên ${label} *</label>
        <input type="text" id="catNameInput" class="form-control" value="${item ? escapeHtml(item.name) : ""}" placeholder="Nhập tên ${label}...">
      </div>
      <div class="form-group">
        <label class="form-label">Slug (tùy chọn - tự sinh nếu để trống)</label>
        <input type="text" id="catSlugInput" class="form-control" value="${item ? escapeHtml(item.slug) : ""}" placeholder="vd: cong-nghe-thong-tin">
      </div>
      <div class="form-group">
        <label style="display:flex; align-items:center; gap:8px; cursor:pointer;">
          <input type="checkbox" id="catActiveInput" ${!item || item.is_active ? "checked" : ""}>
          <span>Hiển thị công khai trên hệ thống</span>
        </label>
      </div>
      <div class="d-flex justify-between mt-3">
        <button class="btn btn-secondary" onclick="closeAppModal()">Hủy</button>
        <button class="btn btn-primary" onclick="submitCatalogModal('${kind}', ${item ? item.id : "null"})">
          <i class="fa-solid fa-floppy-disk"></i> Lưu ${label}
        </button>
      </div>
    `,
    "500px"
  );
}

async function submitCatalogModal(kind, id) {
  const name = document.getElementById("catNameInput")?.value.trim() || "";
  const slug = document.getElementById("catSlugInput")?.value.trim() || null;
  const is_active = !!document.getElementById("catActiveInput")?.checked;
  const msgEl = document.getElementById("catModalMsg");

  if (name.length < 2) {
    showMessage(msgEl, "Tên danh mục phải có ít nhất 2 ký tự!", false);
    return;
  }

  const base = kind === "categories" ? "/api/admin/categories" : "/api/admin/locations";
  try {
    await api(id ? `${base}/${id}` : base, {
      method: id ? "PUT" : "POST",
      body: JSON.stringify({ name, slug, is_active }),
    });
    closeAppModal();
    switchTab("manage-catalog");
  } catch (err) {
    showMessage(msgEl, err.message, false);
  }
}

async function deleteCatalogItem(kind, id) {
  const item = adminCatalogCache.find((c) => c.id === id);
  const name = item ? item.name : "#" + id;
  const ok = await showConfirmDialog({
    title: "Xác nhận xóa danh mục",
    message: `Bạn có chắc chắn muốn xóa '${name}' không?`,
    confirmText: "Xóa",
    variant: "danger",
    icon: "fa-trash",
  });
  if (!ok) return;
  const base = kind === "categories" ? "/api/admin/categories" : "/api/admin/locations";
  try {
    await api(`${base}/${id}`, { method: "DELETE" });
    switchTab("manage-catalog");
  } catch (err) {
    await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
  }
}

// --- TRIS-134: Modal Xử lý báo cáo vi phạm ---
function openHandleReportModal(reportId) {
  const report = adminReportsCache.find((r) => r.id === reportId);
  if (!report) return;
  openAppModal(
    `<i class="fa-solid fa-gavel"></i> Xử lý báo cáo vi phạm #${reportId}`,
    `
      <div id="repModalMsg" class="msg"></div>
      <div style="background: var(--secondary-light); padding: 12px; border-radius: var(--radius-sm); margin-bottom: 14px; font-size: 0.9rem;">
        <div><strong>Tin tuyển dụng:</strong> ${escapeHtml(report.job_title)}</div>
        <div style="margin-top: 4px;"><strong>Lý do báo cáo:</strong> ${escapeHtml(report.reason)}</div>
      </div>
      <div class="form-group">
        <label class="form-label">Quyết định xử lý</label>
        <select class="form-select" id="repStatusSelect">
          <option value="RESOLVED">Xác nhận vi phạm (RESOLVED)</option>
          <option value="DISMISSED">Bỏ qua báo cáo (DISMISSED)</option>
        </select>
      </div>
      <div class="form-group">
        <label class="form-label">Hành động đối với tin tuyển dụng (nếu xác nhận vi phạm)</label>
        <select class="form-select" id="repJobActionSelect">
          <option value="HIDE_JOB">Tạm ẩn tin tuyển dụng (HIDDEN)</option>
          <option value="CLOSE_JOB">Đóng tin vĩnh viễn (CLOSED)</option>
          <option value="REJECT_JOB">Từ chối hiển thị (REJECTED)</option>
          <option value="NONE">Chỉ ghi nhận, giữ nguyên tin</option>
        </select>
      </div>
      <div class="form-group">
        <label class="form-label">Ghi chú gửi Nhà tuyển dụng (tùy chọn)</label>
        <textarea class="form-control" id="repNoteInput" rows="2" placeholder="Nhập ghi chú xử lý..."></textarea>
      </div>
      <div class="d-flex justify-between mt-3">
        <button class="btn btn-secondary" onclick="closeAppModal()">Đóng</button>
        <button class="btn btn-primary" onclick="submitHandleReport(${reportId})">
          <i class="fa-solid fa-check"></i> Xác nhận xử lý
        </button>
      </div>
    `,
    "540px"
  );
}

async function submitHandleReport(reportId) {
  const status = document.getElementById("repStatusSelect")?.value;
  const job_action = status === "RESOLVED" ? document.getElementById("repJobActionSelect")?.value : "NONE";
  const note = document.getElementById("repNoteInput")?.value.trim() || null;
  const msgEl = document.getElementById("repModalMsg");

  try {
    await api(`/api/admin/reports/${reportId}`, {
      method: "PATCH",
      body: JSON.stringify({ status, job_action, note }),
    });
    closeAppModal();
    switchTab("system-logs");
  } catch (err) {
    showMessage(msgEl, err.message, false);
  }
}

async function scanAllSystemAlerts() {
  const msgEl = document.getElementById("adminAlertScanMsg");
  try {
    const res = await api("/api/admin/alerts/scan", { method: "POST" });
    showMessage(msgEl, res.message || "Đã quét cảnh báo toàn hệ thống!", true);
  } catch (err) {
    showMessage(msgEl, err.message, false);
  }
}

// --- TRIS-59: Kiểm duyệt tin ---
async function openModerateJobModal(jobId) {
  let job;
  try {
    job = await api(`/api/admin/jobs/${jobId}`);
  } catch (err) {
    await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
    return;
  }

  const st = JOB_STATUS_NAMES[job.status] || { label: job.status, badge: "badge-neutral" };
  const positions = job.positions || [];
  const reqs = job.requirements || [];

  openAppModal(
    `<i class="fa-solid fa-shield-halved"></i> Kiểm duyệt tin #${job.id}`,
    `
      <div id="modMsg" class="msg"></div>
      <div style="margin-bottom: 16px;">
        <div class="d-flex justify-between align-center" style="margin-bottom: 8px;">
          <h3 style="font-size: 1.2rem;">${escapeHtml(job.title)}</h3>
          <span class="badge ${st.badge}">${st.label}</span>
        </div>
        <div style="font-size: 0.9rem; color: var(--text-muted);">
          <strong>Công ty:</strong> ${escapeHtml(job.company_name)} &bull;
          <strong>Ngành:</strong> ${escapeHtml(job.category_name)} &bull;
          <strong>Địa điểm:</strong> ${escapeHtml(job.location_name)}
        </div>
        <div style="font-size: 0.88rem; color: var(--secondary); margin-top: 6px;">
          <strong>Lương:</strong> ${formatSalaryRange(job.salary_min, job.salary_max)} &bull;
          <strong>Hình thức:</strong> ${JOB_TYPE_NAMES[job.job_type] || job.job_type} &bull;
          <strong>Số lượng:</strong> ${job.quantity} &bull;
          <strong>Hạn nộp:</strong> ${formatDate(job.deadline)}
        </div>
      </div>

      ${job.status === 'PENDING' && job.moderation_note ? `
        <div style="padding: 12px 14px; border-radius: var(--radius-sm); background: var(--warning-bg); color: var(--warning); border: 1px solid var(--warning); margin-bottom: 14px; font-size: 0.88rem;">
          <strong><i class="fa-solid fa-triangle-exclamation"></i> Lý do hệ thống tự động giữ chờ duyệt:</strong><br>
          ${escapeHtml(job.moderation_note)}
        </div>
      ` : ""}

      <div style="background: var(--secondary-light); padding: 14px; border-radius: var(--radius-sm); margin-bottom: 14px;">
        <div style="font-weight: 600; margin-bottom: 6px;">Mô tả công việc</div>
        <div style="font-size: 0.9rem; white-space: pre-line;">${escapeHtml(job.description)}</div>
        ${job.benefits ? `
          <div style="font-weight: 600; margin-top: 12px; margin-bottom: 4px;">Quyền lợi</div>
          <div style="font-size: 0.9rem; white-space: pre-line;">${escapeHtml(job.benefits)}</div>
        ` : ""}
      </div>

      ${positions.length > 0 ? `
        <div style="margin-bottom: 12px;">
          <div style="font-weight: 600; font-size: 0.9rem; margin-bottom: 6px;">Vị trí tuyển dụng:</div>
          <div class="d-flex gap-2" style="flex-wrap: wrap;">
            ${positions.map((p) => `<span class="badge badge-primary">${escapeHtml(p.title)} (SL: ${p.quantity})</span>`).join("")}
          </div>
        </div>
      ` : ""}

      ${reqs.length > 0 ? `
        <div style="margin-bottom: 16px;">
          <div style="font-weight: 600; font-size: 0.9rem; margin-bottom: 6px;">Yêu cầu công việc:</div>
          <ul style="padding-left: 18px; font-size: 0.88rem;">
            ${reqs.map((r) => `<li><strong>[${REQ_TYPE_NAMES[r.type] || r.type}]</strong> ${escapeHtml(r.content)}</li>`).join("")}
          </ul>
        </div>
      ` : ""}

      ${job.status !== 'DRAFT' ? `
        <div class="form-group">
          <label class="form-label">Lý do / Ghi chú (bắt buộc nếu Từ chối tin)</label>
          <textarea class="form-control" id="moderateReason" rows="2" placeholder="Nhập lý do từ chối hoặc ghi chú quản trị..."></textarea>
        </div>
        <div class="d-flex justify-between mt-3" style="flex-wrap: wrap; gap: 10px;">
          <div class="d-flex gap-2" style="flex-wrap: wrap;">
            <button type="button" class="btn btn-secondary" onclick="closeAppModal()">Đóng</button>
            ${job.status === 'APPROVED' ? `
              <button type="button" class="btn btn-secondary" onclick="adminChangeJobStatus(${job.id}, 'HIDDEN', true)">
                <i class="fa-solid fa-eye-slash"></i> Ẩn tin
              </button>
            ` : ""}
            ${job.status === 'HIDDEN' ? `
              <button type="button" class="btn btn-success" onclick="adminChangeJobStatus(${job.id}, 'APPROVED', true)">
                <i class="fa-solid fa-eye"></i> Hiện lại
              </button>
            ` : ""}
            ${job.status !== 'CLOSED' ? `
              <button type="button" class="btn btn-secondary" onclick="adminChangeJobStatus(${job.id}, 'CLOSED', true)">
                <i class="fa-solid fa-lock"></i> Đóng tin
              </button>
            ` : ""}
            <button type="button" class="btn btn-danger" onclick="adminDeleteJob(${job.id}, true)">
              <i class="fa-solid fa-trash"></i> Xóa tin
            </button>
          </div>
          <div class="d-flex gap-2">
            <button type="button" class="btn btn-danger" onclick="submitJobModeration(${job.id}, 'REJECTED')">
              <i class="fa-solid fa-xmark"></i> Từ chối tin
            </button>
            <button type="button" class="btn btn-success" onclick="submitJobModeration(${job.id}, 'APPROVED')">
              <i class="fa-solid fa-check"></i> Phê duyệt
            </button>
          </div>
        </div>
      ` : `<div class="msg error" style="display:flex;">Tin đang ở trạng thái Bản nháp, nhà tuyển dụng chưa gửi duyệt.</div>`}
    `,
    "780px"
  );
}

async function adminChangeJobStatus(jobId, newStatus, fromModal = false) {
  const reasonEl = fromModal ? document.getElementById("moderateReason") : null;
  const reason = reasonEl ? reasonEl.value.trim() || null : null;
  const configs = {
    HIDDEN: {
      title: "Tạm ẩn tin tuyển dụng",
      message: `Bạn chắc chắn muốn tạm ẩn tin tuyển dụng #${jobId} khỏi trang công khai?`,
      confirmText: "Ẩn tin",
      variant: "warning",
      icon: "fa-eye-slash",
    },
    APPROVED: {
      title: "Hiển thị lại tin tuyển dụng",
      message: `Bạn chắc chắn muốn hiển thị lại tin tuyển dụng #${jobId}?`,
      confirmText: "Hiển thị lại",
      variant: "primary",
      icon: "fa-eye",
    },
    CLOSED: {
      title: "Đóng tin tuyển dụng",
      message: `Bạn chắc chắn muốn đóng tin tuyển dụng #${jobId}?`,
      confirmText: "Đóng tin",
      variant: "danger",
      icon: "fa-lock",
    },
  };
  const cfg = configs[newStatus] || {
    title: "Thay đổi trạng thái tin",
    message: `Bạn chắc chắn muốn chuyển tin #${jobId} sang trạng thái ${newStatus}?`,
    confirmText: "Xác nhận",
    variant: "primary",
    icon: "fa-circle-question",
  };
  const ok = await showConfirmDialog(cfg);
  if (!ok) return;
  try {
    await api(`/api/admin/jobs/${jobId}/status`, {
      method: "PATCH",
      body: JSON.stringify({ status: newStatus, reason }),
    });
    if (fromModal) closeAppModal();
    if (currentTab === "moderate-jobs" || currentTab === "system-logs") switchTab(currentTab);
  } catch (err) {
    if (fromModal) {
      showMessage(document.getElementById("modMsg"), err.message, false);
    } else {
      await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
    }
  }
}

async function adminDeleteJob(jobId, fromModal = false) {
  const ok = await showConfirmDialog({
    title: "Xóa vĩnh viễn tin tuyển dụng",
    message: `Bạn có chắc chắn muốn XÓA VĨNH VIỄN tin tuyển dụng #${jobId} không? Hành động này không thể hoàn tác.`,
    confirmText: "Xóa vĩnh viễn",
    variant: "danger",
    icon: "fa-trash",
  });
  if (!ok) return;
  try {
    await api(`/api/admin/jobs/${jobId}`, { method: "DELETE" });
    if (fromModal) closeAppModal();
    if (currentTab === "moderate-jobs" || currentTab === "system-logs") switchTab(currentTab);
  } catch (err) {
    if (fromModal) {
      showMessage(document.getElementById("modMsg"), err.message, false);
    } else {
      await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
    }
  }
}

async function submitJobModeration(jobId, decision) {
  const reasonEl = document.getElementById("moderateReason");
  const msgEl = document.getElementById("modMsg");
  const reason = reasonEl ? reasonEl.value.trim() : "";

  if (decision === "REJECTED" && !reason) {
    showMessage(msgEl, "Vui lòng nhập lý do từ chối để nhà tuyển dụng biết cần sửa gì!", false);
    reasonEl?.focus();
    return;
  }

  try {
    await api(`/api/admin/jobs/${jobId}/moderate`, {
      method: "POST",
      body: JSON.stringify({ status: decision, reason: reason || null }),
    });
    closeAppModal();
    if (currentTab === "moderate-jobs") switchTab("moderate-jobs");
  } catch (err) {
    showMessage(msgEl, err.message, false);
  }
}

async function toggleUserStatus(userId) {
  const ok = await showConfirmDialog({
    title: "Thay đổi trạng thái tài khoản",
    message: `Bạn có chắc chắn muốn khóa / mở khóa tài khoản #${userId} không?`,
    confirmText: "Xác nhận",
    variant: "warning",
    icon: "fa-user-lock",
  });
  if (!ok) return;
  try {
    await api("/api/admin/users/" + userId + "/status", { method: "PATCH" });
    switchTab("manage-users");
  } catch (err) {
    await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
  }
}
