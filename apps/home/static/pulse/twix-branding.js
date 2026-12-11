/* Keep native Wagtail navigation and accessibility intact. */
(() => {
    const script = document.currentScript;
    if (!script) return;
    const logoUrl = new URL("twix-logo.svg", script.src).href;
    function brand() {
        const link = document.querySelector(".sidebar__branding a, a.sidebar__branding, .sidebar__branding, .sidebar__logo, .sidebar-logo, .sidebar a[href='/twix/']") || Array.from(document.querySelectorAll("aside a, [class*=sidebar] a")).find(a => a.querySelector("svg, img") && new URL(a.href, location.href).pathname === "/twix/");
        if (!link || link.querySelector(".pulse-twix-brand")) return;
        const mark = document.createElement("span");
        mark.className = "pulse-twix-brand";
        mark.setAttribute("aria-hidden", "true");
        const img = document.createElement("img");
        img.src = logoUrl;
        img.alt = "";
        img.width = 36;
        img.height = 36;
        const title = document.createElement("span");
        title.textContent = "TWIX";
        mark.append(img, title);
        link.replaceChildren(mark);
        link.classList.add("pulse-branded");
    }
    function polish() {
        let favicon = document.querySelector("link[rel=icon],link[rel=\"shortcut icon\"]");
        if (!favicon) { favicon = document.createElement("link"); favicon.rel = "icon"; document.head.append(favicon); }
        if (favicon.href !== logoUrl) { favicon.href = logoUrl; favicon.type = "image/svg+xml"; }
        brand();
        const search = document.querySelector(".sidebar-search, .sidebar__search");
        if (search) search.style.setProperty("display", "none", "important");
        for (const el of document.querySelectorAll("aside a, aside button, [class*=sidebar] a, [class*=sidebar] button")) {
            if (el.textContent.trim() === "Поиск" || el.getAttribute("aria-label") === "Поиск") {
                const row = el.closest("li") || el;
                row.style.setProperty("display", "none", "important");
            }
        }
        // Wagtail can render the search label outside its button.
        for (const el of document.querySelectorAll("[class*=sidebar] label, [class*=sidebar] span, [class*=sidebar] div, [class*=sidebar] form")) {
            if (el.textContent.trim() !== "Поиск") continue;
            const row = el.closest("form, li, [class*=sidebar-search], [class*=sidebar__search]") || el;
            if (!row.textContent.includes("Поиск по PULSE")) row.style.setProperty("display", "none", "important");
        }
        const brandLink = document.querySelector(".pulse-branded");
        if (brandLink) {
            const wrapper = brandLink.closest(".sidebar__branding") || brandLink.parentElement;
            if (wrapper && !wrapper.querySelector(".sidebar-menu-item")) wrapper.classList.add("pulse-brand-compact");
        }
        const path = location.pathname;
        const routes = [
            [/^\/twix\/snippets\/references\/kesregion\//, ["Работа со справочниками","КЭС","Регионы"]],
            [/^\/twix\/pulse[-_]kes.*records/, ["Работа со справочниками","КЭС","Записи"]],
            [/^\/twix\/pulse[-_]kes.*import/, ["Работа со справочниками","КЭС","Импорт"]],
            [/^\/twix\/pulse[-_]icd10.*records/, ["Работа со справочниками","МКБ-10","Записи"]],
            [/^\/twix\/pulse[-_]icd10.*import/, ["Работа со справочниками","МКБ-10","Импорт"]],
            [/^\/twix\/snippets\/clinical_content\/article\//, ["Контент","Статьи"]],
            [/^\/twix\/snippets\/calculators\/calculator\//, ["Контент","Шкалы и расчёты"]],
            [/^\/twix\/snippets\/documents\/document\//, ["Контент","Документы"]],
            [/^\/twix\/snippets\/references\/reference\//, ["Контент","Справочники"]],
            [/^\/twix\/snippets\/pocus\/protocol\//, ["Контент","POCUS"]],
            [/^\/twix\/pulse_banners_content\//, ["Коммуникации","Баннеры"]],
            [/^\/twix\/pulse_stories_content\//, ["Коммуникации","Сторис"]],
            [/^\/twix\/pulse_surveys_content\//, ["Коммуникации","Опросы"]],
            [/^\/twix\/pulse-feedback\//, ["Коммуникации","Обратная связь"]],
            [/^\/twix\/communications\/settings\//, ["Коммуникации","Настройки коммуникаций"]],
            [/^\/twix\/pulse-users\//, ["Система","Пользователи"]],
            [/^\/twix\/permissions\//, ["Система","Права"]],
            [/^\/twix\/account\//, ["Мой профиль"]]
        ];
        const route = routes.find(r => r[0].test(path));
        if (route && !document.querySelector("[data-pulse-custom-crumbs]")) {
            const old = document.querySelector(".w-breadcrumbs");
            const header = document.querySelector("main .w-header, main header, .w-header");
            if (old || header) {
                const nav = document.createElement("nav");
                nav.dataset.pulseCustomCrumbs = "true";
                nav.setAttribute("aria-label", "Хлебные крошки");
                nav.className = "pulse-custom-crumbs";
                const home = document.createElement("a");
                home.href = "/twix/"; home.textContent = "Начало";
                nav.append(home);
                for (const label of route[1]) {
                    nav.append(document.createTextNode(" › "));
                    const link = Array.from(document.querySelectorAll("aside a, [class*=sidebar] a")).find(a => a.textContent.trim() === label);
                    if (link) { const a = document.createElement("a"); a.href = link.href; a.textContent = label; nav.append(a); }
                    else nav.append(document.createTextNode(label));
                }
                if (old) old.replaceWith(nav); else header.before(nav);
            }
        }
        for (const node of document.querySelectorAll(".w-breadcrumbs li, .w-breadcrumbs a, .w-header h1, .sidebar-menu-item__label")) {
            if (node.childElementCount === 0 && /(сторисs|баннерs)/i.test(node.textContent)) {
                node.textContent = node.textContent.replace(/сторисs/gi, "Сторис").replace(/баннерs/gi, "Баннеры");
            }
        }
    }
    polish();
    const observer = new MutationObserver(polish);
    observer.observe(document.body, {childList:true, subtree:true});
})();
