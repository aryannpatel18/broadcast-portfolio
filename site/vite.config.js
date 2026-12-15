import { existsSync } from "node:fs";
import path from "node:path";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

// npm run preview: serve dist/_pages/<path>.html at /<path>, the same rule as public/.htaccess on the live server.
const storyPages = {
  name: "story-pages",
  configurePreviewServer(server) {
    server.middlewares.use((req, res, next) => {
      const m = /^\/(stories\/[a-z0-9-]+)\/?(\?.*)?$/.exec(req.url);
      const root = path.resolve(server.config.root, server.config.build.outDir);
      if (m && existsSync(path.join(root, "_pages", `${m[1]}.html`))) req.url = `/_pages/${m[1]}.html${m[2] || ""}`;
      next();
    });
  },
};

export default defineConfig({
  plugins: [react(), tailwindcss(), storyPages],
  server: { watch: { ignored: ["**/exports/**"] } },
});
