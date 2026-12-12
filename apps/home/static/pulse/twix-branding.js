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
        title.textContent = location.hostname === "dev.pulse-air.ru" ? "TWIX · DEV" : "TWIX";
        mark.append(img, title);
        link.replaceChildren(mark);
        link.classList.add("pulse-branded");
    }
    function polish() {
        if (location.hostname === "dev.pulse-air.ru") document.body.classList.add("pulse-dev");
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
        if (/^\/twix\/snippets\/(clinical_content|calculators|documents|references|pocus)\//.test(path)) {
            const panel=document.querySelector('[data-w-slim-sidebar-target="sidebar"], .w-filtered-listing__filters, [data-w-action-panel-target="panel"]');
            if(panel && panel.querySelector('select, input[type=radio], input[type=checkbox]')){
                panel.classList.add("pulse-content-filters");
                const labels={"Filters":"Фильтры","Published":"Опубликовано","Visibility":"Видимость","Clinical blocked":"Клиническая блокировка","All":"Все","Yes":"Да","No":"Нет","Normal":"Обычная","Hidden":"Скрытая","Archived":"Архивная","Apply filters":"Применить фильтры","Clear filters":"Сбросить фильтры"};
                for(const el of panel.querySelectorAll("label,legend,option,h2,h3,button,span,a")){if(!el.childElementCount&&labels[el.textContent.trim()])el.textContent=labels[el.textContent.trim()];}
            }
        }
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
            [/^\/twix\/(?:pulse_banners_content|pulse-banners)\//, ["Коммуникации","Баннеры"]],
            [/^\/twix\/(?:pulse_stories_content|pulse-stories)\//, ["Коммуникации","Сторис"]],
            [/^\/twix\/(?:pulse_surveys_content|pulse-surveys)\//, ["Коммуникации","Опросы"]],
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
                    const communicationLinks = {"Коммуникации":"/twix/communications/settings/","Баннеры":"/twix/pulse_banners_content/","Сторис":"/twix/pulse_stories_content/","Опросы":"/twix/pulse_surveys_content/"};
                    if (!link && communicationLinks[label]) {const a=document.createElement("a");a.href=communicationLinks[label];a.textContent=label;nav.append(a);continue;}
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
