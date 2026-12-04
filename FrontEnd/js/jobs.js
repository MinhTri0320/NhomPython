// ==========================================================================
// JOBS SEARCH, FILTER & PAGINATION LOGIC (TRIS-63, TRIS-67, TRIS-71)
// ==========================================================================

let currentJobsPage = 1;
const JOBS_PAGE_SIZE = 6;
let savedJobIds = new Set();

function canShowBookmarkButton() {
  const user = getUser();
  return !getToken() || !user || user.role === "CANDIDATE";
}

async function toggleSaveJobCard(jobId, btn) {
  const user = getUser();
  if (!getToken() || !user) {
    const ok = await showConfirmDialog({
      title: "Lưu việc làm",
      message: "Bạn cần đăng nhập bằng tài khoản Ứng viên để lưu việc làm. Chuyển sang trang đăng nhập?",
      confirmText: "Đăng nhập ngay",
      variant: "primary",
      icon: "fa-bookmark",
    });
    if (ok) window.location.href = "login.html";
    return;
  }
  if (user.role !== "CANDIDATE") {
    await showAlertDialog({
      title: "Thông báo",
      message: "Chỉ tài khoản Ứng viên mới có thể lưu tin tuyển dụng.",
      variant: "warning",
    });
    return;
  }

  const id = Number(jobId);
  const wasSaved = savedJobIds.has(id);
  if (btn) btn.disabled = true;
  try {
    if (wasSaved) {
      await api(`/api/candidate/saved-jobs/${id}`, { method: "DELETE" });
      savedJobIds.delete(id);
    } else {
      await api(`/api/candidate/saved-jobs/${id}`, { method: "POST" });
      savedJobIds.add(id);
    }
    if (btn) {
      const nowSaved = savedJobIds.has(id);
      btn.classList.toggle("saved", nowSaved);
      btn.title = nowSaved ? "Bỏ lưu tin này" : "Lưu việc làm";
      btn.innerHTML = `<i class="${nowSaved ? "fa-solid" : "fa-regular"} fa-bookmark"></i> ${nowSaved ? "Đã lưu" : "Lưu"}`;
    }
  } catch (err) {
    await showAlertDialog({ title: "Thông báo lỗi", message: err.message });
  } finally {
    if (btn) btn.disabled = false;
  }
}

document.addEventListener("DOMContentLoaded", async () => {
  const form = document.getElementById("searchJobsForm");
  const keywordInput = document.getElementById("keyword");
  const categorySelect = document.getElementById("category");
  const locationSelect = document.getElementById("location");
  const sortSelect = document.getElementById("sortSelect");
  const container = document.getElementById("jobsContainer");
  const paginationEl = document.getElementById("jobsPagination");
  const countText = document.getElementById("jobCountText");

  const urlParams = new URLSearchParams(window.location.search);
  if (urlParams.get("keyword")) keywordInput.value = urlParams.get("keyword");
  if (urlParams.get("page")) currentJobsPage = Math.max(1, Number(urlParams.get("page")) || 1);

  // Nạp danh mục ngành nghề, địa điểm & việc làm đã lưu từ CSDL
  try {
    const tasks = [
      api("/api/catalog/categories"),
      api("/api/catalog/locations"),
    ];
    const currentUser = getUser();
    if (getToken() && currentUser && currentUser.role === "CANDIDATE") {
      tasks.push(api("/api/candidate/saved-jobs/ids").catch(() => []));
    }
    const [cats, locs, savedIds] = await Promise.all(tasks);
    if (Array.isArray(savedIds)) {
      savedJobIds = new Set(savedIds.map((id) => Number(id)));
    }
    cats.forEach((c) => {
      const opt = document.createElement("option");
      opt.value = c.id;
      opt.textContent = c.name;
      categorySelect.appendChild(opt);
    });
    locs.forEach((l) => {
      const opt = document.createElement("option");
      opt.value = l.id;
      opt.textContent = l.name;
      locationSelect.appendChild(opt);
    });
  } catch (err) {
    // BackEnd chưa chạy -> sẽ hiển thị thông báo ở loadAndRenderJobs
  }

  if (urlParams.get("category_id")) categorySelect.value = urlParams.get("category_id");
  if (urlParams.get("location_id")) locationSelect.value = urlParams.get("location_id");

  async function loadAndRenderJobs(page = 1) {
    currentJobsPage = page;
    container.innerHTML = `<div class="card text-center" style="padding: 36px;"><i class="fa-solid fa-spinner fa-spin"></i> Đang tải danh sách việc làm...</div>`;
    if (paginationEl) paginationEl.innerHTML = "";

    const params = new URLSearchParams();
    params.set("page", String(currentJobsPage));
    params.set("page_size", String(JOBS_PAGE_SIZE));
    if (sortSelect?.value) params.set("sort", sortSelect.value);

    const kw = (keywordInput.value || "").trim();
    if (kw) params.set("keyword", kw);
    if (categorySelect.value) params.set("category_id", categorySelect.value);
    if (locationSelect.value) params.set("location_id", locationSelect.value);

    const jobTypeVal = document.querySelector('input[name="jobTypeFilter"]:checked')?.value || "";
    if (jobTypeVal) params.set("job_type", jobTypeVal);

    const salaryRange = document.querySelector('input[name="salaryRange"]:checked')?.value || "";
    if (salaryRange === "under10") {
      params.set("salary_max", "10000000");
    } else if (salaryRange === "10to20") {
      params.set("salary_min", "10000000");
      params.set("salary_max", "20000000");
    } else if (salaryRange === "20to30") {
      params.set("salary_min", "20000000");
      params.set("salary_max", "30000000");
    } else if (salaryRange === "above30") {
      params.set("salary_min", "30000000");
    }

    try {
      const res = await api("/api/jobs?" + params.toString());
      const jobs = res.items || [];
      const total = res.total || 0;
      const totalPages = res.total_pages || 1;

      countText.textContent = `Tìm thấy ${total} việc làm phù hợp (Trang ${res.page}/${totalPages})`;

      if (jobs.length === 0) {
        container.innerHTML = `
          <div class="card text-center" style="padding: 40px;">
            <i class="fa-solid fa-magnifying-glass" style="font-size: 2.5rem; color: var(--text-light); margin-bottom: 12px;"></i>
            <h3>Không tìm thấy việc làm phù hợp</h3>
            <p style="color: var(--text-muted); font-size: 0.9rem;">Hãy thử từ khóa khác hoặc bỏ bớt bộ lọc để xem thêm kết quả.</p>
          </div>
        `;
        return;
      }

      container.innerHTML = jobs.map((job) => {
        const logoHtml = job.company_logo_url
          ? `<img src="${resolveMediaUrl(job.company_logo_url)}" alt="" style="width:100%; height:100%; object-fit:cover; border-radius:var(--radius-sm);">`
          : escapeHtml((job.company_name || "C").charAt(0).toUpperCase());
        const posTags = (job.positions || []).map((p) => p.title);
        const isSaved = savedJobIds.has(Number(job.id));
        const saveBtnHtml = canShowBookmarkButton()
          ? `<button type="button" class="btn btn-sm btn-bookmark ${isSaved ? "saved" : ""}" data-save-job-id="${job.id}" title="${isSaved ? "Bỏ lưu tin này" : "Lưu việc làm"}">
               <i class="${isSaved ? "fa-solid" : "fa-regular"} fa-bookmark"></i> ${isSaved ? "Đã lưu" : "Lưu"}
             </button>`
          : "";
        return `
          <div class="job-card" style="margin-bottom: 16px;">
            <div class="job-card-header">
              <div class="company-logo">${logoHtml}</div>
              <div class="job-info">
                <div class="job-title">
                  <a href="job-detail.html?id=${job.id}" style="color: inherit;">${escapeHtml(job.title)}</a>
                </div>
                <div class="job-company">${escapeHtml(job.company_name)}</div>
              </div>
              <div class="d-flex align-center gap-2" style="flex-shrink: 0;">
                ${saveBtnHtml}
                <a href="job-detail.html?id=${job.id}" class="btn btn-primary btn-sm">Xem & Ứng tuyển</a>
              </div>
            </div>
            <p style="font-size: 0.88rem; color: var(--secondary); margin-bottom: 12px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;">
              ${escapeHtml(job.description)}
            </p>
            <div class="job-details">
              <span class="job-detail-item"><i class="fa-solid fa-location-dot"></i> ${escapeHtml(job.location_name)}</span>
              <span class="job-detail-item job-salary"><i class="fa-solid fa-money-bill-wave"></i> ${formatSalaryRange(job.salary_min, job.salary_max)}</span>
              <span class="job-detail-item"><i class="fa-solid fa-briefcase"></i> ${JOB_TYPE_NAMES[job.job_type] || job.job_type}</span>
              <span class="job-detail-item"><i class="fa-regular fa-clock"></i> Hạn: ${formatDate(job.deadline)}</span>
            </div>
            <div class="job-tags">
              <span class="job-tag">${escapeHtml(job.category_name)}</span>
              ${posTags.slice(0, 4).map((t) => `<span class="job-tag">${escapeHtml(t)}</span>`).join("")}
            </div>
          </div>
        `;
      }).join("");

      container.querySelectorAll("[data-save-job-id]").forEach((btn) => {
        btn.addEventListener("click", () => {
          toggleSaveJobCard(btn.getAttribute("data-save-job-id"), btn);
        });
      });

      renderPagination(res.page, totalPages);
    } catch (err) {
      countText.textContent = "Không thể tải danh sách";
      container.innerHTML = `<div class="msg error" style="display:flex;">${escapeHtml(err.message)}</div>`;
    }
  }

  function renderPagination(page, totalPages) {
    if (!paginationEl || totalPages <= 1) return;
    let html = `<button class="page-btn" ${page <= 1 ? "disabled" : ""} data-page="${page - 1}">&laquo; Trước</button>`;
    for (let i = 1; i <= totalPages; i++) {
      html += `<button class="page-btn ${i === page ? "active" : ""}" data-page="${i}">${i}</button>`;
    }
    html += `<button class="page-btn" ${page >= totalPages ? "disabled" : ""} data-page="${page + 1}">Sau &raquo;</button>`;
    paginationEl.innerHTML = html;

    paginationEl.querySelectorAll(".page-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const targetPage = Number(btn.getAttribute("data-page"));
        if (targetPage && targetPage !== page) {
          loadAndRenderJobs(targetPage);
          window.scrollTo({ top: 0, behavior: "smooth" });
        }
      });
    });
  }

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    loadAndRenderJobs(1);
  });

  document.querySelectorAll('input[name="salaryRange"], input[name="jobTypeFilter"]').forEach((el) => {
    el.addEventListener("change", () => loadAndRenderJobs(1));
  });

  sortSelect?.addEventListener("change", () => loadAndRenderJobs(1));

  document.getElementById("resetFilterBtn")?.addEventListener("click", () => {
    form.reset();
    document.querySelector('input[name="salaryRange"][value=""]').checked = true;
    document.querySelector('input[name="jobTypeFilter"][value=""]').checked = true;
    loadAndRenderJobs(1);
  });

  loadAndRenderJobs(currentJobsPage);
});
