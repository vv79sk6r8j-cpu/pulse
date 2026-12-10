document.addEventListener("DOMContentLoaded", () => {
  const status = document.getElementById("kes-status");
  document.querySelectorAll("[data-kes-copy]").forEach(button => {
    button.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(button.dataset.kesCopy);
        status.textContent = "Скопировано: " + button.dataset.kesCopy;
      } catch {
        status.textContent = "Не удалось скопировать код. Выделите его вручную.";
      }
    });
  });
});

document.addEventListener("DOMContentLoaded", () => {
  const query = document.getElementById("kes-query");
  const prefix = "pulse.kes." + query.dataset.region + ".";
  function read(key) {
    try { const data = JSON.parse(localStorage.getItem(prefix + key) || "[]"); return Array.isArray(data) ? data.filter(x => typeof x === "string") : []; }
    catch { return []; }
  }
  function save(key, data) {
    try { localStorage.setItem(prefix + key, JSON.stringify(data)); } catch {}
  }
  const account = window.pulseAccountFavorites;
  const accountKey = button => JSON.stringify([query.dataset.region,button.dataset.group,button.dataset.normalizedCode]);
  const accountRows = () => account.list().filter(x=>x.kind==="kes").flatMap(x=>{try{const p=JSON.parse(x.key);return p[0]===query.dataset.region?[x.key]:[];}catch{return [];}});
  let favorites = account ? accountRows() : read("favorites");
  let history = read("history");
  const buttons = [...document.querySelectorAll("[data-kes-favorite]")];
  function renderList(id, items, favorite) {
    const target = document.getElementById(id);
    target.replaceChildren();
    if (!items.length) { target.textContent = "Пока пусто"; return; }
    for (const item of items) {
      const row = document.createElement("p");
      const link = document.createElement("a");
      const code = favorite ? (account ? JSON.parse(item)[2] : item.slice(item.indexOf(":") + 1)) : item;
      link.textContent = code;
      link.href = "?" + new URLSearchParams({q: code}).toString();
      row.append(link);
      if (favorite) {
        const remove = document.createElement("button");
        remove.type = "button";
        remove.textContent = "Удалить";
        remove.addEventListener("click", async () => {
          if(account){try{await account.remove("kes",item);}catch{document.getElementById("kes-status").textContent="Не удалось изменить избранное";}return;}
          favorites = favorites.filter(x => x !== item);
          save("favorites", favorites); render();
        });
        row.append(" ", remove);
      }
      target.append(row);
    }
  }
  function render() {
    renderList("kes-favorites", favorites, true);
    renderList("kes-history", history, false);
    for (const button of buttons) {
      const active = favorites.includes(account ? accountKey(button) : button.dataset.kesFavorite);
      button.textContent = active ? "★" : "☆";
      button.setAttribute("aria-pressed", String(active));
      button.setAttribute("aria-label", (active ? "Удалить из избранного: " : "В избранное: ") + button.dataset.code);
    }
  }
  for (const button of buttons) {
    button.addEventListener("click", async () => {
      if(account){const key=accountKey(button);button.disabled=true;try{await (favorites.includes(key)?account.remove("kes",key):account.add("kes",key));}catch{document.getElementById("kes-status").textContent="Не удалось изменить избранное";}finally{button.disabled=false;}return;}
      const key = button.dataset.kesFavorite;
      favorites = favorites.includes(key) ? favorites.filter(x => x !== key) : [key, ...favorites];
      save("favorites", favorites); render();
    });
  }
  if(account)window.addEventListener("pulse:account-favorites",()=>{favorites=accountRows();render();});
  if (query.value.trim()) {
    const value = query.value.trim();
    history = [value, ...history.filter(x => x !== value)].slice(0, 20);
    save("history", history);
  }
  document.getElementById("kes-clear-history").addEventListener("click", () => {
    history = []; save("history", history); render();
  });
  render();
});
