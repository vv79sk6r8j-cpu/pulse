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
        const path = location.pathname;
        const routes = [
            [/^\/twix\/snippets\/clinical_content\/article\//, "Контент", "Теория", "/twix/snippets/clinical_content/article/"],
            [/^\/twix\/snippets\/calculators\/calculator\//, "Контент", "Шкалы и расчёты", "/twix/snippets/calculators/calculator/"],
            [/^\/twix\/snippets\/documents\/document\//, "Контент", "Документы", "/twix/snippets/documents/document/"],
            [/^\/twix\/snippets\/references\/reference\//, "Контент", "Справочники", "/twix/snippets/references/reference/"],
            [/^\/twix\/snippets\/pocus\/protocol\//, "Контент", "POCUS", "/twix/snippets/pocus/protocol/"],
            [/^\/twix\/pulse-feedback\/inbox\//, "Коммуникации", "Обратная связь", "/twix/pulse-feedback/inbox/"]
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
                const section = document.createElement("a");
                section.href = route[3]; section.textContent = route[2];
                nav.append(home, document.createTextNode(" › " + route[1] + " › "), section);
                if (old) old.replaceWith(nav); else header.before(nav);
            }
        }
        const match = location.pathname.match(/\/twix\/pulse_(banners|stories|surveys)_content\/(.*)/);
        const crumbs = document.querySelector(".w-breadcrumbs ol, ol.w-breadcrumbs, ul.w-breadcrumbs");
        if (match && crumbs && !crumbs.querySelector("[data-pulse-module]")) {
            const labels = {banners:"Баннеры",stories:"Сторис",surveys:"Опросы"};
            const items = Array.from(crumbs.children);
            if (items.length >= 2) {
                const module = document.createElement("li");
                module.dataset.pulseModule = "true";
                const link = document.createElement("a");
                link.href = "/twix/pulse_" + match[1] + "_content/";
                link.textContent = labels[match[1]];
                module.append(link, document.createTextNode(" › "));
                crumbs.insertBefore(module, items[1]);
                if (!match[2]) {
                    const last = items[items.length - 1];
                    const label = last.querySelector("a, span") || last;
                    label.textContent = "Материалы";
                }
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
