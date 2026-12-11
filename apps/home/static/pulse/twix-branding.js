/* Keep native Wagtail navigation and accessibility intact. */
(() => {
    const script = document.currentScript;
    if (!script) return;
    const logoUrl = new URL("twix-logo.svg", script.src).href;
    function brand() {
        const link = document.querySelector(".sidebar__branding a, a.sidebar__branding, .sidebar__branding");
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
        link.append(mark);
        link.classList.add("pulse-branded");
    }
    function polish() {
        brand();
        for (const node of document.querySelectorAll(".w-breadcrumbs li, .w-breadcrumbs a, .w-header h1, .sidebar-menu-item__label")) {
            if (node.childElementCount === 0 && /сторисs/i.test(node.textContent)) {
                node.textContent = node.textContent.replace(/сторисs/gi, "Сторис");
            }
        }
    }
    polish();
    const observer = new MutationObserver(polish);
    observer.observe(document.body, {childList:true, subtree:true});
})();
