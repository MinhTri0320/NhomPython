// ==========================================================================
// JOBS SEARCH & LISTING LOGIC (Kết nối API /api/jobs & /api/catalog/*)
// ==========================================================================

document.addEventListener("DOMContentLoaded", async () => {
  const form = document.getElementById("searchJobsForm");
  const keywordInput = document.getElementById("keyword");
  const categorySelect = document.getElementById("category");
  const locationSelect = document.getElementById("location");
  const sortSelect = document.getElementById("sortSelect");
  const container = document.getElementById("jobsContainer");
  const countText = document.getElementById("jobCountText");

  const urlParams = new URLSearchParams(window.location.search);
  if (urlParams.get("keyword")) keywordInput.value = urlParams.get("keyword");

  // Nạp danh mục ngành nghề & địa điểm từ CSDL
  try {
    const [cats, locs] = await Promise.all([
      api("/api/catalog/categories"),
      api("/api/catalog/locations"),
    ]);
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

  async function loadAndRenderJobs() {
    container.innerHTML = `<div class="card text-center" style="padding: 36px;"><i class="fa-solid fa-spinner fa-spin"></i> Đang tải danh sách việc làm...</div>`;

    const params = new URLSearchParams();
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
      let jobs = await api("/api/jobs" + (params.toString() ? "?" + params.toString() : ""));

      if (sortSelect?.value === "salaryDesc") {
        jobs = [...jobs].sort((a, b) => (b.salary_max || b.salary_min || 0) - (a.salary_max || a.salary_min || 0));
      }

      countText.textContent = `Tìm thấy ${jobs.length} việc làm phù hợp`;

      if (jobs.length === 0) {
        container.innerHTML = `
          <div class="card text-center" style="padding: 40px;">
            <i class="fa-solid fa-magnifying-glass" style="font-size: 2.5rem; color: var(--text-light); margin-bottom: 12px;"></i>
            <h3>Không tìm thấy việc làm phù hợp</h3>
            <p style="color: var(--text-muted); font-size: 0.9rem;">Hãy thử từ khóa khác hoặc chờ Admin phê duyệt các tin tuyển dụng mới.</p>
          </div>
        `;
        return;
      }

      container.innerHTML = jobs.map((job) => {
        const logoHtml = job.company_logo_url
          ? `<img src="${resolveMediaUrl(job.company_logo_url)}" alt="" style="width:100%; height:100%; object-fit:cover; border-radius:var(--radius-sm);">`
          : escapeHtml((job.company_name || "C").charAt(0).toUpperCase());
        const posTags = (job.positions || []).map((p) => p.title);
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
              <div>
                <a href="job-detail.html?id=${job.id}" class="btn btn-primary btn-sm">Xem chi tiết</a>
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
    } catch (err) {
      countText.textContent = "Không thể tải danh sách";
      container.innerHTML = `<div class="msg error" style="display:flex;">${escapeHtml(err.message)}</div>`;
    }
  }

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    loadAndRenderJobs();
  });

  document.querySelectorAll('input[name="salaryRange"], input[name="jobTypeFilter"]').forEach((el) => {
    el.addEventListener("change", loadAndRenderJobs);
  });

  sortSelect?.addEventListener("change", loadAndRenderJobs);

  document.getElementById("resetFilterBtn")?.addEventListener("click", () => {
    form.reset();
    document.querySelector('input[name="salaryRange"][value=""]').checked = true;
    document.querySelector('input[name="jobTypeFilter"][value=""]').checked = true;
    loadAndRenderJobs();
  });

  loadAndRenderJobs();
});
