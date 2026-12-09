document.addEventListener("DOMContentLoaded", () => {
    const country = document.getElementById("id_country");
    const region = document.getElementById("id_region");
    if (!country || !region) return;
    const row = region.closest(".pulse-personal-field, .w-field__wrapper, .w-field, .fieldBox, .form-row") || region.parentElement;
    function sync(changed) {
        const visible = country.value === "Россия";
        row.hidden = !visible;
        region.disabled = !visible;
        row.style.display = visible ? "" : "none";
        if (!visible && changed) region.value = "";
    }
    country.addEventListener("change", () => sync(true));
    sync(false);
});
