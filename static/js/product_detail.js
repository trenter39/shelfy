document.addEventListener("DOMContentLoaded", () => {
    const openTriggers = document.querySelectorAll("[data-open-modal]");

    openTriggers.forEach((trigger) => {
        const modalId = trigger.getAttribute("data-open-modal");
        const modal = document.getElementById(modalId);
        if (!modal || typeof modal.showModal !== "function") return;

        trigger.addEventListener("click", (event) => {
            event.preventDefault();
            modal.showModal();
        });

        modal.querySelectorAll("[data-close-modal]").forEach((closeBtn) => {
            closeBtn.addEventListener("click", () => modal.close());
        });

        // Close when clicking the blurred backdrop outside .delete-modal-inner
        modal.addEventListener("click", (event) => {
            if (event.target === modal) {
                modal.close();
            }
        });
    });
});
