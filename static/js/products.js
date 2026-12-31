document.addEventListener("DOMContentLoaded", () => {
    const pageEl = document.querySelector(".products-page");
    const resultsContainer = document.getElementById(
        "products-results-container",
    );
    const sidebarForm = document.getElementById("sidebar-filter-form");
    const toolbarForm = document.getElementById("products-toolbar-form");
    const searchInput = document.getElementById("product-search-input");
    const sortSelect = document.getElementById("product-sort-select");
    const clearButtons = document.querySelectorAll("[data-clear-filters]");

    if (!pageEl || !resultsContainer) return;

    const baseUrl = pageEl.dataset.productsUrl || window.location.pathname;
    let debounceTimer = null;
    let activeController = null;

    function buildQueryParams(page = null) {
        const params = new URLSearchParams();

        const search = searchInput.value.trim();
        if (search) params.set("search", search);

        const sort = sortSelect.value;
        if (sort && sort !== "name_asc") params.set("sort", sort);

        sidebarForm
            .querySelectorAll('input[name="category"]:checked')
            .forEach((cb) => params.append("category", cb.value));

        sidebarForm
            .querySelectorAll('input[name="tag"]:checked')
            .forEach((cb) => params.append("tag", cb.value));

        if (page && Number(page) > 1) {
            params.set("page", page);
        }

        return params;
    }

    function updateClearButtons() {
        const hasFilters =
            searchInput.value.trim() !== "" ||
            sortSelect.value !== "name_asc" ||
            sidebarForm.querySelectorAll('input[type="checkbox"]:checked')
                .length > 0;

        clearButtons.forEach((btn) => {
            btn.hidden = !hasFilters;
        });
    }

    async function fetchProducts({ page = null, pushHistory = true } = {}) {
        const params = buildQueryParams(page);
        const queryString = params.toString();
        const url = queryString ? `${baseUrl}?${queryString}` : baseUrl;

        // Cancel any previous in-flight request to avoid race conditions
        if (activeController) activeController.abort();
        activeController = new AbortController();

        resultsContainer.style.opacity = "0.5";

        try {
            const response = await fetch(url, {
                headers: { "X-Requested-With": "XMLHttpRequest" },
                signal: activeController.signal,
            });

            if (!response.ok) throw new Error(`HTTP ${response.status}`);

            const html = await response.text();
            resultsContainer.innerHTML = html;

            if (pushHistory) {
                window.history.pushState({}, "", url);
            }
            updateClearButtons();
        } catch (err) {
            if (err.name !== "AbortError") {
                console.error("Failed to load products:", err);
            }
        } finally {
            resultsContainer.style.opacity = "";
        }
    }

    function syncControlsFromUrl() {
        const params = new URLSearchParams(window.location.search);
        searchInput.value = params.get("search") || "";
        sortSelect.value = params.get("sort") || "name_asc";

        const selectedCategories = new Set(params.getAll("category"));
        const selectedTags = new Set(params.getAll("tag"));

        sidebarForm.querySelectorAll('input[name="category"]').forEach((cb) => {
            cb.checked = selectedCategories.has(cb.value);
        });
        sidebarForm.querySelectorAll('input[name="tag"]').forEach((cb) => {
            cb.checked = selectedTags.has(cb.value);
        });
    }

    // 1. Instant category & tag checkboxes
    sidebarForm.addEventListener("change", (e) => {
        if (e.target.matches('input[type="checkbox"]')) {
            fetchProducts({ page: 1 });
        }
    });

    // 2. Instant sort dropdown
    sortSelect.addEventListener("change", () => {
        fetchProducts({ page: 1 });
    });

    // 3. Instant debounced search
    searchInput.addEventListener("input", () => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
            fetchProducts({ page: 1 });
        }, 250);
    });

    // Prevent Enter key from triggering a full page reload
    [sidebarForm, toolbarForm].forEach((form) => {
        form.addEventListener("submit", (e) => {
            e.preventDefault();
            clearTimeout(debounceTimer);
            fetchProducts({ page: 1 });
        });
    });

    // 4. Instant Clear buttons
    clearButtons.forEach((btn) => {
        btn.addEventListener("click", (e) => {
            e.preventDefault();
            searchInput.value = "";
            sortSelect.value = "name_asc";
            sidebarForm
                .querySelectorAll('input[type="checkbox"]:checked')
                .forEach((cb) => {
                    cb.checked = false;
                });
            fetchProducts({ page: 1 });
        });
    });

    // 5. Instant pagination (event delegation since HTML gets replaced)
    resultsContainer.addEventListener("click", (e) => {
        const pageLink = e.target.closest("a.pagination-btn[data-page]");
        if (!pageLink) return;
        e.preventDefault();
        fetchProducts({ page: pageLink.dataset.page });
        resultsContainer.scrollIntoView({ behavior: "smooth", block: "start" });
    });

    // 6. Browser Back / Forward support
    window.addEventListener("popstate", () => {
        syncControlsFromUrl();
        const params = new URLSearchParams(window.location.search);
        fetchProducts({ page: params.get("page"), pushHistory: false });
    });

    // 7. Existing sidebar "Show more / Show less" toggles
    document.querySelectorAll("[data-show-more]").forEach((moreBtn) => {
        const target = document.getElementById(
            moreBtn.getAttribute("aria-controls"),
        );
        if (!target) return;
        const lessBtn = target.querySelector("[data-show-less]");

        moreBtn.addEventListener("click", () => {
            target.hidden = false;
            moreBtn.hidden = true;
            moreBtn.setAttribute("aria-expanded", "true");
            if (lessBtn) lessBtn.hidden = false;
        });

        if (lessBtn) {
            lessBtn.addEventListener("click", () => {
                target.hidden = true;
                lessBtn.hidden = true;
                moreBtn.hidden = false;
                moreBtn.setAttribute("aria-expanded", "false");
            });
        }
    });
});
