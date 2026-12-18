document.querySelectorAll("[data-show-more]").forEach((showMoreButton) => {
    const options = document.getElementById(showMoreButton.getAttribute("aria-controls"));
    const showLessButton = options.querySelector("[data-show-less]");

    showMoreButton.addEventListener("click", () => {
        options.hidden = false;
        showMoreButton.hidden = true;
        showMoreButton.setAttribute("aria-expanded", "true");
        showLessButton.hidden = false;
        showLessButton.setAttribute("aria-expanded", "true");
        options.querySelector('input[type="checkbox"]').focus();
    });

    showLessButton.addEventListener("click", () => {
        options.hidden = true;
        showMoreButton.hidden = false;
        showMoreButton.setAttribute("aria-expanded", "false");
        showLessButton.hidden = true;
        showLessButton.setAttribute("aria-expanded", "false");
        showMoreButton.focus();
    });
});
