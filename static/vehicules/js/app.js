document.addEventListener("DOMContentLoaded", () => {
    const dateLabel = document.getElementById("today-date");
    if (dateLabel) {
        dateLabel.textContent = new Intl.DateTimeFormat("fr-FR", {
            weekday: "short",
            day: "numeric",
            month: "long",
        }).format(new Date());
    }

    const sidebar = document.getElementById("sidebar");
    const menuToggle = document.querySelector(".menu-toggle");
    if (sidebar && menuToggle) {
        menuToggle.addEventListener("click", () => {
            const isOpen = sidebar.classList.toggle("is-open");
            menuToggle.setAttribute("aria-expanded", String(isOpen));
        });
        document.addEventListener("click", (event) => {
            if (!sidebar.contains(event.target) && !menuToggle.contains(event.target)) {
                sidebar.classList.remove("is-open");
                menuToggle.setAttribute("aria-expanded", "false");
            }
        });
    }

    const search = document.getElementById("fleet-search");
    const cards = Array.from(document.querySelectorAll(".vehicle-card"));
    const filterButtons = Array.from(document.querySelectorAll(".filter-button"));
    const noResults = document.getElementById("no-results");
    if (search && cards.length) {
        let activeFilter = "all";
        const applyFilters = () => {
            const query = search.value.trim().toLocaleLowerCase("fr");
            let visibleCount = 0;
            cards.forEach((card) => {
                const matchesSearch = card.dataset.search.toLocaleLowerCase("fr").includes(query);
                const matchesFilter = activeFilter === "all" || card.dataset.availability === activeFilter;
                const visible = matchesSearch && matchesFilter;
                card.hidden = !visible;
                if (visible) visibleCount += 1;
            });
            if (noResults) noResults.hidden = visibleCount > 0;
        };

        search.addEventListener("input", applyFilters);
        filterButtons.forEach((button) => {
            button.addEventListener("click", () => {
                activeFilter = button.dataset.filter;
                filterButtons.forEach((item) => {
                    const selected = item === button;
                    item.classList.toggle("active", selected);
                    item.setAttribute("aria-pressed", String(selected));
                });
                applyFilters();
            });
        });
        document.addEventListener("keydown", (event) => {
            if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
                event.preventDefault();
                search.focus();
            }
        });
    }
});
