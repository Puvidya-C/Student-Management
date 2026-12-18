document.addEventListener("DOMContentLoaded", () => {
  const shell = document.body;
  const menuToggle = document.getElementById("menuToggle");
  const scrim = document.getElementById("sidebarScrim");
  const setMenu = open => {
    shell.classList.toggle("sidebar-open", open);
    if (menuToggle) menuToggle.setAttribute("aria-expanded", String(open));
  };
  if (menuToggle) menuToggle.addEventListener("click", () => setMenu(!shell.classList.contains("sidebar-open")));
  if (scrim) scrim.addEventListener("click", () => setMenu(false));
  document.addEventListener("keydown", event => {
    if (event.key === "Escape") setMenu(false);
  });

  document.querySelectorAll(".counter").forEach(counter => {
    const target = Number(counter.dataset.count || 0);
    const duration = 850;
    const start = performance.now();
    const animate = now => {
      const progress = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      counter.textContent = Math.round(target * eased).toLocaleString();
      if (progress < 1) requestAnimationFrame(animate);
    };
    requestAnimationFrame(animate);
  });

  const notification = document.querySelector(".notification-button");
  if (notification) notification.addEventListener("click", () => {
    const existing = document.querySelector(".notification-toast");
    if (existing) existing.remove();
    const toast = document.createElement("div");
    toast.className = "alert alert-info notification-toast";
    toast.setAttribute("role", "status");
    toast.innerHTML = '<i class="fa-regular fa-bell me-2"></i>You’re all caught up. New updates will appear here.';
    const stack = document.querySelector(".toast-stack") || document.createElement("div");
    if (!stack.classList.contains("toast-stack")) {
      stack.className = "toast-stack";
      document.body.appendChild(stack);
    }
    stack.appendChild(toast);
    window.setTimeout(() => toast.remove(), 3500);
  });
});
