import assert from "node:assert/strict";
import {test} from "node:test";
import {build} from "esbuild";
const b=await build({entryPoints:["src/scales/sofa.tsx"],bundle:true,platform:"node",format:"esm",write:false});
const {oxygenationIndex,calculateSofa}=await import("data:text/javascript;base64,"+Buffer.from(b.outputFiles[0].text).toString("base64"));
const base={platelets:"150",bilirubin:"10",map:"70",pressor:"none",gcs:"15",creatinine:"80",urine:"1000",fio2:"100",respSupport:"yes"};
test("SOFA oxygenation thresholds",()=>{for(const [p,score] of [[99,4],[100,3],[199,3],[200,2],[299,2],[300,1],[399,1],[400,0]])assert.equal(calculateSofa({...base,pao2:String(p)})[0],score);});
test("SOFA no respiratory support caps respiratory score at 2",()=>assert.equal(calculateSofa({...base,pao2:"50",respSupport:"no"})[0],2));
test("SOFA oxygenation units and invalid values",()=>{assert.equal(oxygenationIndex({pao2:"80",fio2:"40"}),200);assert.ok(Math.abs(oxygenationIndex({pao2:"10",fio2:"50"},{pao2:"alt"})-150.0124)<1e-8);for(const fio2 of ["","0","20","101","abc"])assert.equal(calculateSofa({...base,pao2:"80",fio2}),null);assert.equal(calculateSofa({...base,pao2:""}),null);});

test("SOFA mean arterial pressure is normalized in calculation",()=>{assert.equal(calculateSofa({...base,pao2:"400",map:"10"},{map:"alt"})[3],0);assert.equal(calculateSofa({...base,pao2:"400",map:"9"},{map:"alt"})[3],1);});
