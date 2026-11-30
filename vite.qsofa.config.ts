import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  publicDir: false,
  build: {
    outDir: "calculator_build/qsofa",
    emptyOutDir: true,
    rollupOptions: {
      input: "src/scales/qsofa-preview.tsx",
      output: { inlineDynamicImports: true, entryFileNames: "bundle.js" },
    },
  },
});
