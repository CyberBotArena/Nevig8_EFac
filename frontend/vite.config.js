import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// The backend has no CORS middleware, so in development we proxy /api to it.
// Change the target with:  VITE_API_TARGET=http://host:port npm run dev
const target = process.env.VITE_API_TARGET || "http://localhost:8000";

export default defineConfig({
  plugins: [react()],
  server: {
    host: true, // reachable from your phone on the same Wi-Fi (needed for camera tests over HTTPS tunnels)
    port: 5173,
    proxy: { "/api": { target, changeOrigin: true } },
  },
  preview: { proxy: { "/api": { target, changeOrigin: true } } },
});
