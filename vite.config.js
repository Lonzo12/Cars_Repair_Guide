import { defineConfig } from "vite";
import { VitePWA } from "vite-plugin-pwa";
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { readyGeometryPacker, packGeometry } from "./model/pack-geometry.mjs";
import { createHash } from "node:crypto";
import { corePartPaths, listedPartPaths, MODEL_CACHE } from "./model-assets.js";

export default defineConfig(async ({ command }) => {
  const packed = new Map(), revisions = {};
  let originalBytes = 0, packedBytes = 0;
  if (command === "build") await readyGeometryPacker();
  for (const path of listedPartPaths) {
    const source = readFileSync(new URL("./public/" + path, import.meta.url));
    // Keep core guide assets byte-exact, and preserve source models for
    // authoring, download and independent geometry checks. Small optional
    // models also use lossless packing to keep the growing catalogue within
    // the deployment archive budget; packed views are round-trip verified.
    const bytes = command === "build" && !corePartPaths.has(path) && source.length >= 8 * 1024
      ? packGeometry(source) : source;
    if (bytes !== source) {
      packed.set(path, bytes);
      originalBytes += source.length;
      packedBytes += bytes.length;
    }
    revisions[path] = createHash("sha256").update(bytes).digest("hex");
  }
  let outDir;
  const packingPlugin = {
    name: "lossless-catalogue-geometry-packing",
    apply: "build",
    configResolved(config) { outDir = resolve(config.root, config.build.outDir); },
    writeBundle: { sequential: true, handler() {
      for (const [path, bytes] of packed) writeFileSync(resolve(outDir, path), bytes);
      console.log("Catalogue geometry: " + packed.size + " packed models, " +
        (originalBytes-packedBytes) + " bytes saved; original assets unchanged.");
    }},
  };
  return {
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
    packingPlugin,
    VitePWA({
      registerType: "autoUpdate",
      workbox: {
        // Parts metadata exceeded the old 4 MB cap in B114. Reserve
        // enough space for the growing catalogue while GLBs stay runtime-cached.
        maximumFileSizeToCacheInBytes: 8 * 1024 * 1024,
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
  };
});
