import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: { port: 5173, open: true },
  build: {
    rollupOptions: {
      output: {
        // Separate long-lived chunks so code changes don't re-download libraries or geography data.
        manualChunks(id) {
          if (id.includes("node_modules/leaflet")) return "leaflet";
          if (/node_modules\/(react|react-dom|scheduler)\//.test(id)) return "react";
          if (id.includes("/src/data/")) return "geo-data";
          return undefined;
        },
      },
    },
  },
});
