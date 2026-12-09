import React from "react";
import { createRoot } from "react-dom/client";
import QsofaTool from "./QsofaTool";
import styles from "../styles.css?inline";

const root = document.getElementById("root");
const raw = document.getElementById("pulse-calculator-texts")?.textContent;
if (!root || !raw) throw new Error("Missing revision context");
const texts: unknown = JSON.parse(raw);
if (!texts || typeof texts !== "object" || Array.isArray(texts) ||
    Object.values(texts).some(value => typeof value !== "string")) {
  throw new Error("Invalid revision texts");
}
// Older immutable snapshots need not contain keys introduced by later builds.
// The tool resolves absent keys from its own bundled dictionary.
const style = document.createElement("style");
style.textContent = styles;
document.head.appendChild(style);
createRoot(root).render(<QsofaTool onBack={() => {}} texts={texts as Record<string, string>}/>);
