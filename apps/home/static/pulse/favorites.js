(() => {
 const storageKey = "pulse.favorites.v1";
 function read() {
  try {
   const value = JSON.parse(localStorage.getItem(storageKey) || "[]");
   return Array.isArray(value) ? [...new Set(value.filter(k => typeof k === "string" && /^[a-z_]+:\d+$/.test(k)))] : [];
  } catch { return []; }
 }
 const account = window.pulseAccountFavorites;
 const accountKeys = items => items.map(x => x.kind + ":" + x.key);
 let keys = account ? accountKeys(account.list()) : read();
 const buttons = [...document.querySelectorAll("[data-favorite-key]")];
 function render() {
  for (const button of buttons) {
   const active = keys.includes(button.dataset.favoriteKey);
   button.setAttribute("aria-pressed", String(active));
   button.setAttribute("aria-label", (active ? "Удалить из избранного" : "Добавить в избранное") + (button.dataset.favoriteTitle ? ": " + button.dataset.favoriteTitle : ""));
   button.querySelector("svg").setAttribute("fill", active ? "currentColor" : "none");
   button.hidden = false;
  }
 }
 for (const button of buttons) button.addEventListener("click", () => {
  const key = button.dataset.favoriteKey;
  if(account){const [kind,id]=key.split(":");button.disabled=true;(keys.includes(key)?account.remove(kind,id):account.add(kind,id)).catch(()=>{button.title="Не удалось изменить избранное";}).finally(()=>{button.disabled=false;});return;}
  keys = keys.includes(key) ? keys.filter(k => k !== key) : [...keys, key];
  try { localStorage.setItem(storageKey, JSON.stringify(keys)); } catch {}
  render();
  window.dispatchEvent(new CustomEvent("pulse:favorites", {detail: keys}));
 });
 window.addEventListener("storage", event => {
  if (!account && (event.key === storageKey || event.key === null)) { keys = read(); render(); }
 });
 window.addEventListener("pulse:favorites", event => { if(account)return; keys = Array.isArray(event.detail) ? event.detail : read(); render(); });
 window.addEventListener("pulse:account-favorites", event => {if(account){keys=accountKeys(event.detail);render();}});
 window.addEventListener("pageshow", () => { if(!account){keys = read(); render();} });
 render();
})();
