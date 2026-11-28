import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  base: "/LUMA-AI/",
  plugins: [react()],
  server: {
    port: 5173,
    strictPort: true
  }
});
