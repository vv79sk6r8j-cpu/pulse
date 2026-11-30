import { mkdir, cp } from "node:fs/promises";
await mkdir("frontend_build/math",{recursive:true});
for (const name of ["katex.min.css","katex.min.js","fonts"]) await cp("node_modules/katex/dist/"+name,"frontend_build/math/"+name,{recursive:true});
await cp("node_modules/katex/dist/contrib/auto-render.min.js","frontend_build/math/auto-render.min.js");
await cp("node_modules/katex/LICENSE","frontend_build/math/LICENSE");
