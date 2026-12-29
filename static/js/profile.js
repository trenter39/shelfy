document.addEventListener("DOMContentLoaded", () => {
    const infoCard = document.querySelector("[data-profile-info-card]");
    const editCard = document.querySelector("[data-profile-edit-card]");
    const triggers = document.querySelectorAll("[data-profile-edit-trigger]");
    const cancelBtn = document.querySelector("[data-profile-edit-cancel]");

    if (!infoCard || !editCard) return;

    const setEditing = (isEditing) => {
        infoCard.hidden = isEditing;
        editCard.hidden = !isEditing;

        triggers.forEach((trigger) => {
            if (trigger.hasAttribute("aria-expanded")) {
                trigger.setAttribute("aria-expanded", String(isEditing));
            }
        });

        if (isEditing) {
            const firstInput = editCard.querySelector(
                "input:not([type='hidden']), textarea, select"
            );
            if (firstInput) {
                firstInput.focus({ preventScroll: true });
            }
            editCard.scrollIntoView({ behavior: "smooth", block: "nearest" });
        }
    };

    triggers.forEach((trigger) => {
        trigger.addEventListener("click", (event) => {
            event.preventDefault();
            setEditing(editCard.hidden);
        });
    });

    if (cancelBtn) {
        cancelBtn.addEventListener("click", (event) => {
            // If rendered after a failed POST on /profile/edit/, let the link reload /profile/ cleanly.
            if (editCard.dataset.hasErrors === "true") return;
            event.preventDefault();
            setEditing(false);
        });
    }
});