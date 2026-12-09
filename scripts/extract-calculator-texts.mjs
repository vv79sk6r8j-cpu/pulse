import ts from "typescript";
import { readFileSync, writeFileSync } from "node:fs";

const sources = {
  RASS:"src/scales/rass.ts", qSOFA:"src/scales/qsofa.ts",
  GCS:"src/scales/gcs.tsx", FOUR:"src/scales/four.tsx",
  ASA:"src/scales/asa.tsx", SOFA:"src/scales/sofa.tsx",
  KDIGO:"src/scales/kdigo.tsx", IBW:"src/calculators/ibw.tsx",
  Renal:"src/calculators/renal.tsx", Infusion:"src/calculators/infusion.tsx",
};
const catalog = {};
for (const [key,path] of Object.entries(sources)) {
  const source = ts.createSourceFile(path, readFileSync(path,"utf8"), ts.ScriptTarget.Latest,true);
  const entries = {};
  function visit(node) {
    if (ts.isCallExpression(node) && ts.isIdentifier(node.expression) && node.expression.text === "revisionText") {
      const [id,value] = node.arguments;
      if (!id || !value || !ts.isStringLiteral(id) || !ts.isStringLiteralLike(value))
        throw new Error(path + ": revisionText requires literal ID and default");
      if (Object.hasOwn(entries,id.text) && entries[id.text] !== value.text)
        throw new Error(path + ": conflicting text ID " + id.text);
      entries[id.text] = value.text;
    }
    ts.forEachChild(node,visit);
  }
  visit(source);
  catalog[key] = Object.fromEntries(Object.entries(entries).sort(([a],[b])=>a.localeCompare(b,"en")));
}
const output = JSON.stringify(catalog,null,2)+"\n";
const target = "apps/calculators/text_catalog.json";
if (process.argv.includes("--check")) {
  if (readFileSync(target,"utf8") !== output) throw new Error("Calculator text catalog is stale");
} else if (process.argv.includes("--write")) {
  writeFileSync(target,output);
} else {
  process.stdout.write(output);
}
