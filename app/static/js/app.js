document.addEventListener("DOMContentLoaded", () => {
  const body = document.body;
  const dialogs = Array.from(document.querySelectorAll("[data-modal]"));

  const syncModalState = () => {
    const hasOpenDialog = dialogs.some((dialog) => dialog.open);
    body.classList.toggle("modal-open", hasOpenDialog);
  };

  const openDialog = (dialog) => {
    if (!dialog) return;
    if (typeof dialog.showModal === "function" && !dialog.open) {
      dialog.showModal();
    } else {
      dialog.setAttribute("open", "open");
    }
    syncModalState();
  };

  const closeDialog = (dialog) => {
    if (!dialog) return;
    if (typeof dialog.close === "function" && dialog.open) {
      dialog.close();
    } else {
      dialog.removeAttribute("open");
    }
    syncModalState();
  };

  document.querySelectorAll("[data-delete-label]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      const label = form.getAttribute("data-delete-label");
      if (!window.confirm(`Supprimer ${label} ?`)) {
        event.preventDefault();
      }
    });
  });

  document.querySelectorAll("[data-modal-open]").forEach((button) => {
    button.addEventListener("click", () => {
      openDialog(document.getElementById(button.dataset.modalOpen));
    });
  });

  dialogs.forEach((dialog) => {
    dialog.addEventListener("click", (event) => {
      if (event.target === dialog) {
        closeDialog(dialog);
      }
    });

    dialog.addEventListener("close", syncModalState);
    dialog.querySelectorAll("[data-modal-close]").forEach((button) => {
      button.addEventListener("click", () => closeDialog(dialog));
    });

    if (dialog.dataset.openOnLoad === "true") {
      openDialog(dialog);
    }
  });

  const revealItems = Array.from(document.querySelectorAll("[data-reveal]"));
  const prefersReducedMotion = window.matchMedia(
    "(prefers-reduced-motion: reduce)",
  ).matches;

  if (revealItems.length && !prefersReducedMotion) {
    revealItems.forEach((item) => item.classList.add("reveal-ready"));
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.14 },
    );

    revealItems.forEach((item) => observer.observe(item));
  } else {
    revealItems.forEach((item) => item.classList.add("is-visible"));
  }
});
