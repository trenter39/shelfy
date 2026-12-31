document.addEventListener("DOMContentLoaded", () => {
    const bindDialogClose = (modal) => {
        modal.querySelectorAll("[data-close-modal]").forEach((btn) => {
            btn.addEventListener("click", () => modal.close());
        });

        modal.addEventListener("click", (event) => {
            if (event.target === modal) modal.close();
        });
    };

    const setupCategoryFormModal = (modal) => {
        if (!modal || typeof modal.showModal !== "function") return null;

        const form = modal.querySelector("[data-category-form]");
        const submitBtn = modal.querySelector("[data-category-submit]");
        const nameInput = form.querySelector('[name="name"]');
        const descInput = form.querySelector('[name="description"]');
        const formErrorsBox = modal.querySelector("[data-form-errors]");
        const fieldErrorLists = modal.querySelectorAll("[data-field-errors]");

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
                const list = modal.querySelector(
                    `[data-field-errors="${field}"]`,
                );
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

        bindDialogClose(modal);

        form.addEventListener("submit", async (event) => {
            event.preventDefault();
            clearErrors();

            const originalLabel = submitBtn.textContent;
            submitBtn.disabled = true;
            submitBtn.textContent = "Saving...";

            try {
                const response = await fetch(form.action, {
                    method: "POST",
                    body: new FormData(form),
                    headers: { "X-Requested-With": "XMLHttpRequest" },
                });

                const data = await response.json();

                if (!response.ok) {
                    showErrors(
                        data.errors || {
                            __all__: [
                                "Could not save category. Please try again.",
                            ],
                        },
                    );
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

        return { modal, form, nameInput, descInput, clearErrors };
    };

    // --- Add Category Modal ---
    const addModal = setupCategoryFormModal(
        document.getElementById("add-category-modal"),
    );
    const openCreateBtn = document.querySelector("[data-open-category-modal]");

    if (addModal && openCreateBtn) {
        openCreateBtn.addEventListener("click", () => {
            addModal.form.reset();
            addModal.clearErrors();
            addModal.modal.showModal();
            if (addModal.nameInput) addModal.nameInput.focus();
        });
    }

    // --- Edit Category Modal ---
    const editModal = setupCategoryFormModal(
        document.getElementById("edit-category-modal"),
    );
    const editBtns = document.querySelectorAll("[data-edit-category]");

    if (editModal) {
        editBtns.forEach((btn) => {
            btn.addEventListener("click", () => {
                editModal.form.action = btn.dataset.editUrl;
                editModal.clearErrors();
                if (editModal.nameInput) {
                    editModal.nameInput.value = btn.dataset.categoryName || "";
                }
                if (editModal.descInput) {
                    editModal.descInput.value =
                        btn.dataset.categoryDescription || "";
                }
                editModal.modal.showModal();
                if (editModal.nameInput) editModal.nameInput.focus();
            });
        });
    }

    // --- Delete Category Modal ---
    const deleteModal = document.getElementById("delete-category-modal");
    const deleteBtns = document.querySelectorAll("[data-delete-category]");

    if (deleteModal && typeof deleteModal.showModal === "function") {
        const deleteForm = deleteModal.querySelector(
            "[data-category-delete-form]",
        );
        const deleteTitle = deleteModal.querySelector("[data-delete-title]");
        const deleteErrorsBox = deleteModal.querySelector(
            "[data-delete-errors]",
        );
        const deleteSubmitBtn = deleteModal.querySelector(
            "[data-delete-submit]",
        );

        const clearDeleteError = () => {
            if (deleteErrorsBox) {
                deleteErrorsBox.textContent = "";
                deleteErrorsBox.hidden = true;
            }
        };

        const showDeleteError = (message) => {
            if (!deleteErrorsBox) return;
            deleteErrorsBox.textContent = message;
            deleteErrorsBox.hidden = false;
        };

        bindDialogClose(deleteModal);

        deleteBtns.forEach((btn) => {
            btn.addEventListener("click", () => {
                deleteForm.action = btn.dataset.deleteUrl;
                if (deleteTitle) {
                    deleteTitle.textContent = `Delete "${btn.dataset.categoryName}"?`;
                }
                clearDeleteError();
                deleteModal.showModal();
            });
        });

        deleteForm.addEventListener("submit", async (event) => {
            event.preventDefault();
            clearDeleteError();

            const originalLabel = deleteSubmitBtn.textContent;
            deleteSubmitBtn.disabled = true;
            deleteSubmitBtn.textContent = "Deleting...";

            try {
                const response = await fetch(deleteForm.action, {
                    method: "POST",
                    body: new FormData(deleteForm),
                    headers: { "X-Requested-With": "XMLHttpRequest" },
                });

                const data = await response.json();

                if (!response.ok) {
                    showDeleteError(
                        data.error ||
                            "Could not delete this category. Please try again.",
                    );
                    return;
                }

                deleteModal.close();
                window.location.reload();
            } catch {
                showDeleteError("Network error. Please try again.");
            } finally {
                deleteSubmitBtn.disabled = false;
                deleteSubmitBtn.textContent = originalLabel;
            }
        });
    }
});
