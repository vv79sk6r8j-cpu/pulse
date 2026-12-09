import catalog from "./qsofa.texts.json";

import { revisionText } from "./revision-text";

export const qsofaTexts = Object.fromEntries(
  Object.entries(catalog).map(([key, fallback]) => [key, revisionText(key, fallback)])
) as typeof catalog;
export type QsofaTexts = typeof qsofaTexts;
