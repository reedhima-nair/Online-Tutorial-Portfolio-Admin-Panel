/* =====================================================================
   Online Tutorial Portfolio - Admin Panel
   Global JavaScript: page loader, sidebar toggle, dark mode, toasts,
   delete confirmations, and image preview helpers.
   ===================================================================== */

document.addEventListener("DOMContentLoaded", function () {
    // ---------------- Page loader ----------------
    const loader = document.getElementById("page-loader");
    if (loader) {
        setTimeout(() => loader.classList.add("hidden"), 250);
    }

    // ---------------- Sidebar toggle (mobile) ----------------
    const sidebar = document.querySelector(".sidebar");
    const toggleBtn = document.getElementById("sidebarToggle");
    if (toggleBtn && sidebar) {
        toggleBtn.addEventListener("click", () => sidebar.classList.toggle("show"));
    }
    document.addEventListener("click", (e) => {
        if (window.innerWidth < 992 && sidebar && sidebar.classList.contains("show")) {
            if (!sidebar.contains(e.target) && e.target !== toggleBtn) {
                sidebar.classList.remove("show");
            }
        }
    });

    // ---------------- Dark mode toggle ----------------
    const themeToggle = document.getElementById("themeToggle");
    const root = document.documentElement;
    const savedTheme = localStorage.getItem("tp-theme");
    if (savedTheme) {
        root.setAttribute("data-theme", savedTheme);
        updateThemeIcon(savedTheme);
    }
    if (themeToggle) {
        themeToggle.addEventListener("click", () => {
            const current = root.getAttribute("data-theme") === "dark" ? "dark" : "light";
            const next = current === "dark" ? "light" : "dark";
            if (next === "dark") {
                root.setAttribute("data-theme", "dark");
            } else {
                root.removeAttribute("data-theme");
            }
            localStorage.setItem("tp-theme", next);
            updateThemeIcon(next);
        });
    }
    function updateThemeIcon(theme) {
        if (!themeToggle) return;
        const icon = themeToggle.querySelector("i");
        if (!icon) return;
        icon.className = theme === "dark" ? "fa-solid fa-sun" : "fa-solid fa-moon";
    }

    // ---------------- Auto-dismiss toasts ----------------
    document.querySelectorAll(".toast").forEach((toastEl) => {
        const toast = new bootstrap.Toast(toastEl, { delay: 4000 });
        toast.show();
    });

    // ---------------- Delete confirmation ----------------
    document.querySelectorAll(".confirm-delete").forEach((el) => {
        el.addEventListener("click", function (e) {
            if (!confirm(this.dataset.message || "Are you sure you want to delete this item? This action cannot be undone.")) {
                e.preventDefault();
            }
        });
    });

    // ---------------- Image preview on file input ----------------
    document.querySelectorAll("[data-preview-target]").forEach((input) => {
        input.addEventListener("change", function () {
            const targetId = this.dataset.previewTarget;
            const target = document.getElementById(targetId);
            if (target && this.files && this.files[0]) {
                target.src = URL.createObjectURL(this.files[0]);
                target.classList.remove("d-none");
            }
        });
    });

    // ---------------- Bootstrap tooltips ----------------
    document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach((el) => new bootstrap.Tooltip(el));
});
