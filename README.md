# MCSeedMapUI 1.5.8

Native MCSeedMap Bedrock seed-map browser and independent configurable website overlays for Minecraft Bedrock. Author: TheRealBatu.

## Compatibility

- Primary game target: Minecraft Bedrock **1.26.71.1**.
- Primary launcher target: **LeviLauncher Android 1.7.8** (supplied dependency binary).
- Exact manifest selector: `["1.26.7*"]`.
- Native binary: ARM64-v8a, NDK r28c, API 28.
- The mod hooks launcher functions, not fixed game addresses. Named symbols and masked source-embedded AArch64 signatures accommodate matching ABI revisions without hardcoded runtime offsets. All twelve hardcoded masked patterns match exactly once in the supplied executable. The new indexed module count and info hooks complement the retained bulk list, so the launcher can discover the button during startup.
- The manifest intentionally permits the 1.26.7x family only. Earlier and later builds in that family require a compatible launcher bridge. Releases outside that filter are not declared supported by the manifest.

## Floating-button repair

LeviLauncher 1.7.8 startup enumerates modules by count/index, not through the bulk Mod Menu list. The repaired bridge publishes both enumeration routes. The UI thread also checks for the existing launcher-owned button periodically and asks the launcher to restore it if lost, without creating duplicate overlays. Exact original normal/pressed PNGs are embedded as fallbacks, while the existing packaged assets remain unchanged.

## Features

- Built-in MCSeedMap Bedrock browser at `https://mcseedmap.net/Bedrock`. The page is hosted by mcseedmap.net; this project embeds it in Android WebView and does not copy its source code or assets.
- Original chest-in-minecart floating button with its original assets and native overlay styling.
- Independent website window (Google by default) with configurable Website URL and a dynamically named open/hide action.
- Independent F8 and F9 shortcuts; editable in Mod Menu, repeat suppression, duplicate shortcut prevention, and unbinding by setting the key to 0.
- Responsive window layout, automatic display resizing and original ad filtering in both web windows.
- Persistent configuration and automatic reload when the configured website changes.
- No resource pack, behavior pack, or Script API is required.

## Installation and use

Import the `.levipack` through the launcher's native mod manager, enable ChunkBaseUI and launch Minecraft. Replace the old release rather than installing both. Keep a backup of your existing config if you want to restore your previous settings.

Press the chest-in-minecart button or F8 to toggle the MCSeedMap Bedrock map. Enter the correct world seed on the Bedrock map page; the mod does not automatically extract seeds. Press F9 or use the Mod Menu website action to toggle the separate website window. Edit Website URL and each keyboard binding in Mod Menu > ChunkBaseUI.

Internet access is needed to retrieve website content.

## Rebuild

Provide the supplied NDK r28c, 1.7.8 preloader and 1.26.71.1 game binary:

```sh
NDK_ROOT=/path/to/android-ndk-r28c \
PRELOADER_SO=/path/to/libpreloader.so \
MINECRAFT_SO=/path/to/libminecraftpe.so \
bash scripts/build-arm64.sh
```

The script verifies the exact supplied game and preloader fingerprints, then builds with CMake/Ninja if available, otherwise it invokes the NDK compiler directly. The deterministic ZIP packager uses compression level 9. It verifies the exact entry library, manifest, preserved resources and configuration. Output: `build-arm64/ChunkBaseUI_1.5.8.levipack` and `build-arm64/libchunkbase_ui.so`.

The native link now resolves its required imports explicitly through libpreloader.so and liblog.so, rejects unresolved symbols, and retains the no-outline-atomics compiler option. The compatibility report records the supplied library identities and matching symbols.

## Evidence scope

The supplied target libraries were verified by SHA-256, Build ID, ELF architecture, source signature masks, symbol identities, and direct-branch destinations. The built ELF and native package passed the offline import, file, feature-source and asset audits. This does not establish in-game behavior on every launcher or game release. Compatibility depends on the actual launcher Java surface and native bridge remaining compatible; incompatible native hook targets are rejected rather than patched.
