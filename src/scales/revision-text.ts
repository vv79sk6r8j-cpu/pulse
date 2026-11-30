// Read only the text snapshot of the current isolated revision.
export function revisionText(key: string, fallback: string): string {
  if (typeof document === "undefined") return fallback;
  try {
    const node = document.getElementById("pulse-calculator-texts");
    const texts = node ? JSON.parse(node.textContent || "{}") : {};
    return typeof texts[key] === "string" && texts[key].trim() ? texts[key] : fallback;
  } catch { return fallback; }
}
