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
  let favorites = read("favorites");
  let history = read("history");
  const buttons = [...document.querySelectorAll("[data-kes-favorite]")];
  function renderList(id, items, favorite) {
    const target = document.getElementById(id);
    target.replaceChildren();
    if (!items.length) { target.textContent = "Пока пусто"; return; }
    for (const item of items) {
      const row = document.createElement("p");
      const link = document.createElement("a");
      const code = favorite ? item.slice(item.indexOf(":") + 1) : item;
      link.textContent = code;
      link.href = "?" + new URLSearchParams({q: code}).toString();
      row.append(link);
      if (favorite) {
        const remove = document.createElement("button");
        remove.type = "button";
        remove.textContent = "Удалить";
        remove.addEventListener("click", () => {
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
      const active = favorites.includes(button.dataset.kesFavorite);
      button.textContent = active ? "★" : "☆";
      button.setAttribute("aria-pressed", String(active));
      button.setAttribute("aria-label", (active ? "Удалить из избранного: " : "В избранное: ") + button.dataset.code);
    }
  }
  for (const button of buttons) {
    button.addEventListener("click", () => {
      const key = button.dataset.kesFavorite;
      favorites = favorites.includes(key) ? favorites.filter(x => x !== key) : [key, ...favorites];
      save("favorites", favorites); render();
    });
  }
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
