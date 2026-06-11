import path from "node:path";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Tracera frontend dev server on 5176; proxy /api to FastAPI backend on 8006.
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  server: {
    port: 5176,
    proxy: {
      "/api": {
        target: "http://localhost:8006",
        changeOrigin: true,
      },
    },
  },
});
