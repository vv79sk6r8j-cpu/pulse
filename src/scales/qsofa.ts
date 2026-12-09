import catalog from "../../apps/calculators/text_catalog.json";
export const qsofaMeta = {
  validation: {resp:{required:true,min:0,warnMax:80,integer:true,unit:'1/мин'},sbp:{required:true,min:0,warnMax:400,integer:true,unit:'мм рт. ст.'},mental:{required:true}},
  validationSources: {resp:"ANZICS Adult Patient Database Dictionary v6.1, respiratory rate 1–80; zero retained for apnea; https://www.anzics.org/wp-content/uploads/2021/03/ANZICS-APD-Dictionary-Version-6.1.pdf",sbp:"CLIF DQA P.2, SBP 0–400; https://clif-icu.com/data-quality"},
  category: catalog.qSOFA.category,
  title: catalog.qSOFA.title,
  subtitle: catalog.qSOFA.subtitle,
  shortTitle: catalog.qSOFA.shortTitle,
  cardTitle: catalog.qSOFA.cardTitle,
  instruction: catalog.qSOFA.instruction,
  catalogDescription: catalog.qSOFA.catalogDescription,
  disclaimer: catalog.qSOFA.disclaimer,
  sourceLabel: catalog.qSOFA.sourceLabel
} as const;

/** qSOFA: thresholds from Sepsis-3; keep scoring separate from presentation. */
export const qsofaSource="https://jamanetwork.com/journals/jama/fullarticle/2492881";
export function calculateQsofa(respiratoryRate:number,systolicBP:number,alteredMentalStatus:boolean){
  return Number(respiratoryRate>=22)+Number(systolicBP<=100)+Number(alteredMentalStatus);
}
