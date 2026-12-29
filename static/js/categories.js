document.addEventListener("DOMContentLoaded", () => {
    const modal = document.getElementById("category-modal");
    const openBtn = document.querySelector("[data-open-category-modal]");
    if (!modal || !openBtn || typeof modal.showModal !== "function") return;

    const form = modal.querySelector("[data-category-form]");
    const submitBtn = modal.querySelector("[data-category-submit]");
    const formErrorsBox = modal.querySelector("[data-form-errors]");
    const fieldErrorLists = modal.querySelectorAll("[data-field-errors]");
    const closeBtns = modal.querySelectorAll("[data-close-category-modal]");

    const clearErrors = () => {
        if (formErrorsBox) {
            formErrorsBox.textContent = "";
            formErrorsBox.hidden = true;
        }
        fieldErrorLists.forEach((list) => {
            list.innerHTML = "";
            list.hidden = true;
        });
    };

    const showErrors = (errors) => {
        clearErrors();
        const generalErrors = [];

        Object.entries(errors || {}).forEach(([field, messages]) => {
            const list = modal.querySelector(`[data-field-errors="${field}"]`);
            if (list) {
                messages.forEach((msg) => {
                    const li = document.createElement("li");
                    li.textContent = msg;
                    list.appendChild(li);
                });
                list.hidden = false;
            } else {
                generalErrors.push(...messages);
            }
        });

        if (generalErrors.length && formErrorsBox) {
            generalErrors.forEach((msg) => {
                const p = document.createElement("p");
                p.textContent = msg;
                formErrorsBox.appendChild(p);
            });
            formErrorsBox.hidden = false;
        }
    };

    openBtn.addEventListener("click", () => {
        form.reset();
        clearErrors();
        modal.showModal();
        const firstInput = form.querySelector("input[type='text']");
        if (firstInput) firstInput.focus();
    });

    closeBtns.forEach((btn) => {
        btn.addEventListener("click", () => modal.close());
    });

    modal.addEventListener("click", (event) => {
        if (event.target === modal) {
            modal.close();
        }
    });

    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        clearErrors();

        const originalLabel = submitBtn.textContent;
        submitBtn.disabled = true;
        submitBtn.textContent = "Creating...";

        try {
            const response = await fetch(form.action, {
                method: "POST",
                body: new FormData(form),
                headers: { "X-Requested-With": "XMLHttpRequest" },
            });

            const data = await response.json();

            if (!response.ok) {
                showErrors(data.errors || { __all__: ["Could not create category. Please try again."] });
                return;
            }

            modal.close();
            window.location.reload();
        } catch {
            showErrors({ __all__: ["Network error. Please try again."] });
        } finally {
            submitBtn.disabled = false;
            submitBtn.textContent = originalLabel;
        }
    });
});