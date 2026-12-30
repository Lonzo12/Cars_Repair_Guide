import { defineConfig } from "vite";
import { VitePWA } from "vite-plugin-pwa";
export default defineConfig({
  plugins: [
    VitePWA({
      registerType: "autoUpdate",
      workbox: {
        maximumFileSizeToCacheInBytes: 4000000,
        globPatterns: ["**/*.{js,css,html,woff2,webp,png,glb}"],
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
