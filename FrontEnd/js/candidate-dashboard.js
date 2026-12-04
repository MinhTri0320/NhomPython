// ==========================================================================
// CANDIDATE DASHBOARD MODULE (Sprint 2 & 3: TRIS-31, 35, 39, 83, 87)
// ==========================================================================

let candidateProfileData = null;
let candidateProfileSubTab = "personal"; // personal | resume | cv
let candidateAppFilterStatus = "";
let candidateAppsCache = [];

async function renderCandidateViews(tabId, container, title, subtitle, actions) {
  if (tabId === "profile") {
    title.textContent = "Hồ sơ cá nhân & CV";
    subtitle.textContent = "Cập nhật thông tin cá nhân, học vấn, kinh nghiệm, kỹ năng và quản lý CV (PDF/DOCX)";

    container.innerHTML = `<div class="card text-center" style="padding: 36px;"><i class="fa-solid fa-spinner fa-spin"></i> Đang tải hồ sơ ứng viên...</div>`;

    try {
      candidateProfileData = await api("/api/candidate/profile");
    } catch (err) {
      container.innerHTML = `<div class="msg error" style="display:flex;">Không tải được hồ sơ: ${escapeHtml(err.message)}</div>`;
      return;
    }

    renderCandidateProfileSection(container);
    return;
  }

  if (tabId === "applications") {
    title.textContent = "Việc làm đã ứng tuyển";
    subtitle.textContent = "Theo dõi trạng thái xử lý, xem lịch sử thay đổi và rút đơn khi cần";
    actions.innerHTML = `<a href="jobs.html" class="btn btn-primary btn-sm"><i class="fa-solid fa-magnifying-glass"></i> Tìm việc làm ngay</a>`;

    container.innerHTML = `<div class="card text-center" style="padding: 36px;"><i class="fa-solid fa-spinner fa-spin"></i> Đang tải danh sách đơn ứng tuyển...</div>`;

    try {
      const q = candidateAppFilterStatus ? `?status=${encodeURIComponent(candidateAppFilterStatus)}` : "";
      candidateAppsCache = await api("/api/candidate/applications" + q);
    } catch (err) {
      container.innerHTML = `<div class="msg error" style="display:flex;">Không tải được đơn ứng tuyển: ${escapeHtml(err.message)}</div>`;
      return;
    }

    renderCandidateApplicationsTable(container);
    return;
  }

  if (tabId === "saved-jobs") {
    title.textContent = "Việc làm đã lưu";
    subtitle.textContent = "Quản lý danh sách việc làm bạn đã đánh dấu để tiện xem và ứng tuyển sau";
    actions.innerHTML = `<a href="jobs.html" class="btn btn-primary btn-sm"><i class="fa-solid fa-magnifying-glass"></i> Khám phá việc làm</a>`;

    container.innerHTML = `<div class="card text-center" style="padding: 36px;"><i class="fa-solid fa-spinner fa-spin"></i> Đang tải danh sách việc làm đã lưu...</div>`;

    let savedItems = [];
    try {
      savedItems = await api("/api/candidate/saved-jobs");
    } catch (err) {
      container.innerHTML = `<div class="msg error" style="display:flex;">Không tải được việc làm đã lưu: ${escapeHtml(err.message)}</div>`;
      return;
    }

    renderCandidateSavedJobsList(container, savedItems);
    return;
  }

  // Overview
  title.textContent = "Bảng điều khiển Ứng viên";
  subtitle.textContent = "Theo dõi mức độ hoàn thiện hồ sơ và tiến độ các đơn đã ứng tuyển";
  actions.innerHTML = `<a href="jobs.html" class="btn btn-primary btn-sm"><i class="fa-solid fa-magnifying-glass"></i> Tìm việc làm ngay</a>`;

  container.innerHTML = `<div class="card text-center" style="padding: 36px;"><i class="fa-solid fa-spinner fa-spin"></i> Đang tải dữ liệu...</div>`;

  let profile = null;
  let apps = [];
  try {
    [profile, apps] = await Promise.all([
      api("/api/candidate/profile"),
      api("/api/candidate/applications"),
    ]);
    candidateProfileData = profile;
    candidateAppsCache = apps;
  } catch (err) {
    container.innerHTML = `<div class="msg error" style="display:flex;">Không tải được thông tin: ${escapeHtml(err.message)}</div>`;
    return;
  }

  const pct = calcProfileCompletion(profile);
  const defaultCv = (profile.cvs || []).find((c) => c.is_default);
  const activeAppsCount = apps.filter((a) => a.status !== "WITHDRAWN").length;
  const interviewCount = apps.filter((a) => a.status === "INTERVIEW").length;

  container.innerHTML = `
    <div class="stat-grid">
      <div class="stat-card">
        <div class="stat-icon blue"><i class="fa-solid fa-paper-plane"></i></div>
        <div>
          <div class="stat-val">${activeAppsCount}</div>
          <div class="stat-lbl">Đã ứng tuyển</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon green"><i class="fa-solid fa-comments"></i></div>
        <div>
          <div class="stat-val">${interviewCount}</div>
          <div class="stat-lbl">Mời phỏng vấn</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon yellow"><i class="fa-solid fa-file-pdf"></i></div>
        <div>
          <div class="stat-val">${(profile.cvs || []).length}</div>
          <div class="stat-lbl">CV đã tải lên</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon red"><i class="fa-solid fa-percent"></i></div>
        <div>
          <div class="stat-val">${pct}%</div>
          <div class="stat-lbl">Hoàn thiện hồ sơ</div>
        </div>
      </div>
    </div>

    <div class="profile-grid-2">
      <div class="card">
        <div class="card-header">
          <div class="card-title"><i class="fa-solid fa-clock-rotate-left"></i> Đơn ứng tuyển gần đây</div>
          <button class="btn btn-secondary btn-sm" onclick="switchTab('applications')">Xem tất cả &rarr;</button>
        </div>
        ${apps.length === 0
          ? `<p style="color: var(--text-muted); font-size: 0.9rem;">Bạn chưa ứng tuyển công việc nào. <a href="jobs.html">Tìm việc ngay</a>!</p>`
          : `<div class="table-responsive">
              <table>
                <thead><tr><th>Vị trí</th><th>Công ty</th><th>Ngày nộp</th><th>Trạng thái</th></tr></thead>
                <tbody>
                  ${apps.slice(0, 4).map((a) => {
                    const st = APP_STATUS_NAMES[a.status] || { label: a.status, badge: "badge-neutral" };
                    return `
                      <tr>
                        <td><a href="job-detail.html?id=${a.job_id}"><strong>${escapeHtml(a.job_title)}</strong></a></td>
                        <td>${escapeHtml(a.company_name)}</td>
                        <td>${formatDate(a.applied_at)}</td>
                        <td><span class="badge ${st.badge}">${st.label}</span></td>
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
          <div class="card-title"><i class="fa-solid fa-file-arrow-up"></i> CV mặc định</div>
        </div>
        ${defaultCv ? `
          <div class="cv-item default" style="margin-bottom: 14px;">
            <div>
              <div style="font-weight: 600;">${escapeHtml(defaultCv.name)}</div>
              <div style="font-size: 0.8rem; color: var(--text-muted);">${formatFileSize(defaultCv.file_size)}</div>
            </div>
            <span class="badge badge-success">Mặc định</span>
          </div>
        ` : `<p style="color: var(--text-muted); font-size: 0.9rem; margin-bottom: 14px;">Bạn chưa tải lên CV nào (PDF/DOCX).</p>`}
        <button class="btn btn-outline btn-block btn-sm" onclick="candidateProfileSubTab='cv'; switchTab('profile')">
          <i class="fa-solid fa-folder-open"></i> Quản lý & Tải lên CV
        </button>
      </div>
    </div>
  `;
}

// --- TRIS-83 & TRIS-87: Bảng theo dõi ứng tuyển & Rút đơn ---
function renderCandidateApplicationsTable(container) {
  const filterOpts = [
    { val: "", label: "Tất cả trạng thái" },
    { val: "SUBMITTED", label: "Đã nộp" },
    { val: "VIEWED", label: "NTD đã xem" },
    { val: "INTERVIEW", label: "Mời phỏng vấn" },
    { val: "HIRED", label: "Trúng tuyển" },
    { val: "REJECTED", label: "Từ chối" },
    { val: "WITHDRAWN", label: "Đã rút đơn" },
  ];

  container.innerHTML = `
    <div class="card">
      <div class="filter-bar">
        <div class="d-flex align-center gap-2">
          <label style="font-size: 0.9rem; font-weight: 600;">Lọc trạng thái:</label>
          <select class="form-select" style="width: auto; padding: 6px 12px;" id="candAppStatusFilter">
            ${filterOpts.map((o) => `<option value="${o.val}" ${candidateAppFilterStatus === o.val ? 'selected' : ''}>${o.label}</option>`).join("")}
          </select>
        </div>
        <div style="font-size: 0.85rem; color: var(--text-muted);">Tổng cộng <strong>${candidateAppsCache.length}</strong> đơn ứng tuyển</div>
      </div>

      ${candidateAppsCache.length === 0
        ? `<div class="empty-state">
            <i class="fa-solid fa-paper-plane" style="font-size: 2rem; color: var(--text-light); margin-bottom: 10px;"></i>
            <p>Không có đơn ứng tuyển nào phù hợp.</p>
          </div>`
        : `<div class="table-responsive">
            <table>
              <thead>
                <tr>
                  <th>Vị trí & Công ty</th>
                  <th>CV đã nộp</th>
                  <th>Ngày nộp</th>
                  <th>Trạng thái & Phản hồi</th>
                  <th>Thao tác</th>
                </tr>
              </thead>
              <tbody>
                ${candidateAppsCache.map((a) => {
                  const st = APP_STATUS_NAMES[a.status] || { label: a.status, badge: "badge-neutral" };
                  const canWithdraw = ["SUBMITTED", "VIEWED", "INTERVIEW"].includes(a.status);
                  return `
                    <tr>
                      <td>
                        <div><a href="job-detail.html?id=${a.job_id}"><strong>${escapeHtml(a.job_title)}</strong></a></div>
                        <div style="font-size: 0.82rem; color: var(--text-muted);">${escapeHtml(a.company_name)} &bull; ${escapeHtml(a.location_name)}</div>
                      </td>
                      <td>${escapeHtml(a.cv_name)}</td>
                      <td style="white-space: nowrap;">${formatDate(a.applied_at)}</td>
                      <td>
                        <span class="badge ${st.badge}">${st.label}</span>
                        ${a.note ? `<div class="app-note-box"><i class="fa-regular fa-comment-dots"></i> ${escapeHtml(a.note)}</div>` : ""}
                        ${a.status === 'REJECTED' && a.reject_reason ? `<div class="reject-reason"><i class="fa-solid fa-circle-exclamation"></i> Lý do: ${escapeHtml(a.reject_reason)}</div>` : ""}
                      </td>
                      <td>
                        <div class="d-flex gap-2" style="flex-wrap: wrap;">
                          <button class="btn btn-secondary btn-sm" onclick="openCandidateAppHistoryModal(${a.id})">
                            <i class="fa-solid fa-clock-rotate-left"></i> Lịch sử
                          </button>
                          ${canWithdraw ? `
                            <button class="btn btn-danger btn-sm" onclick="withdrawCandidateApplication(${a.id})">
                              <i class="fa-solid fa-rotate-left"></i> Rút đơn
                            </button>
                          ` : ""}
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

  document.getElementById("candAppStatusFilter")?.addEventListener("change", (e) => {
    candidateAppFilterStatus = e.target.value;
    switchTab("applications");
  });
}

async function openCandidateAppHistoryModal(appId) {
  let app;
  try {
    app = await api(`/api/candidate/applications/${appId}`);
  } catch (err) {
    await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
    return;
  }

  const st = APP_STATUS_NAMES[app.status] || { label: app.status, badge: "badge-neutral" };
  const history = app.history || [];

  openAppModal(
    `<i class="fa-solid fa-clock-rotate-left"></i> Chi tiết & Lịch sử đơn ứng tuyển`,
    `
      <div style="margin-bottom: 16px;">
        <div class="d-flex justify-between align-center">
          <h3 style="font-size: 1.15rem;">${escapeHtml(app.job_title)}</h3>
          <span class="badge ${st.badge}">${st.label}</span>
        </div>
        <div style="font-size: 0.88rem; color: var(--text-muted); margin-top: 4px;">
          ${escapeHtml(app.company_name)} &bull; CV đã nộp: <strong>${escapeHtml(app.cv_name)}</strong>
        </div>
      </div>

      ${app.cover_letter ? `
        <div style="background: var(--secondary-light); padding: 12px; border-radius: var(--radius-sm); margin-bottom: 14px;">
          <div style="font-weight: 600; font-size: 0.88rem; margin-bottom: 4px;">Thư giới thiệu của bạn:</div>
          <div style="font-size: 0.88rem; white-space: pre-line;">${escapeHtml(app.cover_letter)}</div>
        </div>
      ` : ""}

      <h4 style="font-size: 0.98rem; margin-bottom: 8px;">Lịch sử xử lý hồ sơ (${history.length})</h4>
      <div class="status-timeline">
        ${history.map((h) => {
          const toSt = APP_STATUS_NAMES[h.to_status] || { label: h.to_status, badge: "badge-neutral" };
          const fromSt = h.from_status ? (APP_STATUS_NAMES[h.from_status]?.label || h.from_status) : "Mới";
          return `
            <div class="status-step">
              <div class="status-step-dot"></div>
              <div class="d-flex justify-between align-center">
                <div>
                  ${h.from_status ? `<span style="font-size:0.8rem; color:var(--text-muted);">${fromSt} &rarr;</span>` : ""}
                  <span class="badge ${toSt.badge}">${toSt.label}</span>
                </div>
                <span style="font-size: 0.78rem; color: var(--text-muted);">${formatDate(h.changed_at)}</span>
              </div>
              ${h.note ? `<div style="font-size: 0.85rem; margin-top: 6px; color: var(--secondary);">${escapeHtml(h.note)}</div>` : ""}
            </div>
          `;
        }).join("")}
      </div>

      <div class="d-flex justify-between mt-4">
        <button class="btn btn-secondary" onclick="closeAppModal()">Đóng</button>
        ${["SUBMITTED", "VIEWED", "INTERVIEW"].includes(app.status)
          ? `<button class="btn btn-danger" onclick="closeAppModal(); withdrawCandidateApplication(${app.id})"><i class="fa-solid fa-rotate-left"></i> Rút đơn ứng tuyển</button>`
          : ""}
      </div>
    `
  );
}

async function unsaveCandidateJob(jobId) {
  const ok = await showConfirmDialog({
    title: "Bỏ lưu việc làm",
    message: "Bạn có chắc chắn muốn xóa việc làm này khỏi danh sách đã lưu?",
    confirmText: "Bỏ lưu",
    variant: "warning",
    icon: "fa-bookmark",
  });
  if (!ok) return;
  try {
    await api(`/api/candidate/saved-jobs/${jobId}`, { method: "DELETE" });
    switchTab("saved-jobs");
  } catch (err) {
    await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
  }
}

function renderCandidateSavedJobsList(container, savedItems) {
  if (!savedItems || savedItems.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <i class="fa-regular fa-bookmark" style="font-size: 2.2rem; color: var(--warning); margin-bottom: 10px;"></i>
        <h3>Danh sách việc làm đã lưu đang trống</h3>
        <p style="margin: 8px 0 16px;">Hãy bấm nút <strong>Lưu</strong> ở trang danh sách việc làm hoặc chi tiết công việc để lưu lại những tin bạn quan tâm.</p>
        <a href="jobs.html" class="btn btn-primary btn-sm">Tìm việc làm phù hợp</a>
      </div>
    `;
    return;
  }

  const todayStr = new Date().toISOString().slice(0, 10);
  container.innerHTML = `
    <div class="card">
      <div class="card-header">
        <div class="card-title"><i class="fa-solid fa-bookmark" style="color: var(--warning);"></i> Việc làm đã lưu (${savedItems.length})</div>
      </div>
      <div style="display: flex; flex-direction: column; gap: 14px;">
        ${savedItems.map((item) => {
          const j = item.job || {};
          const logoHtml = j.company_logo_url
            ? `<img src="${resolveMediaUrl(j.company_logo_url)}" alt="" style="width:100%; height:100%; object-fit:cover; border-radius:var(--radius-sm);">`
            : escapeHtml((j.company_name || "C").charAt(0).toUpperCase());
          const isExpired = j.deadline && j.deadline < todayStr;
          const isUnavailable = j.status !== "APPROVED" || isExpired;
          const unavailableReason = j.status !== "APPROVED"
            ? "Tin hiện không còn hiển thị công khai"
            : (isExpired ? "Tin đã hết hạn nộp hồ sơ" : "");

          return `
            <div style="display:flex; align-items:center; justify-content:space-between; gap:16px; flex-wrap:wrap; padding:16px; border:1px solid var(--border); border-radius:var(--radius-md); background:#ffffff;">
              <div style="display:flex; gap:14px; align-items:flex-start; flex:1; min-width:260px;">
                <div class="company-logo">${logoHtml}</div>
                <div style="min-width:0;">
                  <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                    <a href="job-detail.html?id=${j.id}" style="font-weight:700; font-size:1.02rem; color:var(--text-main);">${escapeHtml(j.title)}</a>
                    ${isUnavailable ? `<span class="badge badge-warning">${escapeHtml(unavailableReason)}</span>` : ""}
                  </div>
                  <div style="font-size:0.88rem; color:var(--text-muted); margin-top:2px;">${escapeHtml(j.company_name)}</div>
                  <div class="job-details" style="margin-top:8px; margin-bottom:0;">
                    <span class="job-detail-item"><i class="fa-solid fa-location-dot"></i> ${escapeHtml(j.location_name)}</span>
                    <span class="job-detail-item job-salary"><i class="fa-solid fa-money-bill-wave"></i> ${formatSalaryRange(j.salary_min, j.salary_max)}</span>
                    <span class="job-detail-item"><i class="fa-solid fa-briefcase"></i> ${JOB_TYPE_NAMES[j.job_type] || j.job_type}</span>
                    <span class="job-detail-item"><i class="fa-regular fa-clock"></i> Hạn: ${formatDate(j.deadline)}</span>
                    <span class="job-detail-item"><i class="fa-regular fa-bookmark"></i> Đã lưu: ${formatDate(item.saved_at)}</span>
                  </div>
                </div>
              </div>
              <div class="d-flex align-center gap-2" style="flex-shrink:0;">
                ${!isUnavailable ? `
                  <a href="job-detail.html?id=${j.id}" class="btn btn-primary btn-sm">
                    <i class="fa-solid fa-paper-plane"></i> Xem & Ứng tuyển
                  </a>
                ` : ""}
                <button type="button" class="btn btn-secondary btn-sm" onclick="unsaveCandidateJob(${j.id})" title="Bỏ lưu tin này">
                  <i class="fa-solid fa-trash" style="color:var(--danger);"></i> Bỏ lưu
                </button>
              </div>
            </div>
          `;
        }).join("")}
      </div>
    </div>
  `;
}

async function withdrawCandidateApplication(appId) {
  const ok = await showConfirmDialog({
    title: "Rút đơn ứng tuyển",
    message: "Bạn có chắc chắn muốn rút đơn ứng tuyển này không?",
    confirmText: "Rút đơn",
    variant: "danger",
    icon: "fa-rotate-left",
  });
  if (!ok) return;
  try {
    await api(`/api/candidate/applications/${appId}/withdraw`, { method: "POST" });
    switchTab("applications");
  } catch (err) {
    await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
  }
}

function calcProfileCompletion(p) {
  let score = 20; // Có tài khoản cơ bản
  if (p.phone) score += 10;
  if (p.address) score += 10;
  if (p.headline) score += 15;
  if (p.summary) score += 10;
  if ((p.educations || []).length > 0) score += 10;
  if ((p.experiences || []).length > 0) score += 10;
  if ((p.skills || []).length > 0) score += 5;
  if ((p.cvs || []).length > 0) score += 10;
  return Math.min(100, score);
}

function renderCandidateProfileSection(container) {
  const p = candidateProfileData;
  container.innerHTML = `
    <div class="subtab-bar">
      <button class="subtab-btn ${candidateProfileSubTab === 'personal' ? 'active' : ''}" onclick="setCandidateSubTab('personal')">
        <i class="fa-regular fa-user"></i> Thông tin cá nhân
      </button>
      <button class="subtab-btn ${candidateProfileSubTab === 'resume' ? 'active' : ''}" onclick="setCandidateSubTab('resume')">
        <i class="fa-solid fa-graduation-cap"></i> Học vấn, Kinh nghiệm & Kỹ năng
      </button>
      <button class="subtab-btn ${candidateProfileSubTab === 'cv' ? 'active' : ''}" onclick="setCandidateSubTab('cv')">
        <i class="fa-solid fa-file-pdf"></i> Quản lý CV PDF/DOCX
      </button>
    </div>
    <div id="candidateSubTabBody"></div>
  `;

  const body = document.getElementById("candidateSubTabBody");
  if (candidateProfileSubTab === "personal") {
    renderCandidatePersonalForm(body, p);
  } else if (candidateProfileSubTab === "resume") {
    renderCandidateResumeSections(body, p);
  } else {
    renderCandidateCvSection(body, p);
  }
}

function setCandidateSubTab(sub) {
  candidateProfileSubTab = sub;
  const container = document.getElementById("dashboardContent");
  if (container && candidateProfileData) {
    renderCandidateProfileSection(container);
  }
}

// --- TRIS-31: Thông tin cá nhân & Avatar ---
function renderCandidatePersonalForm(body, p) {
  const initial = (p.full_name || "U").charAt(0).toUpperCase();
  const avatarContent = p.avatar_url
    ? `<img src="${resolveMediaUrl(p.avatar_url)}" alt="Avatar">`
    : escapeHtml(initial);

  body.innerHTML = `
    <div class="card" style="max-width: 820px;">
      <div class="card-header">
        <div class="card-title"><i class="fa-regular fa-id-card"></i> Thông tin cá nhân ứng viên</div>
      </div>

      <div class="media-preview-box">
        <div class="media-preview-img round">${avatarContent}</div>
        <div style="flex: 1;">
          <div style="font-weight: 600;">Ảnh đại diện</div>
          <div style="font-size: 0.82rem; color: var(--text-muted); margin-bottom: 8px;">Chấp nhận PNG, JPG, WEBP tối đa 2MB.</div>
          <div class="d-flex align-center gap-2">
            <input type="file" id="avatarFileInput" accept=".png,.jpg,.jpeg,.webp" style="display:none;">
            <button type="button" class="btn btn-secondary btn-sm" onclick="document.getElementById('avatarFileInput').click()">
              <i class="fa-solid fa-camera"></i> Đổi ảnh đại diện
            </button>
          </div>
        </div>
      </div>

      <div id="candProfileMsg" class="msg"></div>

      <form id="candProfileForm">
        <div class="form-grid-2">
          <div class="form-group">
            <label class="form-label">Họ và tên <span style="color:var(--danger)">*</span></label>
            <input type="text" class="form-control" name="full_name" value="${escapeHtml(p.full_name)}" required>
          </div>
          <div class="form-group">
            <label class="form-label">Email tài khoản</label>
            <input type="email" class="form-control" value="${escapeHtml(p.email)}" disabled>
          </div>
        </div>

        <div class="form-grid-2">
          <div class="form-group">
            <label class="form-label">Số điện thoại</label>
            <input type="text" class="form-control" name="phone" placeholder="0987654321" value="${escapeHtml(p.phone || '')}">
          </div>
          <div class="form-group">
            <label class="form-label">Ngày sinh</label>
            <input type="date" class="form-control" name="date_of_birth" value="${p.date_of_birth || ''}">
          </div>
        </div>

        <div class="form-grid-2">
          <div class="form-group">
            <label class="form-label">Giới tính</label>
            <select class="form-select" name="gender">
              <option value="">-- Chọn giới tính --</option>
              <option value="MALE" ${p.gender === 'MALE' ? 'selected' : ''}>Nam</option>
              <option value="FEMALE" ${p.gender === 'FEMALE' ? 'selected' : ''}>Nữ</option>
              <option value="OTHER" ${p.gender === 'OTHER' ? 'selected' : ''}>Khác</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">Địa chỉ</label>
            <input type="text" class="form-control" name="address" placeholder="Hà Nội" value="${escapeHtml(p.address || '')}">
          </div>
        </div>

        <div class="form-group">
          <label class="form-label">Tiêu đề hồ sơ / Vị trí mong muốn (Headline)</label>
          <input type="text" class="form-control" name="headline" placeholder="VD: Backend Python Developer (FastAPI / MySQL)" value="${escapeHtml(p.headline || '')}">
        </div>

        <div class="form-group">
          <label class="form-label">Giới thiệu bản thân (Summary)</label>
          <textarea class="form-control" name="summary" rows="4" placeholder="Tóm tắt kinh nghiệm, định hướng nghề nghiệp...">${escapeHtml(p.summary || '')}</textarea>
        </div>

        <button type="submit" class="btn btn-primary">
          <i class="fa-solid fa-floppy-disk"></i> Lưu thông tin cá nhân
        </button>
      </form>
    </div>
  `;

  document.getElementById("avatarFileInput")?.addEventListener("change", async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const msgEl = document.getElementById("candProfileMsg");
    const fd = new FormData();
    fd.append("file", file);
    try {
      candidateProfileData = await api("/api/candidate/profile/avatar", { method: "POST", body: fd });
      currentUser.avatar_url = candidateProfileData.avatar_url;
      saveUser(currentUser);
      renderUserAvatar(document.getElementById("topAvatar"), currentUser.full_name, currentUser.avatar_url);
      renderUserAvatar(document.getElementById("sideAvatar"), currentUser.full_name, currentUser.avatar_url);
      renderCandidatePersonalForm(body, candidateProfileData);
      showMessage(document.getElementById("candProfileMsg"), "Cập nhật ảnh đại diện thành công!", true);
    } catch (err) {
      showMessage(msgEl, err.message, false);
    }
  });

  document.getElementById("candProfileForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = e.target;
    const msgEl = document.getElementById("candProfileMsg");
    const payload = {
      full_name: f.full_name.value.trim(),
      phone: f.phone.value.trim() || null,
      date_of_birth: f.date_of_birth.value || null,
      gender: f.gender.value || null,
      address: f.address.value.trim() || null,
      headline: f.headline.value.trim() || null,
      summary: f.summary.value.trim() || null,
    };
    try {
      candidateProfileData = await api("/api/candidate/profile", {
        method: "PUT",
        body: JSON.stringify(payload),
      });
      // Cập nhật tên hiển thị ở header/sidebar và phiên người dùng
      currentUser.full_name = candidateProfileData.full_name;
      saveUser(currentUser);
      document.getElementById("topUserName").textContent = currentUser.full_name;
      document.getElementById("sideUserName").textContent = currentUser.full_name;
      renderUserAvatar(document.getElementById("topAvatar"), currentUser.full_name, currentUser.avatar_url);
      renderUserAvatar(document.getElementById("sideAvatar"), currentUser.full_name, currentUser.avatar_url);
      showMessage(msgEl, "Đã lưu thông tin cá nhân vào CSDL!", true);
    } catch (err) {
      showMessage(msgEl, err.message, false);
    }
  });
}

// --- TRIS-35: Học vấn, Kinh nghiệm, Kỹ năng ---
function renderCandidateResumeSections(body, p) {
  const edus = p.educations || [];
  const exps = p.experiences || [];
  const skills = p.skills || [];

  body.innerHTML = `
    <!-- Học vấn -->
    <div class="card">
      <div class="card-header">
        <div class="card-title"><i class="fa-solid fa-graduation-cap"></i> Học vấn (${edus.length})</div>
        <button class="btn btn-primary btn-sm" onclick="openEducationModal()">
          <i class="fa-solid fa-plus"></i> Thêm học vấn
        </button>
      </div>
      ${edus.length === 0
        ? `<p style="color: var(--text-muted); font-size: 0.9rem;">Chưa có thông tin học vấn. Bấm "Thêm học vấn" để bổ sung.</p>`
        : `<div class="timeline-list">
            ${edus.map((e) => `
              <div class="timeline-item">
                <div>
                  <div class="timeline-title">${escapeHtml(e.school)}</div>
                  <div class="timeline-sub">${escapeHtml([e.degree, e.major].filter(Boolean).join(" - ") || "Chuyên ngành chưa cập nhật")}</div>
                  <div class="timeline-date"><i class="fa-regular fa-calendar"></i> ${e.start_date ? formatDate(e.start_date) : "?"} &rarr; ${e.end_date ? formatDate(e.end_date) : "Hiện tại"}</div>
                  ${e.description ? `<div class="timeline-desc">${escapeHtml(e.description)}</div>` : ""}
                </div>
                <div class="d-flex gap-2">
                  <button class="icon-btn" title="Sửa" onclick="openEducationModal(${e.id})"><i class="fa-solid fa-pen"></i></button>
                  <button class="icon-btn danger" title="Xóa" onclick="deleteEducationItem(${e.id})"><i class="fa-solid fa-trash"></i></button>
                </div>
              </div>
            `).join("")}
          </div>`
      }
    </div>

    <!-- Kinh nghiệm làm việc -->
    <div class="card">
      <div class="card-header">
        <div class="card-title"><i class="fa-solid fa-briefcase"></i> Kinh nghiệm làm việc (${exps.length})</div>
        <button class="btn btn-primary btn-sm" onclick="openExperienceModal()">
          <i class="fa-solid fa-plus"></i> Thêm kinh nghiệm
        </button>
      </div>
      ${exps.length === 0
        ? `<p style="color: var(--text-muted); font-size: 0.9rem;">Chưa có kinh nghiệm làm việc. Bấm "Thêm kinh nghiệm" để bổ sung.</p>`
        : `<div class="timeline-list">
            ${exps.map((ex) => `
              <div class="timeline-item">
                <div>
                  <div class="timeline-title">${escapeHtml(ex.position)}</div>
                  <div class="timeline-sub">${escapeHtml(ex.company)}</div>
                  <div class="timeline-date"><i class="fa-regular fa-calendar"></i> ${ex.start_date ? formatDate(ex.start_date) : "?"} &rarr; ${ex.end_date ? formatDate(ex.end_date) : "Đang làm việc"}</div>
                  ${ex.description ? `<div class="timeline-desc">${escapeHtml(ex.description)}</div>` : ""}
                </div>
                <div class="d-flex gap-2">
                  <button class="icon-btn" title="Sửa" onclick="openExperienceModal(${ex.id})"><i class="fa-solid fa-pen"></i></button>
                  <button class="icon-btn danger" title="Xóa" onclick="deleteExperienceItem(${ex.id})"><i class="fa-solid fa-trash"></i></button>
                </div>
              </div>
            `).join("")}
          </div>`
      }
    </div>

    <!-- Kỹ năng -->
    <div class="card">
      <div class="card-header">
        <div class="card-title"><i class="fa-solid fa-laptop-code"></i> Kỹ năng chuyên môn (${skills.length})</div>
        <button class="btn btn-primary btn-sm" onclick="openSkillModal()">
          <i class="fa-solid fa-plus"></i> Thêm kỹ năng
        </button>
      </div>
      ${skills.length === 0
        ? `<p style="color: var(--text-muted); font-size: 0.9rem;">Chưa có kỹ năng nào. Hãy thêm các kỹ năng nổi bật của bạn.</p>`
        : `<div class="skill-list">
            ${skills.map((s) => {
              const lv = SKILL_LEVEL_NAMES[s.level] || { label: s.level, badge: "badge-neutral" };
              return `
                <div class="skill-chip">
                  <strong>${escapeHtml(s.name)}</strong>
                  <span class="badge ${lv.badge}">${lv.label}</span>
                  <span class="skill-chip-actions">
                    <button class="icon-btn" title="Sửa" onclick="openSkillModal(${s.id})"><i class="fa-solid fa-pen"></i></button>
                    <button class="icon-btn danger" title="Xóa" onclick="deleteSkillItem(${s.id})"><i class="fa-solid fa-xmark"></i></button>
                  </span>
                </div>
              `;
            }).join("")}
          </div>`
      }
    </div>
  `;
}

async function reloadCandidateProfile() {
  candidateProfileData = await api("/api/candidate/profile");
  const container = document.getElementById("dashboardContent");
  if (container) renderCandidateProfileSection(container);
}

function openEducationModal(eduId = null) {
  const item = eduId ? (candidateProfileData.educations || []).find((e) => e.id === eduId) : null;
  openAppModal(
    item ? '<i class="fa-solid fa-pen"></i> Chỉnh sửa học vấn' : '<i class="fa-solid fa-graduation-cap"></i> Thêm học vấn',
    `
      <div id="modalFormMsg" class="msg"></div>
      <form id="educationForm">
        <div class="form-group">
          <label class="form-label">Trường / Cơ sở đào tạo <span style="color:var(--danger)">*</span></label>
          <input type="text" class="form-control" name="school" value="${escapeHtml(item?.school || '')}" placeholder="VD: Đại học Bách Khoa Hà Nội" required>
        </div>
        <div class="form-grid-2">
          <div class="form-group">
            <label class="form-label">Bằng cấp</label>
            <input type="text" class="form-control" name="degree" value="${escapeHtml(item?.degree || '')}" placeholder="VD: Cử nhân / Kỹ sư">
          </div>
          <div class="form-group">
            <label class="form-label">Chuyên ngành</label>
            <input type="text" class="form-control" name="major" value="${escapeHtml(item?.major || '')}" placeholder="VD: Công nghệ thông tin">
          </div>
        </div>
        <div class="form-grid-2">
          <div class="form-group">
            <label class="form-label">Ngày bắt đầu</label>
            <input type="date" class="form-control" name="start_date" value="${item?.start_date || ''}">
          </div>
          <div class="form-group">
            <label class="form-label">Ngày kết thúc</label>
            <input type="date" class="form-control" name="end_date" value="${item?.end_date || ''}">
          </div>
        </div>
        <div class="form-group">
          <label class="form-label">Mô tả thêm</label>
          <textarea class="form-control" name="description" rows="3" placeholder="GPA, thành tích nổi bật...">${escapeHtml(item?.description || '')}</textarea>
        </div>
        <div class="d-flex justify-between mt-4">
          <button type="button" class="btn btn-secondary" onclick="closeAppModal()">Hủy</button>
          <button type="submit" class="btn btn-primary"><i class="fa-solid fa-check"></i> Lưu học vấn</button>
        </div>
      </form>
    `
  );

  document.getElementById("educationForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = e.target;
    const payload = {
      school: f.school.value.trim(),
      degree: f.degree.value.trim() || null,
      major: f.major.value.trim() || null,
      start_date: f.start_date.value || null,
      end_date: f.end_date.value || null,
      description: f.description.value.trim() || null,
    };
    try {
      if (item) {
        await api(`/api/candidate/educations/${item.id}`, { method: "PUT", body: JSON.stringify(payload) });
      } else {
        await api("/api/candidate/educations", { method: "POST", body: JSON.stringify(payload) });
      }
      closeAppModal();
      await reloadCandidateProfile();
    } catch (err) {
      showMessage(document.getElementById("modalFormMsg"), err.message, false);
    }
  });
}

async function deleteEducationItem(eduId) {
  const ok = await showConfirmDialog({
    title: "Xóa mục học vấn",
    message: "Bạn có chắc chắn muốn xóa mục học vấn này khỏi hồ sơ?",
    confirmText: "Xóa",
    variant: "danger",
    icon: "fa-trash",
  });
  if (!ok) return;
  try {
    await api(`/api/candidate/educations/${eduId}`, { method: "DELETE" });
    await reloadCandidateProfile();
  } catch (err) {
    await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
  }
}

function openExperienceModal(expId = null) {
  const item = expId ? (candidateProfileData.experiences || []).find((e) => e.id === expId) : null;
  openAppModal(
    item ? '<i class="fa-solid fa-pen"></i> Chỉnh sửa kinh nghiệm' : '<i class="fa-solid fa-briefcase"></i> Thêm kinh nghiệm làm việc',
    `
      <div id="modalFormMsg" class="msg"></div>
      <form id="experienceForm">
        <div class="form-grid-2">
          <div class="form-group">
            <label class="form-label">Công ty / Tổ chức <span style="color:var(--danger)">*</span></label>
            <input type="text" class="form-control" name="company" value="${escapeHtml(item?.company || '')}" placeholder="VD: FPT Software" required>
          </div>
          <div class="form-group">
            <label class="form-label">Chức danh / Vị trí <span style="color:var(--danger)">*</span></label>
            <input type="text" class="form-control" name="position" value="${escapeHtml(item?.position || '')}" placeholder="VD: Backend Developer" required>
          </div>
        </div>
        <div class="form-grid-2">
          <div class="form-group">
            <label class="form-label">Từ ngày</label>
            <input type="date" class="form-control" name="start_date" value="${item?.start_date || ''}">
          </div>
          <div class="form-group">
            <label class="form-label">Đến ngày (để trống nếu đang làm)</label>
            <input type="date" class="form-control" name="end_date" value="${item?.end_date || ''}">
          </div>
        </div>
        <div class="form-group">
          <label class="form-label">Mô tả công việc</label>
          <textarea class="form-control" name="description" rows="3" placeholder="Nhiệm vụ chính, dự án đã tham gia...">${escapeHtml(item?.description || '')}</textarea>
        </div>
        <div class="d-flex justify-between mt-4">
          <button type="button" class="btn btn-secondary" onclick="closeAppModal()">Hủy</button>
          <button type="submit" class="btn btn-primary"><i class="fa-solid fa-check"></i> Lưu kinh nghiệm</button>
        </div>
      </form>
    `
  );

  document.getElementById("experienceForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = e.target;
    const payload = {
      company: f.company.value.trim(),
      position: f.position.value.trim(),
      start_date: f.start_date.value || null,
      end_date: f.end_date.value || null,
      description: f.description.value.trim() || null,
    };
    try {
      if (item) {
        await api(`/api/candidate/experiences/${item.id}`, { method: "PUT", body: JSON.stringify(payload) });
      } else {
        await api("/api/candidate/experiences", { method: "POST", body: JSON.stringify(payload) });
      }
      closeAppModal();
      await reloadCandidateProfile();
    } catch (err) {
      showMessage(document.getElementById("modalFormMsg"), err.message, false);
    }
  });
}

async function deleteExperienceItem(expId) {
  const ok = await showConfirmDialog({
    title: "Xóa kinh nghiệm làm việc",
    message: "Bạn có chắc chắn muốn xóa kinh nghiệm làm việc này khỏi hồ sơ?",
    confirmText: "Xóa",
    variant: "danger",
    icon: "fa-trash",
  });
  if (!ok) return;
  try {
    await api(`/api/candidate/experiences/${expId}`, { method: "DELETE" });
    await reloadCandidateProfile();
  } catch (err) {
    await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
  }
}

function openSkillModal(skillId = null) {
  const item = skillId ? (candidateProfileData.skills || []).find((s) => s.id === skillId) : null;
  openAppModal(
    item ? '<i class="fa-solid fa-pen"></i> Chỉnh sửa kỹ năng' : '<i class="fa-solid fa-laptop-code"></i> Thêm kỹ năng',
    `
      <div id="modalFormMsg" class="msg"></div>
      <form id="skillForm">
        <div class="form-group">
          <label class="form-label">Tên kỹ năng <span style="color:var(--danger)">*</span></label>
          <input type="text" class="form-control" name="name" value="${escapeHtml(item?.name || '')}" placeholder="VD: Python, FastAPI, MySQL, React..." required>
        </div>
        <div class="form-group">
          <label class="form-label">Mức độ thành thạo</label>
          <select class="form-select" name="level">
            <option value="BEGINNER" ${item?.level === 'BEGINNER' ? 'selected' : ''}>Cơ bản (Beginner)</option>
            <option value="INTERMEDIATE" ${!item || item.level === 'INTERMEDIATE' ? 'selected' : ''}>Trung bình (Intermediate)</option>
            <option value="ADVANCED" ${item?.level === 'ADVANCED' ? 'selected' : ''}>Thành thạo (Advanced)</option>
            <option value="EXPERT" ${item?.level === 'EXPERT' ? 'selected' : ''}>Chuyên gia (Expert)</option>
          </select>
        </div>
        <div class="d-flex justify-between mt-4">
          <button type="button" class="btn btn-secondary" onclick="closeAppModal()">Hủy</button>
          <button type="submit" class="btn btn-primary"><i class="fa-solid fa-check"></i> Lưu kỹ năng</button>
        </div>
      </form>
    `
  );

  document.getElementById("skillForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = e.target;
    const payload = { name: f.name.value.trim(), level: f.level.value };
    try {
      if (item) {
        await api(`/api/candidate/skills/${item.id}`, { method: "PUT", body: JSON.stringify(payload) });
      } else {
        await api("/api/candidate/skills", { method: "POST", body: JSON.stringify(payload) });
      }
      closeAppModal();
      await reloadCandidateProfile();
    } catch (err) {
      showMessage(document.getElementById("modalFormMsg"), err.message, false);
    }
  });
}

async function deleteSkillItem(skillId) {
  const ok = await showConfirmDialog({
    title: "Xóa kỹ năng",
    message: "Bạn có chắc chắn muốn xóa kỹ năng này khỏi hồ sơ?",
    confirmText: "Xóa",
    variant: "danger",
    icon: "fa-trash",
  });
  if (!ok) return;
  try {
    await api(`/api/candidate/skills/${skillId}`, { method: "DELETE" });
    await reloadCandidateProfile();
  } catch (err) {
    await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
  }
}

// --- TRIS-39: Tải lên / quản lý CV (PDF/DOCX) ---
function renderCandidateCvSection(body, p) {
  const cvs = p.cvs || [];
  body.innerHTML = `
    <div class="profile-grid-2">
      <div class="card">
        <div class="card-header">
          <div class="card-title"><i class="fa-solid fa-folder-open"></i> Danh sách CV của bạn (${cvs.length})</div>
        </div>
        <div id="cvListMsg" class="msg"></div>
        ${cvs.length === 0
          ? `<div class="empty-state">
              <i class="fa-solid fa-file-pdf" style="font-size: 2rem; color: var(--text-light); margin-bottom: 10px;"></i>
              <p>Bạn chưa tải lên CV nào. Hãy tải lên CV định dạng PDF hoặc DOCX ở khung bên phải.</p>
            </div>`
          : cvs.map((cv) => `
              <div class="cv-item ${cv.is_default ? 'default' : ''}">
                <div class="d-flex align-center gap-3">
                  <i class="fa-solid ${cv.mime_type.includes('pdf') ? 'fa-file-pdf' : 'fa-file-word'}" style="font-size: 1.6rem; color: ${cv.mime_type.includes('pdf') ? 'var(--danger)' : 'var(--primary)'};"></i>
                  <div>
                    <div style="font-weight: 600;">${escapeHtml(cv.name)} ${cv.is_default ? '<span class="badge badge-success">Mặc định</span>' : ''}</div>
                    <div style="font-size: 0.8rem; color: var(--text-muted);">${formatFileSize(cv.file_size)} &bull; Tải lên ${formatDate(cv.created_at)}</div>
                  </div>
                </div>
                <div class="d-flex gap-2">
                  <button class="btn btn-secondary btn-sm" onclick="downloadCandidateCv(${cv.id}, '${escapeHtml(cv.name)}')" title="Tải xuống">
                    <i class="fa-solid fa-download"></i>
                  </button>
                  ${!cv.is_default ? `
                    <button class="btn btn-outline btn-sm" onclick="setDefaultCandidateCv(${cv.id})">
                      Đặt mặc định
                    </button>
                  ` : ""}
                  <button class="btn btn-danger btn-sm" onclick="deleteCandidateCv(${cv.id})" title="Xóa CV">
                    <i class="fa-solid fa-trash"></i>
                  </button>
                </div>
              </div>
            `).join("")
        }
      </div>

      <div class="card">
        <div class="card-header">
          <div class="card-title"><i class="fa-solid fa-cloud-arrow-up"></i> Tải lên CV mới</div>
        </div>
        <div id="cvUploadMsg" class="msg"></div>
        <form id="cvUploadForm">
          <div class="form-group">
            <label class="form-label">Tên gợi nhớ cho CV</label>
            <input type="text" class="form-control" name="name" placeholder="VD: CV Backend Python 2026">
          </div>
          <div class="form-group">
            <label class="form-label">Chọn tệp CV (.pdf hoặc .docx, tối đa 5MB) <span style="color:var(--danger)">*</span></label>
            <input type="file" class="form-control" name="file" accept=".pdf,.docx" required>
          </div>
          <div class="form-group">
            <label style="display:flex; align-items:center; gap:8px; cursor:pointer; font-size:0.9rem;">
              <input type="checkbox" name="is_default" checked style="width:auto;">
              <span>Đặt làm CV mặc định khi ứng tuyển</span>
            </label>
          </div>
          <button type="submit" id="cvUploadBtn" class="btn btn-primary btn-block">
            <i class="fa-solid fa-upload"></i> Tải lên CV
          </button>
        </form>
      </div>
    </div>
  `;

  document.getElementById("cvUploadForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = e.target;
    const msgEl = document.getElementById("cvUploadMsg");
    const btn = document.getElementById("cvUploadBtn");
    const file = f.file.files[0];
    if (!file) {
      showMessage(msgEl, "Vui lòng chọn tệp PDF hoặc DOCX!", false);
      return;
    }

    const fd = new FormData();
    fd.append("file", file);
    if (f.name.value.trim()) fd.append("name", f.name.value.trim());
    fd.append("is_default", f.is_default.checked ? "true" : "false");

    const orig = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Đang tải lên...';

    try {
      await api("/api/candidate/cvs", { method: "POST", body: fd });
      await reloadCandidateProfile();
      showMessage(document.getElementById("cvListMsg"), "Tải lên CV thành công!", true);
    } catch (err) {
      showMessage(msgEl, err.message, false);
      btn.disabled = false;
      btn.innerHTML = orig;
    }
  });
}

async function downloadCandidateCv(cvId, filename) {
  try {
    await apiDownload(`/api/candidate/cvs/${cvId}/download`, filename || "cv.pdf");
  } catch (err) {
    await showAlertDialog({ title: "Lỗi tải xuống", message: err.message });
  }
}

async function setDefaultCandidateCv(cvId) {
  try {
    await api(`/api/candidate/cvs/${cvId}/default`, { method: "PATCH" });
    await reloadCandidateProfile();
  } catch (err) {
    await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
  }
}

async function deleteCandidateCv(cvId) {
  const ok = await showConfirmDialog({
    title: "Xóa CV",
    message: "Bạn có chắc chắn muốn xóa CV này khỏi hồ sơ?",
    confirmText: "Xóa",
    variant: "danger",
    icon: "fa-trash",
  });
  if (!ok) return;
  try {
    await api(`/api/candidate/cvs/${cvId}`, { method: "DELETE" });
    await reloadCandidateProfile();
  } catch (err) {
    await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
  }
}
