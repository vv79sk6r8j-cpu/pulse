import React from "react";
import { createRoot } from "react-dom/client";
import EarlyScaleTool from "./ScaleTool";
import { qsofaTexts, type QsofaTexts } from "./qsofa-texts";

const root = document.getElementById("root");
const raw = document.getElementById("pulse-calculator-texts")?.textContent;
if (!root || !raw) throw new Error("Missing revision context");
const texts = JSON.parse(raw) as QsofaTexts;
if (Object.keys(qsofaTexts).some(key => typeof texts[key as keyof QsofaTexts] !== "string")) {
  throw new Error("Incomplete revision texts");
}
createRoot(root).render(<EarlyScaleTool kind="qSOFA" onBack={() => {}} texts={texts}/>);
