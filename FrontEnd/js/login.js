// ==========================================================================
// LOGIN LOGIC (TRIS-19: Đăng nhập / đăng xuất & Ghi nhớ đăng nhập)
// ==========================================================================

document.addEventListener("DOMContentLoaded", () => {
  // Nếu đã đăng nhập, tự động chuyển đến Dashboard
  if (isLoggedIn()) {
    window.location.href = "dashboard.html";
    return;
  }

  const form = document.getElementById("loginForm");
  const msg = document.getElementById("msg");
  const submitBtn = document.getElementById("submitBtn");
  const togglePasswordBtn = document.getElementById("togglePassword");
  const passwordInput = document.getElementById("password");
  const eyeIcon = document.getElementById("eyeIcon");
  const rememberCheckbox = document.getElementById("rememberMe");

  // Khôi phục email đã ghi nhớ từ lần đăng nhập trước
  const rememberedEmail = localStorage.getItem("remembered_email");
  if (rememberedEmail && form?.email) {
    form.email.value = rememberedEmail;
    if (rememberCheckbox) rememberCheckbox.checked = true;
  }

  // Hiện / ẩn mật khẩu
  if (togglePasswordBtn && passwordInput) {
    togglePasswordBtn.addEventListener("click", () => {
      const isPass = passwordInput.getAttribute("type") === "password";
      passwordInput.setAttribute("type", isPass ? "text" : "password");
      eyeIcon.className = isPass ? "fa-regular fa-eye-slash" : "fa-regular fa-eye";
    });
  }

  // Xử lý gửi form đăng nhập
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    msg.style.display = "none";

    const originalBtnText = submitBtn.innerHTML;
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Đang đăng nhập...';

    const email = form.email.value.trim();
    const remember = Boolean(rememberCheckbox?.checked);

    try {
      const data = await api("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({
          email,
          password: form.password.value,
        }),
      });

      saveSession(data, remember);
      if (remember) {
        localStorage.setItem("remembered_email", email);
      } else {
        localStorage.removeItem("remembered_email");
      }

      showMessage(msg, "Đăng nhập thành công! Đang chuyển hướng...", true);
      setTimeout(() => {
        window.location.href = "dashboard.html";
      }, 700);

    } catch (err) {
      showMessage(msg, err.message, false);
      submitBtn.disabled = false;
      submitBtn.innerHTML = originalBtnText;
    }
  });
});
