# GitHub Actions build

1. Put the exact, verified ARM64 dependency files in this folder:
   - `deps/libpreloader.so` (LeviLauncher Android 1.7.8)
   - `deps/libminecraftpe.so` (Minecraft Bedrock 1.26.71.1)
2. The workflow uses Git LFS for these large `.so` files. Install Git LFS locally, then track/add them:
   ```sh
   git lfs install
   mkdir -p deps
   git add .gitattributes
   git add deps/libpreloader.so deps/libminecraftpe.so
   ```
3. Commit and push to `main` or `master`, or run **Actions → Build MCSeedMapUI (ARM64) → Run workflow**.
4. When successful, open the workflow run and download the `MCSeedMapUI-1.5.8-ARM64` artifact.

The build intentionally fails if either dependency is missing or its fingerprint does not match
`compatibility/target.json`. Do not substitute libraries from another game or launcher version.
The Minecraft library is large; Git LFS storage and bandwidth limits may apply.
