// ==========================================================================
// FORGOT PASSWORD LOGIC (TRIS-23: Quên / đặt lại mật khẩu)
// ==========================================================================

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("forgotForm");
  const msg = document.getElementById("msg");
  const submitBtn = document.getElementById("submitBtn");
  const resetActionBox = document.getElementById("resetActionBox");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    msg.style.display = "none";
    if (resetActionBox) {
      resetActionBox.classList.add("hidden");
      resetActionBox.innerHTML = "";
    }

    const originalBtnText = submitBtn.innerHTML;
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Đang tạo liên kết...';

    try {
      const data = await api("/api/auth/forgot-password", {
        method: "POST",
        body: JSON.stringify({ email: form.email.value.trim() }),
      });

      showMessage(
        msg,
        data.message || "Đã tạo liên kết đặt lại mật khẩu!",
        true
      );

      if (data.reset_token && resetActionBox) {
        const expiresMinutes = Number(data.expires_minutes) || 30;
        const resetHref = `reset-password.html?token=${encodeURIComponent(data.reset_token)}`;
        resetActionBox.innerHTML = `
          <div style="padding: 16px; border-radius: var(--radius-md); background: var(--primary-light); border: 1px solid var(--primary-border);">
            <p style="font-size: 0.88rem; color: var(--text-main); margin: 0 0 12px 0;">
              <i class="fa-solid fa-circle-check" style="color: var(--primary);"></i>
              Liên kết đặt lại mật khẩu dùng 1 lần đã sẵn sàng (hiệu lực ${expiresMinutes} phút).
            </p>
            <a href="${resetHref}" class="btn btn-primary btn-block">
              <i class="fa-solid fa-arrow-right"></i> Đặt lại mật khẩu ngay
            </a>
          </div>
        `;
        resetActionBox.classList.remove("hidden");
      }
    } catch (err) {
      showMessage(msg, err.message, false);
    } finally {
      submitBtn.disabled = false;
      submitBtn.innerHTML = originalBtnText;
    }
  });
});
