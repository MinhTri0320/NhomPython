// ==========================================================================
// ADMIN DASHBOARD MODULE (Sprint 1 & Sprint 2: TRIS-59 Duyệt tin tuyển dụng)
// ==========================================================================

let adminJobFilterStatus = "PENDING";
let adminJobsCache = [];

async function renderAdminViews(tabId, container, title, subtitle, actions) {
  if (tabId === "manage-users") {
    title.textContent = "Quản lý người dùng hệ thống";
    subtitle.textContent = "Xem danh sách, khóa/mở khóa tài khoản (API /api/admin/users)";
    actions.innerHTML = `
      <button class="btn btn-secondary btn-sm" onclick="switchTab('manage-users')">
        <i class="fa-solid fa-rotate"></i> Làm mới danh sách
      </button>
    `;

    container.innerHTML = `
      <div class="card">
        <div class="table-responsive">
          <table id="userTable">
            <thead>
              <tr>
                <th>ID</th>
                <th>Họ tên</th>
                <th>Email</th>
                <th>Vai trò</th>
                <th>Xác thực</th>
                <th>Trạng thái</th>
                <th>Thao tác</th>
              </tr>
            </thead>
            <tbody id="userTableBody">
              <tr><td colspan="7" class="text-center" style="padding: 24px;">Đang tải dữ liệu từ máy chủ...</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    `;

    try {
      const users = await api("/api/admin/users");
      const tbody = document.getElementById("userTableBody");
      tbody.innerHTML = "";

      if (users.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="text-center">Chưa có người dùng nào.</td></tr>';
        return;
      }

      users.forEach((u) => {
        const tr = document.createElement("tr");
        const roleBadge = u.role === "ADMIN" ? "badge-danger" : (u.role === "RECRUITER" ? "badge-warning" : "badge-primary");
        const verifiedBadge = u.email_verified
          ? '<span class="badge badge-success"><i class="fa-solid fa-check"></i> Đã xác thực</span>'
          : '<span class="badge badge-warning"><i class="fa-solid fa-clock"></i> Chưa xác thực</span>';
        const activeBadge = u.is_active
          ? '<span class="badge badge-success">Hoạt động</span>'
          : '<span class="badge badge-danger">Đã khóa</span>';
        const isSelf = currentUser && currentUser.id === u.id;
        const lockBtn = isSelf
          ? '<span style="font-size: 0.8rem; color: var(--text-muted);">(Chính bạn)</span>'
          : `<button class="btn ${u.is_active ? 'btn-danger' : 'btn-success'} btn-sm" onclick="toggleUserStatus(${u.id})">
               <i class="fa-solid ${u.is_active ? 'fa-lock' : 'fa-lock-open'}"></i> ${u.is_active ? 'Khóa' : 'Mở khóa'}
             </button>`;

        tr.innerHTML = `
          <td><strong>#${u.id}</strong></td>
          <td><strong>${escapeHtml(u.full_name)}</strong></td>
          <td>${escapeHtml(u.email)}</td>
          <td><span class="badge ${roleBadge}">${ROLE_NAMES[u.role] || u.role}</span></td>
          <td>${verifiedBadge}</td>
          <td>${activeBadge}</td>
          <td>${lockBtn}</td>
        `;
        tbody.appendChild(tr);
      });
    } catch (err) {
      document.getElementById("userTableBody").innerHTML = `
        <tr><td colspan="7" class="text-center" style="color: var(--danger)">Không thể tải dữ liệu: ${escapeHtml(err.message)}</td></tr>
      `;
    }
    return;
  }

  if (tabId === "moderate-jobs") {
    title.textContent = "Phê duyệt tin tuyển dụng (TRIS-59)";
    subtitle.textContent = "Kiểm duyệt nội dung tin tuyển dụng trước khi hiển thị công khai trên hệ thống";
    actions.innerHTML = `
      <button class="btn btn-secondary btn-sm" onclick="switchTab('moderate-jobs')">
        <i class="fa-solid fa-rotate"></i> Làm mới
      </button>
    `;

    container.innerHTML = `<div class="card text-center" style="padding: 36px;"><i class="fa-solid fa-spinner fa-spin"></i> Đang tải danh sách kiểm duyệt...</div>`;

    try {
      const q = adminJobFilterStatus ? `?status=${encodeURIComponent(adminJobFilterStatus)}` : "";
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
        <div class="filter-bar">
          <div class="d-flex align-center gap-2">
            <label style="font-size: 0.9rem; font-weight: 600;">Trạng thái:</label>
            <select class="form-select" style="width: auto; padding: 6px 12px;" id="adminJobFilter">
              ${filterOpts.map((o) => `<option value="${o.val}" ${adminJobFilterStatus === o.val ? 'selected' : ''}>${o.label}</option>`).join("")}
            </select>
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
                        </td>
                        <td>${escapeHtml(j.company_name)}</td>
                        <td>${escapeHtml(j.category_name)}<div style="font-size: 0.8rem; color: var(--text-muted);">${escapeHtml(j.location_name)}</div></td>
                        <td>${formatDate(j.deadline)}</td>
                        <td><span class="badge ${st.badge}">${st.label}</span></td>
                        <td>
                          <button class="btn btn-primary btn-sm" onclick="openModerateJobModal(${j.id})">
                            <i class="fa-solid fa-magnifying-glass"></i> Xem & Duyệt
                          </button>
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

    document.getElementById("adminJobFilter")?.addEventListener("change", (e) => {
      adminJobFilterStatus = e.target.value;
      switchTab("moderate-jobs");
    });
    return;
  }

  if (tabId === "system-logs") {
    title.textContent = "Nhật ký & Cảnh báo hệ thống";
    subtitle.textContent = "Theo dõi cảnh báo vận hành và báo cáo (sẽ mở rộng chi tiết ở Sprint 4)";
    container.innerHTML = `
      <div class="card">
        <div class="card-header">
          <div class="card-title"><i class="fa-solid fa-shield-halved"></i> Trạng thái bảo mật & kiểm duyệt</div>
        </div>
        <p style="color: var(--text-muted); font-size: 0.92rem; line-height: 1.7;">
          • Cơ chế khóa tạm đăng nhập sai nhiều lần đang hoạt động (tối đa 5 lần / 15 phút).<br>
          • Kiểm duyệt tin tuyển dụng: Chỉ các tin có trạng thái <strong>APPROVED</strong> mới được hiển thị ra trang chủ và trang tìm việc.<br>
          • Nhật ký thông báo và báo cáo vi phạm đầy đủ sẽ được kích hoạt ở Sprint 4.
        </p>
      </div>
    `;
    return;
  }

  // Overview Admin
  title.textContent = "Tổng quan hệ thống Quản trị";
  subtitle.textContent = "Theo dõi các chỉ số người dùng và kiểm duyệt tin tuyển dụng";
  container.innerHTML = `<div class="card text-center" style="padding: 36px;"><i class="fa-solid fa-spinner fa-spin"></i> Đang tải thống kê...</div>`;

  let stats = { total_users: 0, total_candidates: 0, total_recruiters: 0, total_jobs: 0, jobs_pending: 0, jobs_approved: 0 };
  try {
    stats = await api("/api/admin/stats");
  } catch (err) {
    container.innerHTML = `<div class="msg error" style="display:flex;">Lỗi tải thống kê: ${escapeHtml(err.message)}</div>`;
    return;
  }

  container.innerHTML = `
    <div class="stat-grid">
      <div class="stat-card">
        <div class="stat-icon blue"><i class="fa-solid fa-users"></i></div>
        <div>
          <div class="stat-val">${stats.total_users}</div>
          <div class="stat-lbl">Tổng người dùng (${stats.total_candidates} UV / ${stats.total_recruiters} NTD)</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon green"><i class="fa-solid fa-briefcase"></i></div>
        <div>
          <div class="stat-val">${stats.jobs_approved}</div>
          <div class="stat-lbl">Tin đang hiển thị</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon yellow"><i class="fa-solid fa-clock"></i></div>
        <div>
          <div class="stat-val">${stats.jobs_pending}</div>
          <div class="stat-lbl">Tin chờ duyệt</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon red"><i class="fa-solid fa-layer-group"></i></div>
        <div>
          <div class="stat-val">${stats.total_jobs}</div>
          <div class="stat-lbl">Tổng tin tuyển dụng</div>
        </div>
      </div>
    </div>

    ${stats.jobs_pending > 0 ? `
      <div class="notice-box">
        <div class="d-flex align-center gap-2">
          <i class="fa-solid fa-circle-exclamation"></i>
          <div>Hiện có <strong>${stats.jobs_pending} tin tuyển dụng</strong> đang chờ Admin kiểm duyệt trước khi hiển thị công khai.</div>
        </div>
        <button class="btn btn-primary btn-sm" onclick="adminJobFilterStatus='PENDING'; switchTab('moderate-jobs')">Duyệt ngay</button>
      </div>
    ` : ""}

    <div class="card">
      <div class="card-header">
        <div class="card-title"><i class="fa-solid fa-bolt"></i> Truy cập nhanh quản trị</div>
      </div>
      <div class="d-flex gap-3" style="flex-wrap: wrap;">
        <button class="btn btn-primary btn-sm" onclick="adminJobFilterStatus='PENDING'; switchTab('moderate-jobs')">
          <i class="fa-solid fa-shield-halved"></i> Hàng đợi duyệt tin (${stats.jobs_pending})
        </button>
        <button class="btn btn-secondary btn-sm" onclick="switchTab('manage-users')">
          <i class="fa-solid fa-users-gear"></i> Quản lý người dùng (${stats.total_users})
        </button>
      </div>
    </div>
  `;
}

async function openModerateJobModal(jobId) {
  let job;
  try {
    job = await api(`/api/admin/jobs/${jobId}`);
  } catch (err) {
    alert(err.message);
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
          <label class="form-label">Lý do (bắt buộc nếu Từ chối tin)</label>
          <textarea class="form-control" id="moderateReason" rows="2" placeholder="Nhập lý do từ chối hoặc ghi chú kiểm duyệt..."></textarea>
        </div>
        <div class="d-flex justify-between mt-3">
          <button type="button" class="btn btn-secondary" onclick="closeAppModal()">Đóng</button>
          <div class="d-flex gap-2">
            <button type="button" class="btn btn-danger" onclick="submitJobModeration(${job.id}, 'REJECTED')">
              <i class="fa-solid fa-xmark"></i> Từ chối tin
            </button>
            <button type="button" class="btn btn-success" onclick="submitJobModeration(${job.id}, 'APPROVED')">
              <i class="fa-solid fa-check"></i> Phê duyệt hiển thị
            </button>
          </div>
        </div>
      ` : `<div class="msg error" style="display:flex;">Tin đang ở trạng thái Bản nháp, nhà tuyển dụng chưa gửi duyệt.</div>`}
    `,
    "740px"
  );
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
    switchTab("moderate-jobs");
  } catch (err) {
    showMessage(msgEl, err.message, false);
  }
}

async function toggleUserStatus(userId) {
  if (!confirm("Bạn có chắc chắn muốn thay đổi trạng thái tài khoản #" + userId + " không?")) return;
  try {
    await api("/api/admin/users/" + userId + "/status", { method: "PATCH" });
    switchTab("manage-users");
  } catch (err) {
    alert("Lỗi: " + err.message);
  }
}
