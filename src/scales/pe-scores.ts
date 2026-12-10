// Clinical review required before publication. ESC/ERS 2019 tables 5, 7 and supplementary table 1.
export type WellsInput = {dvt:boolean;alternativeLessLikely:boolean;heartRateOver100:boolean;immobilizationOrSurgery:boolean;previousVte:boolean;hemoptysis:boolean;cancer:boolean};
export type GenevaInput = {previousVte:boolean;heartRate:number;surgeryOrFracture:boolean;hemoptysis:boolean;cancer:boolean;unilateralPain:boolean;deepVeinPainAndEdema:boolean;age:number};
export function wellsInterpretation(score:number){
  return {three:score<2?"low":score<=6?"intermediate":"high",two:score<=4?"unlikely":"likely"} as const;
}
export function genevaInterpretation(score:number){
  return {three:score<=3?"low":score<=10?"intermediate":"high",two:score<=5?"unlikely":"likely"} as const;
}
function flags(values:unknown[]){return values.every(v=>typeof v==="boolean");}
function validNumber(v:number,min:number){return Number.isFinite(v)&&v>=min;}
export function calculateWells(x:WellsInput){
  const values=[x.dvt,x.alternativeLessLikely,x.heartRateOver100,x.immobilizationOrSurgery,x.previousVte,x.hemoptysis,x.cancer];
  if(!flags(values))return null;
  const score=values.reduce((sum,v,i)=>sum+(v?[3,3,1.5,1.5,1.5,1,1][i]:0),0);
  return {score,...wellsInterpretation(score)};
}
export function calculateGeneva(x:GenevaInput){
  const values=[x.previousVte,x.surgeryOrFracture,x.hemoptysis,x.cancer,x.unilateralPain,x.deepVeinPainAndEdema];
  if(!flags(values)||!validNumber(x.heartRate,0)||!Number.isInteger(x.heartRate)||!Number.isInteger(x.age)||x.age<18)return null;
  const score=values.reduce((sum,v,i)=>sum+(v?[3,2,2,2,3,4][i]:0),0)+(x.heartRate>=95?5:x.heartRate>=75?3:0)+Number(x.age>65);
  return {score,...genevaInterpretation(score)};
}
export type SpesiInput={age:number;cancer:boolean;heartFailure:boolean;lungDisease:boolean;heartRate:number;sbp:number;saturation:number};
export type PesiInput=SpesiInput & {male:boolean;respiratoryRate:number;temperature:number;alteredMentalStatus:boolean};
function validCommon(x:SpesiInput){
  return Number.isInteger(x.age)&&x.age>=18&&flags([x.cancer,x.heartFailure,x.lungDisease])&&validNumber(x.heartRate,0)&&validNumber(x.sbp,0)&&validNumber(x.saturation,0)&&x.saturation<=100;
}
export function calculateSpesi(x:SpesiInput){
  if(!validCommon(x))return null;
  const score=[x.age>80,x.cancer,x.heartFailure||x.lungDisease,x.heartRate>=110,x.sbp<100,x.saturation<90].filter(Boolean).length;
  return {score,risk:score===0?"low":"elevated",mortalityPercent:score===0?1:10.9};
}
export function calculatePesi(x:PesiInput){
  if(!validCommon(x)||!flags([x.male,x.alteredMentalStatus])||!validNumber(x.respiratoryRate,0)||!Number.isFinite(x.temperature))return null;
  const score=x.age+10*Number(x.male)+30*Number(x.cancer)+10*Number(x.heartFailure)+10*Number(x.lungDisease)+20*Number(x.heartRate>=110)+30*Number(x.sbp<100)+20*Number(x.respiratoryRate>=30)+20*Number(x.temperature<36)+60*Number(x.alteredMentalStatus)+20*Number(x.saturation<90);
  return {score,riskClass:score<=65?"I":score<=85?"II":score<=105?"III":score<=125?"IV":"V"};
}
