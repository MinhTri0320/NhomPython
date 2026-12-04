// ==========================================================================
// RECRUITER DASHBOARD MODULE (Sprint 2 & 3: TRIS-43, 47, 51, 55, 91, 95)
// ==========================================================================

let recruiterJobs = [];
let recruiterCompany = null;
let recruiterFilterStatus = "";
let catalogCategories = [];
let catalogLocations = [];
let recruiterAppsCache = [];
let recruiterAppJobFilter = "";
let recruiterAppStatusFilter = "";
let recruiterJobFlash = null;

async function ensureCatalogLoaded() {
  if (catalogCategories.length === 0) {
    catalogCategories = await api("/api/catalog/categories");
  }
  if (catalogLocations.length === 0) {
    catalogLocations = await api("/api/catalog/locations");
  }
}

async function renderRecruiterViews(tabId, container, title, subtitle, actions) {
  if (tabId === "company-profile") {
    title.textContent = "Hồ sơ thông tin công ty";
    subtitle.textContent = "Cập nhật thương hiệu tuyển dụng, logo và thông tin giới thiệu công ty";
    container.innerHTML = `<div class="card text-center" style="padding: 36px;"><i class="fa-solid fa-spinner fa-spin"></i> Đang tải hồ sơ công ty...</div>`;

    try {
      recruiterCompany = await api("/api/company/me");
    } catch (err) {
      container.innerHTML = `<div class="msg error" style="display:flex;">Không tải được thông tin công ty: ${escapeHtml(err.message)}</div>`;
      return;
    }

    renderCompanyProfileForm(container, recruiterCompany);
    return;
  }

  if (tabId === "manage-jobs") {
    title.textContent = "Quản lý tin tuyển dụng";
    subtitle.textContent = "Đăng tin, quản lý vị trí/yêu cầu và trạng thái hiển thị";
    actions.innerHTML = `
      <button class="btn btn-primary btn-sm" onclick="openRecruiterJobModal()">
        <i class="fa-solid fa-plus"></i> Đăng tin mới
      </button>
    `;

    container.innerHTML = `<div class="card text-center" style="padding: 36px;"><i class="fa-solid fa-spinner fa-spin"></i> Đang tải danh sách tin...</div>`;

    try {
      await ensureCatalogLoaded();
      const q = recruiterFilterStatus ? `?status=${encodeURIComponent(recruiterFilterStatus)}` : "";
      recruiterJobs = await api("/api/recruiter/jobs" + q);
    } catch (err) {
      container.innerHTML = `<div class="msg error" style="display:flex;">Không tải được tin tuyển dụng: ${escapeHtml(err.message)}</div>`;
      return;
    }

    renderRecruiterJobsTable(container);
    return;
  }

  if (tabId === "candidate-apps") {
    title.textContent = "Hồ sơ ứng viên ứng tuyển";
    subtitle.textContent = "Xem danh sách hồ sơ theo từng tin, mở CV và cập nhật trạng thái xử lý";
    actions.innerHTML = `
      <button class="btn btn-secondary btn-sm" onclick="switchTab('candidate-apps')">
        <i class="fa-solid fa-rotate"></i> Làm mới
      </button>
    `;
    container.innerHTML = `<div class="card text-center" style="padding: 36px;"><i class="fa-solid fa-spinner fa-spin"></i> Đang tải danh sách hồ sơ ứng tuyển...</div>`;

    try {
      const qs = new URLSearchParams();
      if (recruiterAppJobFilter) qs.set("job_id", recruiterAppJobFilter);
      if (recruiterAppStatusFilter) qs.set("status", recruiterAppStatusFilter);
      const qStr = qs.toString() ? "?" + qs.toString() : "";

      const [jobs, apps] = await Promise.all([
        api("/api/recruiter/jobs"),
        api("/api/recruiter/applications" + qStr),
      ]);
      recruiterJobs = jobs;
      recruiterAppsCache = apps;
    } catch (err) {
      container.innerHTML = `<div class="msg error" style="display:flex;">Không tải được danh sách hồ sơ: ${escapeHtml(err.message)}</div>`;
      return;
    }

    renderRecruiterApplicationsTable(container);
    return;
  }

  // Overview (Sprint 4: TRIS-115, 103, 107, 123)
  title.textContent = "Dashboard Nhà tuyển dụng";
  subtitle.textContent = "Thống kê hiệu quả tuyển dụng, cảnh báo hạn tin & hồ sơ quá hạn";
  actions.innerHTML = `
    <div class="d-flex gap-2" style="flex-wrap: wrap;">
      <button class="btn btn-secondary btn-sm" onclick="exportRecruiterReport('excel')">
        <i class="fa-solid fa-file-excel" style="color: var(--success);"></i> Xuất Excel
      </button>
      <button class="btn btn-secondary btn-sm" onclick="exportRecruiterReport('pdf')">
        <i class="fa-solid fa-file-pdf" style="color: var(--danger);"></i> Xuất PDF
      </button>
      <button class="btn btn-primary btn-sm" onclick="openRecruiterJobModal()">
        <i class="fa-solid fa-plus"></i> Đăng tin mới
      </button>
    </div>
  `;

  container.innerHTML = `<div class="card text-center" style="padding: 36px;"><i class="fa-solid fa-spinner fa-spin"></i> Đang tải thống kê tuyển dụng...</div>`;

  let dash = null;
  let company = null;
  try {
    [dash, company] = await Promise.all([
      api("/api/recruiter/dashboard"),
      api("/api/company/me"),
    ]);
    recruiterCompany = company;
    if (typeof refreshUnreadCount === "function") refreshUnreadCount();
  } catch (err) {
    container.innerHTML = `<div class="msg error" style="display:flex;">Không tải được dữ liệu: ${escapeHtml(err.message)}</div>`;
    return;
  }

  const maxFunnel = Math.max(
    1,
    dash.cnt_submitted,
    dash.cnt_viewed,
    dash.cnt_interview,
    dash.cnt_hired,
    dash.cnt_rejected
  );
  const funnelRows = [
    { label: "Đã nộp (SUBMITTED)", val: dash.cnt_submitted, cls: "blue" },
    { label: "Đã xem (VIEWED)", val: dash.cnt_viewed, cls: "yellow" },
    { label: "Mời phỏng vấn (INTERVIEW)", val: dash.cnt_interview, cls: "blue" },
    { label: "Trúng tuyển (HIRED)", val: dash.cnt_hired, cls: "green" },
    { label: "Từ chối (REJECTED)", val: dash.cnt_rejected, cls: "red" },
  ];

  container.innerHTML = `
    <div class="stat-grid">
      <div class="stat-card">
        <div class="stat-icon blue"><i class="fa-solid fa-bullhorn"></i></div>
        <div>
          <div class="stat-val">${dash.active_jobs} / ${dash.total_jobs}</div>
          <div class="stat-lbl">Tin đang hiển thị (${dash.pending_jobs} chờ duyệt)</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon green"><i class="fa-solid fa-users"></i></div>
        <div>
          <div class="stat-val">${dash.total_applications}</div>
          <div class="stat-lbl">Tổng hồ sơ ứng tuyển</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon yellow"><i class="fa-solid fa-eye"></i></div>
        <div>
          <div class="stat-val">${dash.total_views}</div>
          <div class="stat-lbl">Tổng lượt xem tin</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon red"><i class="fa-solid fa-award"></i></div>
        <div>
          <div class="stat-val">${dash.hired_rate_pct}%</div>
          <div class="stat-lbl">Tỷ lệ trúng tuyển (${dash.cnt_hired} UV)</div>
        </div>
      </div>
    </div>

    ${(dash.expiring_soon.length > 0 || dash.overdue_applications.length > 0) ? `
      <div class="alert-grid-2">
        <div class="card" style="margin-bottom: 0; border-color: ${dash.expiring_soon.length ? 'var(--warning-border)' : 'var(--border)'};">
          <div class="card-header">
            <div class="card-title"><i class="fa-solid fa-calendar-xmark" style="color: var(--warning);"></i> Tin sắp hết hạn (&le; 7 ngày)</div>
            <span class="badge badge-warning">${dash.expiring_soon.length}</span>
          </div>
          ${dash.expiring_soon.length === 0
            ? `<p style="color: var(--text-muted); font-size: 0.88rem;">Không có tin nào sắp hết hạn trong 7 ngày tới.</p>`
            : `<div style="display:flex; flex-direction:column; gap:8px;">
                ${dash.expiring_soon.slice(0, 5).map((j) => `
                  <div class="d-flex justify-between align-center" style="padding:8px 10px; background: var(--warning-bg); border-radius: var(--radius-sm); font-size:0.86rem;">
                    <div>
                      <strong>${escapeHtml(j.title)}</strong>
                      <div style="font-size:0.78rem; color: var(--text-muted);">Hạn: ${formatDate(j.deadline)}</div>
                    </div>
                    <span class="badge badge-danger">${j.days_left === 0 ? 'Hôm nay' : `Còn ${j.days_left} ngày`}</span>
                  </div>
                `).join("")}
              </div>`
          }
        </div>

        <div class="card" style="margin-bottom: 0; border-color: ${dash.overdue_applications.length ? 'var(--danger-border)' : 'var(--border)'};">
          <div class="card-header">
            <div class="card-title"><i class="fa-solid fa-hourglass-half" style="color: var(--danger);"></i> Hồ sơ chưa xử lý quá 3 ngày</div>
            <span class="badge badge-danger">${dash.overdue_applications.length}</span>
          </div>
          ${dash.overdue_applications.length === 0
            ? `<p style="color: var(--text-muted); font-size: 0.88rem;">Tất cả hồ sơ đều được xử lý kịp thời.</p>`
            : `<div style="display:flex; flex-direction:column; gap:8px;">
                ${dash.overdue_applications.slice(0, 5).map((a) => `
                  <div class="d-flex justify-between align-center" style="padding:8px 10px; background: var(--danger-bg); border-radius: var(--radius-sm); font-size:0.86rem;">
                    <div>
                      <strong>${escapeHtml(a.candidate_name)}</strong>
                      <div style="font-size:0.78rem; color: var(--text-muted);">${escapeHtml(a.job_title)}</div>
                    </div>
                    <button class="btn btn-secondary btn-sm" onclick="recruiterAppJobFilter='${a.job_id}'; switchTab('candidate-apps')">
                      Quá ${a.days_waiting} ngày &rarr;
                    </button>
                  </div>
                `).join("")}
              </div>`
          }
        </div>
      </div>
    ` : ""}

    <div class="chart-grid-2">
      <div class="card" style="margin-bottom: 0;">
        <div class="card-header">
          <div class="card-title"><i class="fa-solid fa-filter"></i> Phễu xử lý hồ sơ</div>
        </div>
        <div class="funnel-list">
          ${funnelRows.map((r) => `
            <div class="funnel-row">
              <div class="funnel-meta">
                <span>${r.label}</span>
                <strong>${r.val}</strong>
              </div>
              <div class="funnel-track">
                <div class="funnel-fill ${r.cls}" style="width: ${Math.round((r.val / maxFunnel) * 100)}%;"></div>
              </div>
            </div>
          `).join("")}
        </div>
      </div>

      <div class="card" style="margin-bottom: 0;">
        <div class="card-header">
          <div class="card-title"><i class="fa-solid fa-building"></i> Thông tin doanh nghiệp</div>
          <button class="btn btn-secondary btn-sm" onclick="switchTab('company-profile')">Chỉnh sửa</button>
        </div>
        <p style="font-weight: 600; font-size: 1.05rem; margin-bottom: 6px;">${escapeHtml(recruiterCompany.name)}</p>
        <p style="font-size: 0.88rem; color: var(--text-muted); margin-bottom: 12px;">
          ${escapeHtml(recruiterCompany.address || "Chưa cập nhật địa chỉ")}
        </p>
        <div class="d-flex gap-2" style="flex-wrap: wrap;">
          <button class="btn btn-primary btn-sm" onclick="switchTab('candidate-apps')">
            <i class="fa-solid fa-users"></i> Xử lý hồ sơ (${dash.cnt_submitted + dash.cnt_viewed})
          </button>
          <button class="btn btn-secondary btn-sm" onclick="switchTab('manage-jobs')">
            <i class="fa-solid fa-list-check"></i> Quản lý tin (${dash.total_jobs})
          </button>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <div class="card-title"><i class="fa-solid fa-chart-column"></i> Hiệu quả theo từng tin tuyển dụng</div>
        <button class="btn btn-secondary btn-sm" onclick="switchTab('manage-jobs')">Quản lý tất cả &rarr;</button>
      </div>
      ${dash.job_stats.length === 0
        ? `<p style="color: var(--text-muted); font-size: 0.9rem;">Bạn chưa có tin tuyển dụng nào. Hãy bấm <strong>Đăng tin mới</strong> để bắt đầu!</p>`
        : `<div class="table-responsive">
            <table>
              <thead>
                <tr>
                  <th>Tiêu đề tin</th>
                  <th>Trạng thái</th>
                  <th>Hạn nộp</th>
                  <th>Lượt xem</th>
                  <th>Hồ sơ</th>
                  <th>Chờ xử lý</th>
                  <th>Phỏng vấn</th>
                  <th>Trúng tuyển</th>
                </tr>
              </thead>
              <tbody>
                ${dash.job_stats.slice(0, 8).map((j) => {
                  const st = JOB_STATUS_NAMES[j.status] || { label: j.status, badge: "badge-neutral" };
                  return `
                    <tr>
                      <td><strong>${escapeHtml(j.title)}</strong></td>
                      <td><span class="badge ${st.badge}">${st.label}</span></td>
                      <td>${formatDate(j.deadline)}</td>
                      <td>${j.view_count}</td>
                      <td><strong>${j.total_applications}</strong></td>
                      <td><span class="badge ${j.pending_count > 0 ? 'badge-warning' : 'badge-neutral'}">${j.pending_count}</span></td>
                      <td>${j.interview_count}</td>
                      <td><span class="badge badge-success">${j.hired_count}</span></td>
                    </tr>
                  `;
                }).join("")}
              </tbody>
            </table>
          </div>`
      }
    </div>
  `;
}

async function exportRecruiterReport(format) {
  const ext = format === "pdf" ? "pdf" : "xlsx";
  try {
    await apiDownload(`/api/recruiter/reports/export?format=${format}`, `bao_cao_tuyen_dung.${ext}`);
  } catch (err) {
    await showAlertDialog({ title: "Lỗi xuất báo cáo", message: err.message });
  }
}

// --- TRIS-43: Hồ sơ công ty ---
function renderCompanyProfileForm(container, company) {
  const initial = (company.name || "C").charAt(0).toUpperCase();
  const logoHtml = company.logo_url
    ? `<img src="${resolveMediaUrl(company.logo_url)}" alt="Logo công ty">`
    : escapeHtml(initial);

  container.innerHTML = `
    <div class="card" style="max-width: 820px;">
      <div class="card-header">
        <div class="card-title"><i class="fa-solid fa-building"></i> Thông tin doanh nghiệp</div>
      </div>

      <div class="media-preview-box">
        <div class="media-preview-img">${logoHtml}</div>
        <div style="flex: 1;">
          <div style="font-weight: 600;">Logo công ty</div>
          <div style="font-size: 0.82rem; color: var(--text-muted); margin-bottom: 8px;">Chấp nhận PNG, JPG, WEBP tối đa 2MB. Logo sẽ hiển thị trên các tin tuyển dụng.</div>
          <input type="file" id="companyLogoInput" accept=".png,.jpg,.jpeg,.webp" style="display:none;">
          <button type="button" class="btn btn-secondary btn-sm" onclick="document.getElementById('companyLogoInput').click()">
            <i class="fa-solid fa-image"></i> Tải lên logo mới
          </button>
        </div>
      </div>

      <div id="companyMsg" class="msg"></div>

      <form id="companyForm">
        <div class="form-group">
          <label class="form-label">Tên công ty / Doanh nghiệp <span style="color:var(--danger)">*</span></label>
          <input type="text" class="form-control" name="name" value="${escapeHtml(company.name)}" required>
        </div>
        <div class="form-grid-2">
          <div class="form-group">
            <label class="form-label">Địa chỉ trụ sở</label>
            <input type="text" class="form-control" name="address" value="${escapeHtml(company.address || '')}" placeholder="VD: Tầng 10, Cầu Giấy, Hà Nội">
          </div>
          <div class="form-group">
            <label class="form-label">Website công ty</label>
            <input type="url" class="form-control" name="website" value="${escapeHtml(company.website || '')}" placeholder="https://company.com">
          </div>
        </div>
        <div class="form-group">
          <label class="form-label">Giới thiệu về công ty</label>
          <textarea class="form-control" name="description" rows="4" placeholder="Mô tả lĩnh vực hoạt động, văn hóa doanh nghiệp, quy mô...">${escapeHtml(company.description || '')}</textarea>
        </div>
        <button type="submit" class="btn btn-primary">
          <i class="fa-solid fa-floppy-disk"></i> Lưu thông tin công ty
        </button>
      </form>
    </div>
  `;

  document.getElementById("companyLogoInput")?.addEventListener("change", async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const fd = new FormData();
    fd.append("file", file);
    try {
      recruiterCompany = await api("/api/company/me/logo", { method: "POST", body: fd });
      currentUser.avatar_url = recruiterCompany.logo_url;
      saveUser(currentUser);
      renderUserAvatar(document.getElementById("topAvatar"), currentUser.full_name, currentUser.avatar_url);
      renderUserAvatar(document.getElementById("sideAvatar"), currentUser.full_name, currentUser.avatar_url);
      renderCompanyProfileForm(container, recruiterCompany);
      showMessage(document.getElementById("companyMsg"), "Cập nhật logo công ty thành công!", true);
    } catch (err) {
      showMessage(document.getElementById("companyMsg"), err.message, false);
    }
  });

  document.getElementById("companyForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = e.target;
    const msgEl = document.getElementById("companyMsg");
    try {
      recruiterCompany = await api("/api/company/me", {
        method: "PUT",
        body: JSON.stringify({
          name: f.name.value.trim(),
          address: f.address.value.trim() || null,
          website: f.website.value.trim() || null,
          description: f.description.value.trim() || null,
        }),
      });
      showMessage(msgEl, "Đã lưu hồ sơ công ty vào CSDL!", true);
    } catch (err) {
      showMessage(msgEl, err.message, false);
    }
  });
}

// --- TRIS-47, TRIS-51, TRIS-55: Bảng tin tuyển dụng ---
function renderRecruiterJobsTable(container) {
  const statusOptions = [
    { val: "", label: "Tất cả trạng thái" },
    { val: "DRAFT", label: "Bản nháp" },
    { val: "PENDING", label: "Chờ duyệt" },
    { val: "APPROVED", label: "Đang hiển thị" },
    { val: "REJECTED", label: "Bị từ chối" },
    { val: "HIDDEN", label: "Đang ẩn" },
    { val: "CLOSED", label: "Đã đóng" },
  ];

  const flashHtml = recruiterJobFlash
    ? `<div class="msg ${recruiterJobFlash.type === "warning" ? "" : "ok"}" style="display:flex; margin-bottom:14px;${recruiterJobFlash.type === "warning" ? " background:var(--warning-bg); color:var(--warning); border:1px solid var(--warning);" : ""}"><i class="fa-solid ${recruiterJobFlash.type === "warning" ? "fa-shield-halved" : "fa-circle-check"}"></i> <span>${escapeHtml(recruiterJobFlash.text)}</span></div>`
    : "";
  recruiterJobFlash = null;

  container.innerHTML = `
    <div class="card">
      ${flashHtml}
      <div class="filter-bar">
        <div class="d-flex align-center gap-2">
          <label style="font-size: 0.9rem; font-weight: 600;">Lọc trạng thái:</label>
          <select class="form-select" style="width: auto; padding: 6px 12px;" id="recruiterStatusFilter">
            ${statusOptions.map((o) => `<option value="${o.val}" ${recruiterFilterStatus === o.val ? 'selected' : ''}>${o.label}</option>`).join("")}
          </select>
        </div>
        <div style="font-size: 0.85rem; color: var(--text-muted);">Hiển thị <strong>${recruiterJobs.length}</strong> tin tuyển dụng</div>
      </div>

      ${recruiterJobs.length === 0
        ? `<div class="empty-state">
            <i class="fa-solid fa-briefcase" style="font-size: 2rem; color: var(--text-light); margin-bottom: 10px;"></i>
            <p>Không có tin tuyển dụng nào phù hợp.</p>
          </div>`
        : `<div class="table-responsive">
            <table>
              <thead>
                <tr>
                  <th>Tin tuyển dụng</th>
                  <th>Ngành / Địa điểm</th>
                  <th>Mức lương</th>
                  <th>Hạn nộp</th>
                  <th>Trạng thái</th>
                  <th>Thao tác</th>
                </tr>
              </thead>
              <tbody>
                ${recruiterJobs.map((j) => {
                  const st = JOB_STATUS_NAMES[j.status] || { label: j.status, badge: "badge-neutral" };
                  return `
                    <tr>
                      <td>
                        <div><strong>${escapeHtml(j.title)}</strong></div>
                        <div style="font-size: 0.78rem; color: var(--text-muted);">
                          ${(j.positions || []).length} vị trí &bull; ${(j.requirements || []).length} yêu cầu &bull; SL: ${j.quantity}
                        </div>
                        ${j.status === 'REJECTED' && j.rejection_reason
                          ? `<div class="reject-reason"><i class="fa-solid fa-circle-exclamation"></i> Lý do từ chối: ${escapeHtml(j.rejection_reason)}</div>`
                          : ""}
                        ${j.status === 'PENDING' && j.moderation_note
                          ? `<div style="font-size: 0.78rem; color: var(--warning); margin-top: 4px;"><i class="fa-solid fa-shield-halved"></i> ${escapeHtml(j.moderation_note)}</div>`
                          : ""}
                      </td>
                      <td>
                        <div>${escapeHtml(j.category_name)}</div>
                        <div style="font-size: 0.8rem; color: var(--text-muted);">${escapeHtml(j.location_name)}</div>
                      </td>
                      <td style="white-space: nowrap;">${formatSalaryRange(j.salary_min, j.salary_max)}</td>
                      <td style="white-space: nowrap;">${formatDate(j.deadline)}</td>
                      <td><span class="badge ${st.badge}">${st.label}</span></td>
                      <td>
                        <div class="d-flex gap-2" style="flex-wrap: wrap;">
                          <button class="btn btn-primary btn-sm" onclick="openJobApplicationsTab(${j.id})" title="Xem hồ sơ ứng viên nộp vào tin này">
                            <i class="fa-solid fa-users"></i> Hồ sơ
                          </button>
                          <button class="btn btn-secondary btn-sm" onclick="openPositionsReqModal(${j.id})" title="Quản lý vị trí & yêu cầu">
                            <i class="fa-solid fa-list-ul"></i> Vị trí/YC
                          </button>
                          ${j.status !== 'CLOSED' ? `
                            <button class="btn btn-secondary btn-sm" onclick="openRecruiterJobModal(${j.id})" title="Sửa tin">
                              <i class="fa-solid fa-pen"></i>
                            </button>
                          ` : ""}
                          ${j.status === 'DRAFT' ? `
                            <button class="btn btn-primary btn-sm" onclick="changeRecruiterJobStatus(${j.id}, 'APPROVED')">Đăng tin</button>
                          ` : ""}
                          ${j.status === 'REJECTED' ? `
                            <button class="btn btn-primary btn-sm" onclick="changeRecruiterJobStatus(${j.id}, 'PENDING')">Gửi duyệt lại</button>
                          ` : ""}
                          ${j.status === 'APPROVED' ? `
                            <button class="btn btn-secondary btn-sm" onclick="changeRecruiterJobStatus(${j.id}, 'HIDDEN')" title="Tạm ẩn tin"><i class="fa-solid fa-eye-slash"></i></button>
                          ` : ""}
                          ${j.status === 'HIDDEN' ? `
                            <button class="btn btn-success btn-sm" onclick="changeRecruiterJobStatus(${j.id}, 'APPROVED')" title="Hiện lại tin"><i class="fa-solid fa-eye"></i></button>
                          ` : ""}
                          ${j.status !== 'CLOSED' ? `
                            <button class="btn btn-secondary btn-sm" onclick="changeRecruiterJobStatus(${j.id}, 'CLOSED')" title="Đóng tin"><i class="fa-solid fa-lock"></i></button>
                          ` : ""}
                          <button class="btn btn-danger btn-sm" onclick="deleteRecruiterJob(${j.id})" title="Xóa tin">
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

  document.getElementById("recruiterStatusFilter")?.addEventListener("change", (e) => {
    recruiterFilterStatus = e.target.value;
    switchTab("manage-jobs");
  });
}

const JOB_TITLE_PLACEHOLDERS_BY_SLUG = {
  "cong-nghe-thong-tin": "VD: Lập trình viên Python / FastAPI, Kỹ sư Frontend React",
  "kinh-doanh-ban-hang": "VD: Nhân viên Kinh doanh B2B, Chuyên viên Tư vấn Bán hàng",
  "marketing-truyen-thong": "VD: Chuyên viên Digital Marketing, Nhân viên Content & Social Media",
  "ke-toan-kiem-toan": "VD: Kế toán Tổng hợp, Chuyên viên Kiểm toán Nội bộ",
  "nhan-su-hanh-chinh": "VD: Chuyên viên Tuyển dụng (HR), Nhân viên Hành chính - Nhân sự (C&B)",
  "thiet-ke-sang-tao": "VD: UI/UX Designer, Nhân viên Thiết kế Đồ họa (Graphic Designer)",
  "giao-duc-dao-tao": "VD: Giảng viên Tiếng Anh / IELTS, Chuyên viên Đào tạo Nội bộ (L&D)",
  "san-xuat-ky-thuat": "VD: Kỹ sư Tự động hóa (PLC), Kỹ sư Quản lý Chất lượng (QA/QC)",
  "y-te-duoc": "VD: Trình Dược viên ETC / OTC, Dược sĩ Nhà thuốc",
  khac: "VD: Nhân viên Điều phối Logistics, Chuyên viên Chăm sóc Khách hàng",
};

function getJobTitlePlaceholder(categoryId) {
  const cat = catalogCategories.find((c) => Number(c.id) === Number(categoryId));
  if (!cat) return "VD: Nhập tiêu đề vị trí cần tuyển dụng";
  return JOB_TITLE_PLACEHOLDERS_BY_SLUG[cat.slug] || `VD: Chuyên viên / Nhân viên ${cat.name}`;
}

// --- Modal tạo / sửa tin tuyển dụng (TRIS-47 & TRIS-51) ---
async function openRecruiterJobModal(jobId = null) {
  try {
    await ensureCatalogLoaded();
  } catch (err) {
    await showAlertDialog({ title: "Lỗi tải danh mục", message: "Không tải được danh mục ngành nghề / địa điểm: " + err.message });
    return;
  }

  let job = null;
  if (jobId) {
    job = recruiterJobs.find((j) => j.id === jobId);
    if (!job) {
      job = await api(`/api/recruiter/jobs/${jobId}`);
    }
  }

  const defaultDeadline = new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toISOString().slice(0, 10);
  const initialCategoryId = job?.category_id ?? catalogCategories[0]?.id;

  openAppModal(
    job ? '<i class="fa-solid fa-pen"></i> Chỉnh sửa tin tuyển dụng' : '<i class="fa-solid fa-plus-circle"></i> Đăng tin tuyển dụng mới',
    `
      <div id="jobModalMsg" class="msg"></div>
      <form id="recruiterJobForm">
        <div class="form-group">
          <label class="form-label">Tiêu đề công việc <span style="color:var(--danger)">*</span></label>
          <input type="text" class="form-control" name="title" value="${escapeHtml(job?.title || '')}" placeholder="${escapeHtml(getJobTitlePlaceholder(initialCategoryId))}" required>
        </div>

        <div class="form-grid-2">
          <div class="form-group">
            <label class="form-label">Ngành nghề <span style="color:var(--danger)">*</span></label>
            <select class="form-select" name="category_id" required>
              ${catalogCategories.map((c) => `<option value="${c.id}" ${job?.category_id === c.id ? 'selected' : ''}>${escapeHtml(c.name)}</option>`).join("")}
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">Địa điểm <span style="color:var(--danger)">*</span></label>
            <select class="form-select" name="location_id" required>
              ${catalogLocations.map((l) => `<option value="${l.id}" ${job?.location_id === l.id ? 'selected' : ''}>${escapeHtml(l.name)}</option>`).join("")}
            </select>
          </div>
        </div>

        <div class="form-grid-2">
          <div class="form-group">
            <label class="form-label">Mức lương tối thiểu (VNĐ)</label>
            <input type="number" class="form-control" name="salary_min" min="0" value="${job?.salary_min ?? ''}" placeholder="12000000">
          </div>
          <div class="form-group">
            <label class="form-label">Mức lương tối đa (VNĐ)</label>
            <input type="number" class="form-control" name="salary_max" min="0" value="${job?.salary_max ?? ''}" placeholder="25000000">
          </div>
        </div>

        <div class="form-grid-2">
          <div class="form-group">
            <label class="form-label">Hình thức làm việc</label>
            <select class="form-select" name="job_type">
              ${Object.entries(JOB_TYPE_NAMES).map(([k, v]) => `<option value="${k}" ${(job?.job_type || 'FULL_TIME') === k ? 'selected' : ''}>${v}</option>`).join("")}
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">Số lượng & Hạn nộp</label>
            <div style="display:grid; grid-template-columns: 90px 1fr; gap: 8px;">
              <input type="number" class="form-control" name="quantity" min="1" value="${job?.quantity || 1}" title="Số lượng tuyển" required>
              <input type="date" class="form-control" name="deadline" value="${job?.deadline || defaultDeadline}" required>
            </div>
          </div>
        </div>

        <div class="form-group">
          <label class="form-label">Mô tả công việc <span style="color:var(--danger)">*</span></label>
          <textarea class="form-control" name="description" rows="4" placeholder="Mô tả chi tiết trách nhiệm công việc..." required>${escapeHtml(job?.description || '')}</textarea>
        </div>

        <div class="form-group">
          <label class="form-label">Quyền lợi được hưởng</label>
          <textarea class="form-control" name="benefits" rows="3" placeholder="Lương thưởng, bảo hiểm, chế độ đãi ngộ...">${escapeHtml(job?.benefits || '')}</textarea>
        </div>

        <div class="form-group" style="margin-bottom: 12px;">
          <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap; font-size:0.84rem; color:var(--text-muted);">
            <i class="fa-solid fa-circle-info" style="color: var(--primary);"></i>
            <span>Tin đạt chuẩn sẽ hiển thị ngay.</span>
            <button type="button" id="toggleJobPolicyBtn" style="background:none; border:none; padding:0; color:var(--primary); font-weight:600; cursor:pointer; text-decoration:underline; font-size:0.84rem;">Xem quy định kiểm duyệt</button>
          </div>
          <div id="jobModerationPolicyBox" class="hidden" style="margin-top:8px; padding:10px 12px; border-radius:var(--radius-sm); background:var(--secondary-light); border:1px solid var(--border); font-size:0.82rem; color:var(--text-muted); line-height:1.5;">
            <strong style="color:var(--text-main); display:block; margin-bottom:4px;">Quy định tự động chuyển Admin duyệt:</strong>
            <ul style="margin:0; padding-left:18px;">
              <li>Đăng tin trùng lặp tiêu đề hoặc nội dung quá 2 lần trong cùng công ty.</li>
              <li>Đăng vượt quá 4 tin tuyển dụng trong vòng 24 giờ.</li>
              <li>Nội dung chứa từ khóa nghi vấn (đặt cọc, thu phí ứng tuyển, việc nhẹ lương cao...).</li>
              <li>Tin từng bị Admin từ chối khi chỉnh sửa lại hoặc nhận từ 2 báo cáo vi phạm trở lên.</li>
            </ul>
          </div>
        </div>

        <div class="d-flex justify-between mt-4" style="gap: 10px; flex-wrap: wrap;">
          <button type="button" class="btn btn-secondary" onclick="closeAppModal()">Hủy</button>
          <div class="d-flex gap-2" style="flex-wrap: wrap;">
            ${(!job || job.status === 'DRAFT') ? `
              <button type="submit" class="btn btn-outline" id="saveDraftJobBtn" data-publish="false">
                <i class="fa-regular fa-file-lines"></i> Lưu bản nháp
              </button>
            ` : ""}
            <button type="submit" class="btn btn-primary" id="saveJobBtn" data-publish="true">
              <i class="fa-solid fa-paper-plane"></i> ${(!job || job.status === 'DRAFT') ? 'Đăng tin ngay' : 'Lưu thay đổi'}
            </button>
          </div>
        </div>
      </form>
    `,
    "720px"
  );

  const jobFormEl = document.getElementById("recruiterJobForm");
  const titleInputEl = jobFormEl?.querySelector('input[name="title"]');
  const categorySelectEl = jobFormEl?.querySelector('select[name="category_id"]');
  if (categorySelectEl && titleInputEl) {
    categorySelectEl.addEventListener("change", () => {
      titleInputEl.placeholder = getJobTitlePlaceholder(categorySelectEl.value);
    });
  }

  const togglePolicyBtn = document.getElementById("toggleJobPolicyBtn");
  const policyBox = document.getElementById("jobModerationPolicyBox");
  if (togglePolicyBtn && policyBox) {
    togglePolicyBtn.addEventListener("click", () => {
      const isHidden = policyBox.classList.toggle("hidden");
      togglePolicyBtn.textContent = isHidden ? "Xem quy định kiểm duyệt" : "Ẩn quy định";
    });
  }

  let clickedPublish = true;
  const btn = document.getElementById("saveJobBtn");
  const draftBtn = document.getElementById("saveDraftJobBtn");
  btn?.addEventListener("click", () => { clickedPublish = true; });
  draftBtn?.addEventListener("click", () => { clickedPublish = false; });

  jobFormEl.addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = e.target;
    const msgEl = document.getElementById("jobModalMsg");
    const submitForReview = e.submitter?.dataset?.publish !== undefined
      ? e.submitter.dataset.publish !== "false"
      : clickedPublish;

    const payload = {
      title: f.title.value.trim(),
      category_id: Number(f.category_id.value),
      location_id: Number(f.location_id.value),
      salary_min: f.salary_min.value ? Number(f.salary_min.value) : null,
      salary_max: f.salary_max.value ? Number(f.salary_max.value) : null,
      job_type: f.job_type.value,
      quantity: Number(f.quantity.value || 1),
      deadline: f.deadline.value,
      description: f.description.value.trim(),
      benefits: f.benefits.value.trim() || null,
      submit_for_review: submitForReview,
    };

    if (btn) btn.disabled = true;
    if (draftBtn) draftBtn.disabled = true;
    try {
      let savedJob;
      if (job) {
        savedJob = await api(`/api/recruiter/jobs/${job.id}`, { method: "PUT", body: JSON.stringify(payload) });
      } else {
        savedJob = await api("/api/recruiter/jobs", { method: "POST", body: JSON.stringify(payload) });
      }

      if (savedJob?.status === "APPROVED") {
        recruiterJobFlash = {
          type: "success",
          text: job
            ? "Đã cập nhật tin tuyển dụng và hiển thị công khai trên trang Việc làm!"
            : "Đăng tin thành công và đã hiển thị công khai trên trang Việc làm!",
        };
      } else if (savedJob?.status === "PENDING") {
        recruiterJobFlash = {
          type: "warning",
          text: savedJob.moderation_note
            ? `Tin đã chuyển vào hàng chờ Admin duyệt (${savedJob.moderation_note}).`
            : "Tin đã chuyển vào hàng chờ Admin kiểm duyệt.",
        };
      } else if (savedJob?.status === "DRAFT") {
        recruiterJobFlash = {
          type: "success",
          text: "Đã lưu bản nháp tin tuyển dụng.",
        };
      }

      closeAppModal();
      switchTab("manage-jobs");
    } catch (err) {
      showMessage(msgEl, err.message, false);
      if (btn) btn.disabled = false;
      if (draftBtn) draftBtn.disabled = false;
    }
  });
}

async function changeRecruiterJobStatus(jobId, newStatus) {
  const configs = {
    PENDING: {
      title: "Gửi duyệt lại tin tuyển dụng",
      message: "Bạn chắc chắn muốn gửi lại tin này cho Admin duyệt?",
      confirmText: "Gửi duyệt",
      variant: "primary",
      icon: "fa-paper-plane",
    },
    HIDDEN: {
      title: "Tạm ẩn tin tuyển dụng",
      message: "Tin sẽ tạm thời không hiển thị trên trang Tìm việc. Bạn có thể bật hiển thị lại bất cứ lúc nào.",
      confirmText: "Ẩn tin",
      variant: "warning",
      icon: "fa-eye-slash",
    },
    APPROVED: {
      title: "Đăng / Hiển thị tin tuyển dụng",
      message: "Bạn chắc chắn muốn đăng hiển thị tin tuyển dụng này?",
      confirmText: "Xác nhận",
      variant: "primary",
      icon: "fa-eye",
    },
    CLOSED: {
      title: "Đóng tin tuyển dụng",
      message: "Sau khi đóng, tin tuyển dụng sẽ ngừng nhận hồ sơ và không thể mở sửa lại.",
      confirmText: "Đóng tin",
      variant: "danger",
      icon: "fa-lock",
    },
  };
  const cfg = configs[newStatus] || {
    title: "Thay đổi trạng thái",
    message: `Bạn chắc chắn muốn chuyển sang trạng thái ${newStatus}?`,
    confirmText: "Xác nhận",
    variant: "primary",
    icon: "fa-circle-question",
  };
  const ok = await showConfirmDialog(cfg);
  if (!ok) return;
  try {
    const updatedJob = await api(`/api/recruiter/jobs/${jobId}/status`, {
      method: "PATCH",
      body: JSON.stringify({ status: newStatus }),
    });
    if (newStatus === "APPROVED" || newStatus === "PENDING") {
      if (updatedJob?.status === "APPROVED") {
        recruiterJobFlash = {
          type: "success",
          text: "Tin tuyển dụng đã được đăng hiển thị công khai!",
        };
      } else if (updatedJob?.status === "PENDING") {
        recruiterJobFlash = {
          type: "warning",
          text: updatedJob.moderation_note
            ? `Tin đã chuyển vào hàng chờ Admin kiểm duyệt (${updatedJob.moderation_note}).`
            : "Tin đã chuyển vào hàng chờ Admin kiểm duyệt.",
        };
      }
    }
    switchTab("manage-jobs");
  } catch (err) {
    await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
  }
}

async function deleteRecruiterJob(jobId) {
  const ok = await showConfirmDialog({
    title: "Xác nhận xóa tin tuyển dụng",
    message: "Bạn chắc chắn muốn xóa vĩnh viễn tin tuyển dụng này? Hành động này không thể hoàn tác.",
    confirmText: "Xóa vĩnh viễn",
    variant: "danger",
    icon: "fa-trash",
  });
  if (!ok) return;
  try {
    await api(`/api/recruiter/jobs/${jobId}`, { method: "DELETE" });
    switchTab("manage-jobs");
  } catch (err) {
    await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
  }
}

// --- TRIS-55: Modal quản lý vị trí & yêu cầu công việc ---
async function openPositionsReqModal(jobId) {
  let job;
  try {
    job = await api(`/api/recruiter/jobs/${jobId}`);
  } catch (err) {
    await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
    return;
  }

  const positions = job.positions || [];
  const reqs = job.requirements || [];

  openAppModal(
    `<i class="fa-solid fa-list-ul"></i> Vị trí & Yêu cầu: ${escapeHtml(job.title)}`,
    `
      <div id="posReqMsg" class="msg"></div>

      <h4 style="margin-bottom: 10px; font-size: 1rem;">1. Các vị trí cần tuyển (${positions.length})</h4>
      <div style="margin-bottom: 12px;">
        ${positions.length === 0
          ? `<p style="font-size: 0.85rem; color: var(--text-muted);">Chưa tách vị trí con (đang áp dụng chung cho tin).</p>`
          : positions.map((p) => `
              <div class="req-row">
                <div><strong>${escapeHtml(p.title)}</strong> <span class="badge badge-primary">SL: ${p.quantity}</span></div>
                <button class="icon-btn danger" onclick="deleteJobPosition(${job.id}, ${p.id})" title="Xóa vị trí"><i class="fa-solid fa-trash"></i></button>
              </div>
            `).join("")
        }
      </div>

      <form id="addPosForm" style="display:grid; grid-template-columns: 1fr 90px auto; gap: 8px; margin-bottom: 24px;">
        <input type="text" class="form-control" name="title" placeholder="Tên vị trí (VD: Backend Python)" required>
        <input type="number" class="form-control" name="quantity" min="1" value="1" required>
        <button type="submit" class="btn btn-primary btn-sm"><i class="fa-solid fa-plus"></i> Thêm vị trí</button>
      </form>

      <hr style="border: none; border-top: 1px solid var(--border); margin: 16px 0;">

      <h4 style="margin-bottom: 10px; font-size: 1rem;">2. Yêu cầu công việc (${reqs.length})</h4>
      <div style="margin-bottom: 12px;">
        ${reqs.length === 0
          ? `<p style="font-size: 0.85rem; color: var(--text-muted);">Chưa có yêu cầu chi tiết.</p>`
          : reqs.map((r) => `
              <div class="req-row">
                <div>
                  <span class="badge badge-neutral">${REQ_TYPE_NAMES[r.type] || r.type}</span>
                  <span class="badge ${r.is_required ? 'badge-warning' : 'badge-neutral'}">${r.is_required ? 'Bắt buộc' : 'Ưu tiên'}</span>
                  <span style="margin-left: 6px;">${escapeHtml(r.content)}</span>
                </div>
                <button class="icon-btn danger" onclick="deleteJobRequirement(${job.id}, ${r.id})" title="Xóa yêu cầu"><i class="fa-solid fa-trash"></i></button>
              </div>
            `).join("")
        }
      </div>

      <form id="addReqForm">
        <div class="form-grid-2">
          <div class="form-group">
            <label class="form-label">Loại yêu cầu</label>
            <select class="form-select" name="type">
              ${Object.entries(REQ_TYPE_NAMES).map(([k, v]) => `<option value="${k}">${v}</option>`).join("")}
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">Áp dụng cho vị trí</label>
            <select class="form-select" name="position_id">
              <option value="">Toàn bộ tin tuyển dụng</option>
              ${positions.map((p) => `<option value="${p.id}">${escapeHtml(p.title)}</option>`).join("")}
            </select>
          </div>
        </div>
        <div class="form-group">
          <label class="form-label">Nội dung yêu cầu <span style="color:var(--danger)">*</span></label>
          <input type="text" class="form-control" name="content" placeholder="VD: Có tối thiểu 1 năm kinh nghiệm Python / FastAPI" required>
        </div>
        <div class="d-flex justify-between align-center">
          <label style="display:flex; align-items:center; gap:6px; font-size:0.88rem; cursor:pointer;">
            <input type="checkbox" name="is_required" checked style="width:auto;">
            <span>Yêu cầu bắt buộc</span>
          </label>
          <button type="submit" class="btn btn-primary btn-sm"><i class="fa-solid fa-plus"></i> Thêm yêu cầu</button>
        </div>
      </form>
    `,
    "720px"
  );

  document.getElementById("addPosForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = e.target;
    try {
      await api(`/api/recruiter/jobs/${job.id}/positions`, {
        method: "POST",
        body: JSON.stringify({ title: f.title.value.trim(), quantity: Number(f.quantity.value || 1) }),
      });
      await openPositionsReqModal(job.id);
      if (currentTab === "manage-jobs") switchTab("manage-jobs");
    } catch (err) {
      showMessage(document.getElementById("posReqMsg"), err.message, false);
    }
  });

  document.getElementById("addReqForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = e.target;
    try {
      await api(`/api/recruiter/jobs/${job.id}/requirements`, {
        method: "POST",
        body: JSON.stringify({
          position_id: f.position_id.value ? Number(f.position_id.value) : null,
          type: f.type.value,
          content: f.content.value.trim(),
          is_required: f.is_required.checked,
        }),
      });
      await openPositionsReqModal(job.id);
      if (currentTab === "manage-jobs") switchTab("manage-jobs");
    } catch (err) {
      showMessage(document.getElementById("posReqMsg"), err.message, false);
    }
  });
}

async function deleteJobPosition(jobId, posId) {
  const ok = await showConfirmDialog({
    title: "Xóa vị trí tuyển dụng",
    message: "Bạn có chắc chắn muốn xóa vị trí tuyển dụng này?",
    confirmText: "Xóa",
    variant: "danger",
    icon: "fa-trash",
  });
  if (!ok) return;
  try {
    await api(`/api/recruiter/jobs/${jobId}/positions/${posId}`, { method: "DELETE" });
    await openPositionsReqModal(jobId);
  } catch (err) {
    await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
  }
}

async function deleteJobRequirement(jobId, reqId) {
  const ok = await showConfirmDialog({
    title: "Xóa yêu cầu công việc",
    message: "Bạn có chắc chắn muốn xóa yêu cầu công việc này?",
    confirmText: "Xóa",
    variant: "danger",
    icon: "fa-trash",
  });
  if (!ok) return;
  try {
    await api(`/api/recruiter/jobs/${jobId}/requirements/${reqId}`, { method: "DELETE" });
    await openPositionsReqModal(jobId);
  } catch (err) {
    await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
  }
}

// ==========================================================================
// TRIS-91 & TRIS-95: XEM HỒ SƠ THEO TIN, XEM CV & CẬP NHẬT TRẠNG THÁI
// ==========================================================================
function openJobApplicationsTab(jobId) {
  recruiterAppJobFilter = String(jobId);
  recruiterAppStatusFilter = "";
  switchTab("candidate-apps");
}

function renderRecruiterApplicationsTable(container) {
  const statusOptions = [
    { val: "", label: "Tất cả trạng thái" },
    { val: "SUBMITTED", label: "Đã nộp (Chờ xem)" },
    { val: "VIEWED", label: "Đã xem" },
    { val: "INTERVIEW", label: "Mời phỏng vấn" },
    { val: "HIRED", label: "Trúng tuyển" },
    { val: "REJECTED", label: "Từ chối" },
    { val: "WITHDRAWN", label: "Ứng viên đã rút" },
  ];

  const flashHtml = recruiterJobFlash
    ? `<div class="msg ${recruiterJobFlash.type === "warning" ? "" : "ok"}" style="display:flex; margin-bottom:14px;${recruiterJobFlash.type === "warning" ? " background:var(--warning-bg); color:var(--warning); border:1px solid var(--warning);" : ""}"><i class="fa-solid ${recruiterJobFlash.type === "warning" ? "fa-shield-halved" : "fa-circle-check"}"></i> <span>${escapeHtml(recruiterJobFlash.text)}</span></div>`
    : "";
  recruiterJobFlash = null;

  container.innerHTML = `
    <div class="card">
      ${flashHtml}
      <div class="filter-bar">
        <div class="d-flex align-center gap-3" style="flex-wrap: wrap;">
          <div class="d-flex align-center gap-2">
            <label style="font-size: 0.9rem; font-weight: 600;">Tin tuyển dụng:</label>
            <select class="form-select" style="width: auto; max-width: 280px; padding: 6px 12px;" id="recruiterAppJobSelect">
              <option value="">Tất cả tin tuyển dụng</option>
              ${recruiterJobs.map((j) => `<option value="${j.id}" ${String(recruiterAppJobFilter) === String(j.id) ? 'selected' : ''}>${escapeHtml(j.title)}</option>`).join("")}
            </select>
          </div>
          <div class="d-flex align-center gap-2">
            <label style="font-size: 0.9rem; font-weight: 600;">Trạng thái:</label>
            <select class="form-select" style="width: auto; padding: 6px 12px;" id="recruiterAppStatusSelect">
              ${statusOptions.map((o) => `<option value="${o.val}" ${recruiterAppStatusFilter === o.val ? 'selected' : ''}>${o.label}</option>`).join("")}
            </select>
          </div>
        </div>
        <div style="font-size: 0.85rem; color: var(--text-muted);">Hiển thị <strong>${recruiterAppsCache.length}</strong> hồ sơ</div>
      </div>

      ${recruiterAppsCache.length === 0
        ? `<div class="empty-state">
            <i class="fa-solid fa-users" style="font-size: 2rem; color: var(--text-light); margin-bottom: 10px;"></i>
            <p>Chưa có hồ sơ ứng tuyển nào phù hợp với bộ lọc.</p>
          </div>`
        : `<div class="table-responsive">
            <table>
              <thead>
                <tr>
                  <th>Ứng viên</th>
                  <th>Vị trí ứng tuyển</th>
                  <th>Ngày nộp</th>
                  <th>CV đính kèm</th>
                  <th>Trạng thái</th>
                  <th>Thao tác</th>
                </tr>
              </thead>
              <tbody>
                ${recruiterAppsCache.map((a) => {
                  const st = APP_STATUS_NAMES[a.status] || { label: a.status, badge: "badge-neutral" };
                  return `
                    <tr>
                      <td>
                        <div><strong>${escapeHtml(a.candidate_name)}</strong></div>
                        <div style="font-size: 0.8rem; color: var(--text-muted);">${escapeHtml(a.candidate_email)}${a.candidate_phone ? ' &bull; ' + escapeHtml(a.candidate_phone) : ''}</div>
                        ${a.candidate_headline ? `<div style="font-size: 0.78rem; color: var(--primary);">${escapeHtml(a.candidate_headline)}</div>` : ""}
                      </td>
                      <td><strong>${escapeHtml(a.job_title)}</strong></td>
                      <td style="white-space: nowrap;">${formatDate(a.applied_at)}</td>
                      <td>
                        <button class="btn btn-secondary btn-sm" onclick="viewRecruiterApplicationCv(${a.id}, '${escapeHtml(a.cv_name)}')">
                          <i class="fa-solid fa-file-pdf" style="color:var(--danger)"></i> Xem CV
                        </button>
                      </td>
                      <td>
                        <span class="badge ${st.badge}">${st.label}</span>
                        ${a.note ? `<div class="app-note-box">${escapeHtml(a.note)}</div>` : ""}
                        ${a.status === 'REJECTED' && a.reject_reason ? `<div class="reject-reason">${escapeHtml(a.reject_reason)}</div>` : ""}
                      </td>
                      <td>
                        <button class="btn btn-primary btn-sm" onclick="openReviewApplicationModal(${a.id})">
                          <i class="fa-solid fa-sliders"></i> Xử lý hồ sơ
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

  document.getElementById("recruiterAppJobSelect")?.addEventListener("change", (e) => {
    recruiterAppJobFilter = e.target.value;
    switchTab("candidate-apps");
  });
  document.getElementById("recruiterAppStatusSelect")?.addEventListener("change", (e) => {
    recruiterAppStatusFilter = e.target.value;
    switchTab("candidate-apps");
  });
}

async function viewRecruiterApplicationCv(appId, cvName) {
  try {
    await apiViewBlob(`/api/recruiter/applications/${appId}/cv`, cvName || "cv.pdf");
    if (currentTab === "candidate-apps") {
      // Làm mới nhẹ để cập nhật nếu SUBMITTED vừa chuyển sang VIEWED
      setTimeout(() => switchTab("candidate-apps"), 500);
    }
  } catch (err) {
    await showAlertDialog({ title: "Không thể mở CV", message: err.message });
  }
}

async function openReviewApplicationModal(appId) {
  let app;
  try {
    app = await api(`/api/recruiter/applications/${appId}`);
  } catch (err) {
    await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
    return;
  }

  const st = APP_STATUS_NAMES[app.status] || { label: app.status, badge: "badge-neutral" };
  const isWithdrawn = app.status === "WITHDRAWN";
  const history = app.history || [];

  openAppModal(
    `<i class="fa-solid fa-user-check"></i> Xử lý hồ sơ: ${escapeHtml(app.candidate_name)}`,
    `
      <div id="appReviewMsg" class="msg"></div>

      <div style="background: var(--secondary-light); padding: 14px; border-radius: var(--radius-sm); margin-bottom: 16px;">
        <div class="d-flex justify-between align-center" style="margin-bottom: 6px;">
          <strong>${escapeHtml(app.job_title)}</strong>
          <span class="badge ${st.badge}">${st.label}</span>
        </div>
        <div style="font-size: 0.88rem; color: var(--secondary);">
          <div><i class="fa-regular fa-envelope"></i> ${escapeHtml(app.candidate_email)} ${app.candidate_phone ? '&bull; <i class="fa-solid fa-phone"></i> ' + escapeHtml(app.candidate_phone) : ''}</div>
          ${app.candidate_headline ? `<div style="margin-top:4px;"><i class="fa-solid fa-briefcase"></i> ${escapeHtml(app.candidate_headline)}</div>` : ''}
          <div style="margin-top:8px;">
            <button type="button" class="btn btn-secondary btn-sm" onclick="viewRecruiterApplicationCv(${app.id}, '${escapeHtml(app.cv_name)}')">
              <i class="fa-solid fa-file-pdf" style="color:var(--danger)"></i> Mở / Tải CV (${escapeHtml(app.cv_name)})
            </button>
          </div>
        </div>
        ${app.cover_letter ? `
          <div style="margin-top: 12px; padding-top: 10px; border-top: 1px solid var(--border); font-size: 0.88rem;">
            <strong>Thư giới thiệu:</strong>
            <div style="white-space: pre-line; margin-top: 4px;">${escapeHtml(app.cover_letter)}</div>
          </div>
        ` : ""}
      </div>

      ${isWithdrawn
        ? `<div class="msg error" style="display:flex;">Ứng viên đã rút đơn ứng tuyển này, không thể thay đổi trạng thái.</div>`
        : `<form id="reviewAppForm">
            <div class="form-group">
              <label class="form-label">Cập nhật trạng thái xử lý <span style="color:var(--danger)">*</span></label>
              <select class="form-select" name="status" id="reviewStatusSelect">
                <option value="VIEWED" ${app.status === 'VIEWED' ? 'selected' : ''}>Đã xem (VIEWED)</option>
                <option value="INTERVIEW" ${app.status === 'INTERVIEW' ? 'selected' : ''}>Mời phỏng vấn (INTERVIEW)</option>
                <option value="HIRED" ${app.status === 'HIRED' ? 'selected' : ''}>Trúng tuyển (HIRED)</option>
                <option value="REJECTED" ${app.status === 'REJECTED' ? 'selected' : ''}>Từ chối (REJECTED)</option>
              </select>
            </div>
            <div class="form-group">
              <label class="form-label">Ghi chú cho ứng viên / nội bộ</label>
              <textarea class="form-control" name="note" rows="2" placeholder="VD: Hẹn phỏng vấn lúc 9h sáng thứ Hai qua Google Meet...">${escapeHtml(app.note || '')}</textarea>
            </div>
            <div class="form-group" id="rejectReasonBox" style="${app.status === 'REJECTED' ? '' : 'display:none;'}">
              <label class="form-label">Lý do từ chối <span style="color:var(--danger)">*</span></label>
              <textarea class="form-control" name="reject_reason" rows="2" placeholder="Nhập lý do từ chối hồ sơ...">${escapeHtml(app.reject_reason || '')}</textarea>
            </div>
            <div class="d-flex justify-between mt-3">
              <button type="button" class="btn btn-secondary" onclick="closeAppModal()">Đóng</button>
              <button type="submit" class="btn btn-primary" id="saveAppReviewBtn"><i class="fa-solid fa-check"></i> Lưu kết quả xử lý</button>
            </div>
          </form>`
      }

      <hr style="border: none; border-top: 1px solid var(--border); margin: 18px 0;">
      <h4 style="font-size: 0.95rem; margin-bottom: 8px;">Lịch sử trạng thái (${history.length})</h4>
      <div class="status-timeline">
        ${history.map((h) => {
          const toSt = APP_STATUS_NAMES[h.to_status] || { label: h.to_status, badge: "badge-neutral" };
          return `
            <div class="status-step">
              <div class="status-step-dot"></div>
              <div class="d-flex justify-between align-center">
                <span class="badge ${toSt.badge}">${toSt.label}</span>
                <span style="font-size: 0.78rem; color: var(--text-muted);">${formatDate(h.changed_at)}</span>
              </div>
              ${h.note ? `<div style="font-size: 0.84rem; margin-top: 4px; color: var(--secondary);">${escapeHtml(h.note)}</div>` : ""}
            </div>
          `;
        }).join("")}
      </div>
    `,
    "740px"
  );

  const statusSel = document.getElementById("reviewStatusSelect");
  const rejectBox = document.getElementById("rejectReasonBox");
  statusSel?.addEventListener("change", () => {
    if (rejectBox) rejectBox.style.display = statusSel.value === "REJECTED" ? "block" : "none";
  });

  document.getElementById("reviewAppForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = e.target;
    const msgEl = document.getElementById("appReviewMsg");
    const btn = document.getElementById("saveAppReviewBtn");

    const status = f.status.value;
    const note = f.note.value.trim() || null;
    const reject_reason = f.reject_reason.value.trim() || null;

    if (status === "REJECTED" && !reject_reason) {
      showMessage(msgEl, "Vui lòng nhập lý do từ chối hồ sơ!", false);
      return;
    }

    btn.disabled = true;
    try {
      await api(`/api/recruiter/applications/${app.id}/status`, {
        method: "PATCH",
        body: JSON.stringify({ status, note, reject_reason }),
      });
      closeAppModal();
      switchTab("candidate-apps");
    } catch (err) {
      showMessage(msgEl, err.message, false);
      btn.disabled = false;
    }
  });
}
