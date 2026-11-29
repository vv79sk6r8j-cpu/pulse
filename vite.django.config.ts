import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
export default defineConfig({plugins:[react()],base:"/static/pulse/frontend/",build:{outDir:"frontend_build",emptyOutDir:true,cssCodeSplit:false,rollupOptions:{input:"src/main.tsx",output:{entryFileNames:"pulse.js",assetFileNames:asset=>asset.name?.endsWith(".css")?"pulse.css":"assets/[name]-[hash][extname]",chunkFileNames:"chunks/[name]-[hash].js"}}}});
