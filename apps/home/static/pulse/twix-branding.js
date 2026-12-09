/* Keep native Wagtail navigation and accessibility intact. */
(() => {
    const script = document.currentScript;
    if (!script) return;
    const logoUrl = new URL("twix-logo.svg", script.src).href;
    function brand() {
        const link = document.querySelector(".sidebar__branding");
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
    }
    brand();
    const observer = new MutationObserver(brand);
    observer.observe(document.body, {childList:true, subtree:true});
})();
