(() => {
 const storageKey = "pulse.favorites.v1";
 function read() {
  try {
   const value = JSON.parse(localStorage.getItem(storageKey) || "[]");
   return Array.isArray(value) ? [...new Set(value.filter(k => typeof k === "string" && /^[a-z_]+:\d+$/.test(k)))] : [];
  } catch { return []; }
 }
 let keys = read();
 const buttons = [...document.querySelectorAll("[data-favorite-key]")];
 function render() {
  for (const button of buttons) {
   const active = keys.includes(button.dataset.favoriteKey);
   button.setAttribute("aria-pressed", String(active));
   button.setAttribute("aria-label", active ? "Удалить из избранного" : "Добавить в избранное");
   button.querySelector("svg").setAttribute("fill", active ? "currentColor" : "none");
   button.hidden = false;
  }
 }
 for (const button of buttons) button.addEventListener("click", () => {
  const key = button.dataset.favoriteKey;
  keys = keys.includes(key) ? keys.filter(k => k !== key) : [...keys, key];
  try { localStorage.setItem(storageKey, JSON.stringify(keys)); } catch {}
  render();
  window.dispatchEvent(new CustomEvent("pulse:favorites", {detail: keys}));
 });
 window.addEventListener("storage", event => {
  if (event.key === storageKey || event.key === null) { keys = read(); render(); }
 });
 window.addEventListener("pulse:favorites", event => { keys = Array.isArray(event.detail) ? event.detail : read(); render(); });
 window.addEventListener("pageshow", () => { keys = read(); render(); });
 render();
})();
