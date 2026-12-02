import { useEffect, useState } from "react";
import type { CatalogItem } from "./django-navigation";

const storageKey = "pulse.favorites.v1";
export const favoriteKey = (item: CatalogItem) => item.namespace + ":" + item.id;
function read(): string[] {
  try {
    const value: unknown = JSON.parse(localStorage.getItem(storageKey) || "[]");
    return Array.isArray(value) ? [...new Set(value.filter((key): key is string => typeof key === "string" && /^[a-z_]+:\d+$/.test(key)))] : [];
  } catch { return []; }
}
export function useFavorites() {
  const [keys, setKeys] = useState(read);
  useEffect(() => {
    const sync = (event: StorageEvent) => { if (event.key === storageKey || event.key === null) setKeys(read()); };
    window.addEventListener("storage", sync);
    return () => window.removeEventListener("storage", sync);
  }, []);
  function toggle(item: CatalogItem) {
    const key = favoriteKey(item);
    const next = keys.includes(key) ? keys.filter(k => k !== key) : [...keys, key];
    try { localStorage.setItem(storageKey, JSON.stringify(next)); } catch { /* session-only fallback */ }
    setKeys(next);
  }
  return { keys, toggle };
}
