import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
const read = p => readFileSync(new URL("../"+p, import.meta.url), "utf8");
const paths = s => [...s.matchAll(/<path\b[^>]*\bd="([^"]+)"/g)].map(m=>m[1]);
test("shared visual assets preserve geometry and stable identifiers",()=>{
 const sprite=read("apps/home/static/pulse/brand/sections.svg");
 const ids=[...sprite.matchAll(/<symbol id="([^"]+)"/g)].map(m=>m[1]);
 assert.deepEqual(ids,["home","clinical_content","calculators","documents","references","pocus"]);
 const pocus=sprite.match(/<symbol id="pocus"[^>]*>(.*?)<\/symbol>/s)[1];
 assert.deepEqual(paths(pocus),paths(read("src/components/icons/PocusIcon.tsx")));
 assert.deepEqual(paths(read("apps/home/static/pulse/brand/mark.svg")),paths(read("src/components/icons/PulseMark.tsx")));
 assert.equal(read("public/icon.svg").trim(),read("apps/home/static/pulse/twix-logo.svg").trim());
});
