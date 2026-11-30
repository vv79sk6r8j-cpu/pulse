import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
const key = process.env.PULSE_SCALE;
if (!key || !["rass","gcs","four","asa","sofa","kdigo","ibw","renal","infusion"].includes(key)) throw new Error("Unknown scale");
export default defineConfig({plugins:[react()],publicDir:false,build:{outDir:"calculator_build/"+key,emptyOutDir:true,rollupOptions:{input:"src/scales/"+key+"-revision.tsx",output:{inlineDynamicImports:true,entryFileNames:"bundle.js"}}}});
