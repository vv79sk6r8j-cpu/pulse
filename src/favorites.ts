import { useEffect, useState } from "react";
import type { CatalogItem } from "./django-navigation";

type AccountTarget = {kind: string; key: string};
type AccountFavorites = {list(): AccountTarget[]; add(kind:string,key:string):Promise<AccountTarget[]>; remove(kind:string,key:string):Promise<AccountTarget[]>};
const account = () => (window as Window & {pulseAccountFavorites?: AccountFavorites}).pulseAccountFavorites;
const accountKeys = (items: AccountTarget[]) => items.map(x => x.kind + ":" + x.key);
const storageKey = "pulse.favorites.v1";
export const favoriteKey = (item: CatalogItem) => item.namespace + ":" + item.id;
function read(): string[] {
  try {
    const value: unknown = JSON.parse(localStorage.getItem(storageKey) || "[]");
    return Array.isArray(value) ? [...new Set(value.filter((key): key is string => typeof key === "string" && /^[a-z_]+:\d+$/.test(key)))] : [];
  } catch { return []; }
}
export function useFavorites() {
  const [keys, setKeys] = useState(() => account() ? accountKeys(account()!.list()) : read());
  useEffect(() => {
    const sync = (event: StorageEvent) => { if (!account() && (event.key === storageKey || event.key === null)) setKeys(read()); };
    window.addEventListener("storage", sync);
    const localSync = (event: Event) => {
      if (account()) return;
      const next = (event as CustomEvent<string[]>).detail;
      setKeys(Array.isArray(next) ? next : read());
    };
    const restore = () => { if (!account()) setKeys(read()); };
    const accountSync = (event: Event) => setKeys(accountKeys((event as CustomEvent<AccountTarget[]>).detail));
    window.addEventListener("pulse:account-favorites", accountSync);
    if(account()) setKeys(accountKeys(account()!.list()));
    window.addEventListener("pulse:favorites", localSync);
    window.addEventListener("pageshow", restore);
    return () => {
      window.removeEventListener("pulse:account-favorites", accountSync);
      window.removeEventListener("storage", sync);
      window.removeEventListener("pulse:favorites", localSync);
      window.removeEventListener("pageshow", restore);
    };
  }, []);
  function toggle(item: CatalogItem) {
    const key = favoriteKey(item);
    const api = account();
    if(api) { (keys.includes(key) ? api.remove(item.namespace, String(item.id)) : api.add(item.namespace, String(item.id))).catch(() => window.alert("Не удалось изменить избранное.")); return; }
    const next = keys.includes(key) ? keys.filter(k => k !== key) : [...keys, key];
    try { localStorage.setItem(storageKey, JSON.stringify(next)); } catch { /* session-only fallback */ }
    setKeys(next);
    window.dispatchEvent(new CustomEvent("pulse:favorites", { detail: next }));
  }
  return { keys, toggle };
}
