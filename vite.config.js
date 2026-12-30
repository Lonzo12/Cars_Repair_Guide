import { defineConfig } from "vite";
import { VitePWA } from "vite-plugin-pwa";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { corePartPaths, listedPartPaths, MODEL_CACHE } from "./model-assets.js";

const revisions = Object.fromEntries(
  [...listedPartPaths].map((path) => [
    path,
    createHash("sha256")
      .update(readFileSync(new URL("./public/" + path, import.meta.url)))
      .digest("hex"),
  ]),
);
export default defineConfig({
  define: { __PART_VERSIONS__: JSON.stringify(revisions) },
  build: {
    // Keep data chunks independently versioned and smaller than the service
    // worker's per-file precache cap as the detailed catalogue grows.
    rollupOptions: {
      output: {
        manualChunks(id) {
          const normalized = id.replaceAll("\\", "/");
          const file = normalized.split("/").at(-1);
          if (normalized.includes("/model/parts/") && file.endsWith(".json")) {
            return "raum-data-" + file.replace(".json", "");
          }
        },
      },
    },
  },
  plugins: [
    VitePWA({
      registerType: "autoUpdate",
      workbox: {
        maximumFileSizeToCacheInBytes: 4000000,
        // Keep the shell and the original root engine model, and explicitly
        // precache only catalogue assets referenced by existing guides.
        globPatterns: ["**/*.{js,css,html,woff2,webp,png}", "*.glb"],
        additionalManifestEntries: [...corePartPaths].map((url) => ({
          url,
          revision: revisions[url],
        })),
        cleanupOutdatedCaches: true,
        runtimeCaching: [
          {
            urlPattern: ({ url }) =>
              url.origin === self.location.origin &&
              /\/parts\/[a-zA-Z0-9_/-]+\.glb$/.test(url.pathname),
            handler: "CacheFirst",
            options: {
              cacheName: MODEL_CACHE,
              cacheableResponse: { statuses: [200] },
            },
          },
        ],
      },
      manifest: {
        name: "АвтоГид — Toyota Raum",
        short_name: "АвтоГид",
        lang: "ru",
        theme_color: "#fff9eb",
        background_color: "#fff9eb",
        display: "standalone",
        icons: [192, 512].map((n) => ({
          src: "icon-" + n + ".png",
          sizes: n + "x" + n,
          type: "image/png",
        })),
      },
    }),
  ],
});
