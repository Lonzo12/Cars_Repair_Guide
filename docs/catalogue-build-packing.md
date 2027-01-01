# Lossless catalogue build packing

The source models are kept byte-for-byte in `public/parts` for authoring and geometry validators. The deployed static archive reached the hosting provider's 256 MiB expanded limit after the rear closure batch, so large non-core assets are packed in the Vite build only.

The build keeps core guide-critical paths and the original engine file unchanged. For optional catalogue GLBs of at least 32 KiB (B116; previously 128 KiB), it compresses eligible buffer views with EXT_meshopt_compression. Positions, normals, indices, and all other compressed bytes are decoded and compared exactly before each replacement; no quantization, mesh simplification, changed triangle positions, or geometry omission. Index sequences are preserved, not merely equivalent triangles. Unsupported formats or non-beneficial compression remain unchanged. Both catalogue and service viewers use the standard Three.js Meshopt decoder. The runtime cache revision hashes identify the exact served bytes, and guide-critical precaching remains unchanged.

On this build: 539 compressed geometry files, 10,296 buffer views independently verified, 51,559,388 bytes saved; original source geometry remains intact. All 2,546 catalogue models remain available.

`npm run build` followed by `node test-packed-geometry.mjs` checks every built asset and all compressed buffer views against source. `node test-offline-pack.mjs` checks versioned downloads and a future optional model in an isolated fixture build.
