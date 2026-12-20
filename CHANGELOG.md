# 1.5.8

- Fixed the missing floating button by exposing ChunkBaseUI to the indexed module count/info enumeration used by LeviLauncher 1.7.8 startup.
- Added two independently verified loose ARM64 wildcard signatures (12 total), including a third direct-branch validation.
- Restore a missing launcher-owned floating button after overlay recreation, without creating duplicates.
- Preserve exact original pressed/unpressed art with embedded fallback PNG bytes and a readable fallback label.
- Preserve all website, map, Mod Menu, keyboard, configuration and ad-filtering features.

# 1.5.7

- Retargeted Minecraft Bedrock 1.26.71.1 and LeviLauncher 1.7.8.
- Exact manifest filter: `["1.26.7*"]`.
- Verified all ten launcher bridge symbols and two branch destinations against the supplied 1.7.8 binary; widened source signatures and removed the rigid function-size equality requirement for named direct hooks.
- Preserved the map, original button artwork, independent browser, URL and keybind configuration, responsive behavior and ad filtering.
- Require all ten hooks, clean up any failed partial hook registration, and use direct B-only branch decoding with defined signed arithmetic.
- Explicit native import resolution, 16K segment alignment, retained inline atomic compilation, deterministic compression-level-9 packaging.
- Added direct NDK build path alongside CMake and verified package/ELF/assets offline.
- The exact game and loader binaries were checked; runtime behavior is conditional on a compatible launcher bridge.

## 1.5.6 (2026-10-29)
- Updated compatibility target to Minecraft Bedrock Android **1.26.60.4** (verified ELF SHA256, size and Build ID) using the supplied 1.26.60.4 binary.
- Built using the supplied launcher dependency preloader; its SHA256 is identical to the previously validated 1.5.27 preloader despite the bundle being labeled 1.6.0.
- Preserved the 10 unique hardcoded wildcard ARM64 hook patterns, F8 toggle ChunkBase, F9 toggle Google, Mod Menu controls, WebViews, ad blocking, floating button, configurable URL, responsive sizing, and anti-repeated key events.
- Retained Android `-mno-outline-atomics` loader workaround and all original `minecraft_versions` patterns.
- Added target-game identity verification to release build scripts. On-device smoke testing not performed.

## 1.5.5 (2026-10-16)

- Added separate native Mod Menu Keybind for Open / Hide Google (website WebView); F9 (Android 139) default.
- Preserved ChunkBase F8 key, with independent debouncing, UI-thread dispatch, persisted configuration and duplicate-key rejection.
- Preserved v1.5.4 ARM64 no-outline-atomics loader fix, v1.5.27 10 unique wildcard signatures and Minecraft version selectors.

# Changelog

## 1.5.4 (2026-10-16)
- Fixed Android dlopen failure: removed unsafe `__aarch64_swp4_acq_rel` and `__aarch64_swp1_acq_rel` runtime dependencies by disabling outlined ARM64 atomics in the native compiler.
- Added an ELF undefined-symbol audit to prevent shipping this loader error again.
- Kept the F8 configurable keybind, 1.26 Minecraft selectors, and LeviLauncher 1.5.27 targeting.


## 1.5.4 (2026-10-16)

- Added `toggle_keybind` under ChunkBaseUI Mod Menu as native `ConfigType::Keybind` (type 5); defaults to F8.
- Added keyboard JNI hook with down/up handling, repeat suppression, main-thread WebView updates, and persistence.
- Rebased all required hardcoded wildcard signatures onto supplied LeviLauncher 1.5.27 preloader; verified each matches exactly once; enforce match before any hook.
- Updated Minecraft 1.26.52.3 target compatibility and manifest `["1.26.*","1.26.5*"]`.
- Preserved old ChunkBase HUD button, independent Website URL, adblock and responsive layout.

## 1.5.2

- Original implementation supplied by user. Previous 1.5.18 launcher / 1.26.45.1 game signatures are no longer used.
