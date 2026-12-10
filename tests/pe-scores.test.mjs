import assert from "node:assert/strict";
import {test} from "node:test";
import {build} from "esbuild";
const b=await build({entryPoints:["src/scales/pe-scores.ts"],bundle:true,platform:"node",format:"esm",write:false});
const {calculateWells,calculateGeneva,calculatePesi,calculateSpesi,wellsInterpretation,genevaInterpretation}=await import("data:text/javascript;base64,"+Buffer.from(b.outputFiles[0].text).toString("base64"));
const w={dvt:false,alternativeLessLikely:false,heartRateOver100:false,immobilizationOrSurgery:false,previousVte:false,hemoptysis:false,cancer:false};
const g={previousVte:false,heartRate:74,surgeryOrFracture:false,hemoptysis:false,cancer:false,unilateralPain:false,deepVeinPainAndEdema:false,age:65};
const p={age:65,cancer:false,heartFailure:false,lungDisease:false,heartRate:109,sbp:100,saturation:90,male:false,respiratoryRate:29,temperature:36,alteredMentalStatus:false};
test("Wells individual weights and endpoints",()=>{
 assert.equal(calculateWells(w).score,0);
 for(const [key,weight] of Object.entries({dvt:3,alternativeLessLikely:3,heartRateOver100:1.5,immobilizationOrSurgery:1.5,previousVte:1.5,hemoptysis:1,cancer:1}))assert.equal(calculateWells({...w,[key]:true}).score,weight);
 assert.equal(calculateWells(Object.fromEntries(Object.keys(w).map(k=>[k,true]))).score,12.5);
 assert.equal(calculateWells({...w,cancer:undefined}),null);
});
test("Wells fractional boundaries",()=>{
 for(const [score,three,two] of [[1.5,"low","unlikely"],[2,"intermediate","unlikely"],[4,"intermediate","unlikely"],[4.5,"intermediate","likely"],[6,"intermediate","likely"],[6.5,"high","likely"]])assert.deepEqual(wellsInterpretation(score),{three,two});
});
test("Geneva weights and mutually exclusive heart rate",()=>{
 assert.equal(calculateGeneva(g).score,0);
 for(const [key,weight] of Object.entries({previousVte:3,surgeryOrFracture:2,hemoptysis:2,cancer:2,unilateralPain:3,deepVeinPainAndEdema:4}))assert.equal(calculateGeneva({...g,[key]:true}).score,weight);
 for(const [heartRate,score] of [[74,0],[75,3],[94,3],[95,5]])assert.equal(calculateGeneva({...g,heartRate}).score,score);
 assert.equal(calculateGeneva({...g,age:66}).score,1);
 assert.equal(calculateGeneva({...g,heartRate:NaN}),null);
 for(const [score,three,two] of [[3,"low","unlikely"],[4,"intermediate","unlikely"],[5,"intermediate","unlikely"],[6,"intermediate","likely"],[10,"intermediate","likely"],[11,"high","likely"]])assert.deepEqual(genevaInterpretation(score),{three,two});
});
test("PESI class boundaries and individual weights",()=>{
 for(const [age,riskClass] of [[65,"I"],[66,"II"],[85,"II"],[86,"III"],[105,"III"],[106,"IV"],[125,"IV"],[126,"V"]])assert.equal(calculatePesi({...p,age}).riskClass,riskClass);
 for(const [key,value,weight] of [["male",true,10],["cancer",true,30],["heartFailure",true,10],["lungDisease",true,10],["heartRate",110,20],["sbp",99,30],["respiratoryRate",30,20],["temperature",35.9,20],["alteredMentalStatus",true,60],["saturation",89,20]])assert.equal(calculatePesi({...p,[key]:value}).score,65+weight);
 assert.equal(calculatePesi({...p,saturation:101}),null);
 assert.equal(calculatePesi({...p,temperature:undefined}),null);
});
test("sPESI thresholds and shared cardiopulmonary criterion",()=>{
 assert.equal(calculateSpesi(p).score,0);
 assert.equal(calculateSpesi({...p,age:80}).score,0);
 for(const [key,value] of [["age",81],["cancer",true],["heartFailure",true],["lungDisease",true],["heartRate",110],["sbp",99],["saturation",89]])assert.equal(calculateSpesi({...p,[key]:value}).score,1);
 assert.equal(calculateSpesi({...p,heartFailure:true,lungDisease:true}).score,1);
 assert.equal(calculateSpesi({...p,age:81,cancer:true,heartFailure:true,lungDisease:true,heartRate:110,sbp:99,saturation:89}).score,6);
 assert.equal(calculateSpesi({...p,cancer:undefined}),null);
});
