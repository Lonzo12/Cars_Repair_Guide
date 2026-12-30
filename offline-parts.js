import {
  corePartPaths,
  modelUrl,
  MODEL_CACHE,
  validateModelBytes,
} from "./model-assets.js";
import { partAssetPath } from "./vehicle-registry.js";

const absolute = (url) => new URL(url, location.href).href;
const supported = () => "caches" in window && "serviceWorker" in navigator;
const controlled = () => supported() && !!navigator.serviceWorker.controller;

// Workbox precache keys carry a revision query. Optional current versions
// must match exactly; ignoreSearch would falsely accept a stale revision.
async function available(vehicle, part, precaches, optionalCache) {
  const path = partAssetPath(vehicle.id, part.id),
    url = absolute(modelUrl(vehicle.id, part.id));
  const core = corePartPaths.has(path);
  if (core) {
    for (const cache of precaches) {
      const response = await cache.match(url, { ignoreSearch: true });
      if (response?.ok) return { part, url, core, ready: true };
    }
  }
  return { part, url, core, ready: !!(await optionalCache.match(url))?.ok };
}
export async function packStatus(vehicle) {
  if (!controlled())
    return {
      supported: supported(),
      controlled: false,
      total: vehicle.parts.length,
      ready: 0,
      optional: 0,
      entries: [],
    };
  const names = await caches.keys();
  const precaches = await Promise.all(
    names
      .filter((n) => n.startsWith("workbox-precache"))
      .map((n) => caches.open(n)),
  );
  const optionalCache = await caches.open(MODEL_CACHE);
  const entries = await Promise.all(
    vehicle.parts.map((p) => available(vehicle, p, precaches, optionalCache)),
  );
  return {
    supported: true,
    controlled: true,
    total: entries.length,
    ready: entries.filter((e) => e.ready).length,
    optional: entries.filter((e) => !e.core && e.ready).length,
    entries,
  };
}
export async function downloadPack(
  vehicle,
  { signal, onProgress = () => {} } = {},
) {
  const status = await packStatus(vehicle);
  if (!status.controlled)
    throw new Error("Дождитесь установки офлайн-режима и обновите страницу.");
  const store = await caches.open(MODEL_CACHE);
  let ready = status.ready;
  onProgress(ready, status.total);
  for (const entry of status.entries) {
    if (signal?.aborted)
      throw new DOMException("Download cancelled", "AbortError");
    if (entry.ready) continue;
    const response = await fetch(entry.url, { cache: "reload", signal });
    if (!response.ok)
      throw new Error("Не удалось загрузить " + entry.part.nameRu);
    const bytes = await response.clone().arrayBuffer();
    try {
      await validateModelBytes(bytes, entry.url);
    } catch (err) {
      await store.delete(entry.url);
      throw new Error(entry.part.nameRu + ": " + err.message);
    }
    if (signal?.aborted)
      throw new DOMException("Download cancelled", "AbortError");
    await store.put(entry.url, response);
    onProgress(++ready, status.total);
  }
  return packStatus(vehicle);
}
export async function clearOptionalPack(vehicle) {
  if (!controlled()) throw new Error("Офлайн-хранилище недоступно.");
  const store = await caches.open(MODEL_CACHE);
  // Delete every optional version belonging only to this registered vehicle;
  // don't touch the service worker precache or other vehicles' data.
  const optionalPaths = new Set(
    vehicle.parts
      .filter((p) => !corePartPaths.has(partAssetPath(vehicle.id, p.id)))
      .map((p) => new URL(absolute(modelUrl(vehicle.id, p.id))).pathname),
  );
  for (const request of await store.keys()) {
    if (optionalPaths.has(new URL(request.url).pathname))
      await store.delete(request);
  }
  return packStatus(vehicle);
}
