import {
  DEFAULT_VEHICLE_ID,
  vehicleRegistry,
  partAssetPath,
} from "./vehicle-registry.js";
import { guides } from "./guides.js";
import { getStepScene } from "./service-scenes.js";

// Guide-critical assets remain in the service worker's versioned precache.
// Adding a catalogue-only mesh or another vehicle doesn't silently enlarge it.
export const corePartPaths = new Set();
for (const guide of guides) {
  for (let step = 0; step < guide[6].length; step++) {
    for (const id of getStepScene(guide[0], step)?.ids || []) {
      const path = partAssetPath(DEFAULT_VEHICLE_ID, id);
      if (!path) throw new Error("Guide references unknown 3D part " + id);
      corePartPaths.add(path);
    }
  }
}
export const listedPartPaths = new Set(
  Object.values(vehicleRegistry).flatMap((v) =>
    v.parts.map((p) => partAssetPath(v.id, p.id)),
  ),
);
export const MODEL_CACHE = "vehicle-parts-v1";

export function modelUrl(
  vehicleId,
  partId,
  base = import.meta.env?.BASE_URL || "/",
) {
  const path = partAssetPath(vehicleId, partId);
  if (!path) throw new Error("Unknown 3D part");
  // Future on-demand assets use content-versioned URLs, so a cached older
  // revision can't be presented as the newly published model offline.
  const versions =
    typeof __PART_VERSIONS__ === "undefined" ? {} : __PART_VERSIONS__;
  const version = corePartPaths.has(path) ? null : versions[path];
  return base + path + (version ? "?v=" + encodeURIComponent(version) : "");
}

// GLB binary sanity and content version checks for independently loaded
// optional catalogue models, including explicitly downloaded packs.
export async function validateModelBytes(bytes, url) {
  if (bytes.byteLength < 12) throw new Error("Некорректная 3D-модель");
  const header = new DataView(bytes);
  if (
    header.getUint32(0, true) !== 0x46546c67 ||
    header.getUint32(4, true) !== 2 ||
    header.getUint32(8, true) !== bytes.byteLength
  )
    throw new Error("Некорректный GLB");
  const expected = new URL(url, location.href).searchParams.get("v");
  if (expected) {
    const digest = await crypto.subtle.digest("SHA-256", bytes);
    const actual = Array.from(new Uint8Array(digest), (b) =>
      b.toString(16).padStart(2, "0"),
    ).join("");
    if (actual !== expected)
      throw new Error("Версия 3D-модели не совпала с реестром");
  }
}
