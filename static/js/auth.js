document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-password-field]").forEach((wrapper) => {
        const input = wrapper.querySelector("input");
        const toggle = wrapper.querySelector("[data-password-toggle]");
        if (!input || !toggle) return;

        const eyeIcon = toggle.querySelector(".icon-eye");
        const eyeOffIcon = toggle.querySelector(".icon-eye-off");

        toggle.addEventListener("click", () => {
            const show = input.type === "password";
            input.type = show ? "text" : "password";
            toggle.setAttribute("aria-pressed", String(show));
            toggle.setAttribute("aria-label", show ? "Hide password" : "Show password");

            if (eyeIcon) eyeIcon.hidden = show;
            if (eyeOffIcon) eyeOffIcon.hidden = !show;
        });
    });
});