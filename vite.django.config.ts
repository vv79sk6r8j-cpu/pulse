import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
export default defineConfig({plugins:[react()],base:"/static/pulse/frontend/",build:{outDir:"frontend_build",emptyOutDir:true,cssCodeSplit:false,rollupOptions:{input:{pulse:"src/main.tsx","twix-code-editor":"src/twix/code-editor-entry.ts"},output:{entryFileNames:"[name].js",assetFileNames:asset=>asset.name?.endsWith(".css")?"pulse.css":"assets/[name]-[hash][extname]",chunkFileNames:"chunks/[name]-[hash].js"}}}});
