import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

const proxy = {
  "/api/v1/": {
    target: process.env.DJANGO_URL || "http://127.0.0.1:8000",
    changeOrigin: true,
  },
};
export default defineConfig({
  plugins: [react()],
  server: { proxy },
  preview: { proxy },
});
