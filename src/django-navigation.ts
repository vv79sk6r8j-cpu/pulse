export const djangoShell = document.getElementById("root")?.dataset.django === "true";
export const routes: Record<string,string> = {"Главная":"/","Теория":"/theory/","Шкалы и расчёты":"/calculators/","POCUS":"/pocus/","Документы":"/documents/","Справочники":"/references/","PE":"/theory/pe/","GCS":"/calculators/gcs/","RASS":"/calculators/rass/","qSOFA":"/calculators/qsofa/","ASA":"/calculators/asa/","FOUR":"/calculators/four/","SOFA":"/calculators/sofa/","IBW":"/calculators/ibw/","Renal":"/calculators/renal/","Infusion":"/calculators/infusion/","KDIGO":"/calculators/kdigo/","preoperative-questionnaire":"/documents/preoperative-questionnaire/","preoperative-examination":"/documents/preoperative-examination/","anesthesia-preparation":"/documents/anesthesia-preparation/"};
export const initialPage = document.getElementById("root")?.dataset.page || "Главная";
export const enabledSections = new Set(JSON.parse(document.getElementById("pulse-enabled")?.textContent || "[]") as string[]);

export type CatalogItem = {id:number;namespace:string;key:string;title:string;description:string;url:string};
export const catalog: Record<string,CatalogItem[]> = JSON.parse(document.getElementById("pulse-catalog")?.textContent || "{}");
export const related: {title:string;url:string;description?:string}[] = JSON.parse(document.getElementById("pulse-related")?.textContent || "[]");
if(djangoShell) for(const items of Object.values(catalog)) for(const item of items) if(item.key && !Object.prototype.hasOwnProperty.call(Object.prototype,item.key)) routes[item.key]=item.url;

export const calculatorTexts = JSON.parse(document.getElementById("pulse-calculator-texts")?.textContent || "{}") || {};

// Home modules are opt-in; absent settings and non-home pages stay disabled.
const homeFlags = JSON.parse(document.getElementById("pulse-home-features")?.textContent || "{}") || {};
export const homeFeatures = {banners: homeFlags.banners === true, stories: homeFlags.stories === true, surveys: homeFlags.surveys === true};

export type Communication = {id:number;title:string;body:string;image:string;url:string;format:string;presentation:string};
export type Survey = {id:number;title:string;question:string;options:string[];placement:string;delay: number; repeatHours?: number};
export const homeCommunications: {banners?:Communication[];stories?:Communication[];surveys?:Survey[];csrf?:string} = JSON.parse(document.getElementById("pulse-home-communications")?.textContent || "{}") || {};

export const feedbackOptions = JSON.parse(document.getElementById("pulse-feedback")?.textContent || "{}") || {};
