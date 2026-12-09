import { revisionText } from "../scales/revision-text";
import catalog from "../../apps/calculators/text_catalog.json";
const text = (key: keyof typeof catalog.RASS): string => revisionText(key, catalog.RASS[key]);
export const rassMeta = {
  validation: {score:{required:true}},
  category: text("category"),
  title: text("title"),
  subtitle: text("subtitle"),
  shortTitle: text("shortTitle"),
  cardTitle: text("cardTitle"),
  instruction: text("instruction"),
  catalogDescription: text("catalogDescription"),
  disclaimer: text("disclaimer"),
  sourceLabel: text("sourceLabel")
} as const;

/** RASS criteria. Edit clinical wording in the shared dictionary; keep scores unchanged unless validated. */
export const rass = [
  {score:4,name:text("score4Name"),detail:text("score4Detail")},
  {score:3,name:text("score3Name"),detail:text("score3Detail")},
  {score:2,name:text("score2Name"),detail:text("score2Detail")},
  {score:1,name:text("score1Name"),detail:text("score1Detail")},
  {score:0,name:text("score0Name"),detail:text("score0Detail")},
  {score:-1,name:text("scoreMinus1Name"),detail:text("scoreMinus1Detail")},
  {score:-2,name:text("scoreMinus2Name"),detail:text("scoreMinus2Detail")},
  {score:-3,name:text("scoreMinus3Name"),detail:text("scoreMinus3Detail")},
  {score:-4,name:text("scoreMinus4Name"),detail:text("scoreMinus4Detail")},
  {score:-5,name:text("scoreMinus5Name"),detail:text("scoreMinus5Detail")}
] as const;
export const rassSource="https://www.sccm.org/SCCM/media/SCCM/PDFs/Agitation-Richmond-Agitation-Sedation-Scale.pdf";
