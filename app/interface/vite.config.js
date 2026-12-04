import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// En développement, les appels /api sont transmis au serveur Python (python app/serveur.py)
export default defineConfig({
  plugins: [react()],
  server: { proxy: { "/api": "http://127.0.0.1:8000" } },
});
