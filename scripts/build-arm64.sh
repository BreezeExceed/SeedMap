#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
: "${NDK_ROOT:?Set NDK_ROOT=/path/to/android-ndk-r28c}"
: "${PRELOADER_SO:?Set PRELOADER_SO=/path/to/verified/libpreloader.so}"
: "${MINECRAFT_SO:?Set MINECRAFT_SO=/path/to/1.26.71.1/libminecraftpe.so}"
[[ -f "$MINECRAFT_SO" ]] || { echo "Missing game library: $MINECRAFT_SO" >&2; exit 1; }
python3 "$ROOT/scripts/verify-minecraft.py" "$MINECRAFT_SO"
[[ -f "$PRELOADER_SO" ]] || { echo "Missing preloader: $PRELOADER_SO" >&2; exit 1; }
[[ -x "$NDK_ROOT/toolchains/llvm/prebuilt/linux-x86_64/bin/clang++" ]] || { echo "Missing runnable NDK clang++" >&2; exit 1; }
python3 "$ROOT/scripts/verify-target-abi.py" "$PRELOADER_SO"
if command -v cmake >/dev/null && command -v ninja >/dev/null; then
cmake -S "$ROOT" -B "$ROOT/build-arm64" -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_CXX_COMPILER="$NDK_ROOT/toolchains/llvm/prebuilt/linux-x86_64/bin/clang++" \
  -DPRELOADER_SO="$PRELOADER_SO"
cmake --build "$ROOT/build-arm64" --target levi_package -j 4
else
    python3 "$ROOT/scripts/build-direct.py"
fi
python3 "$ROOT/scripts/verify-package.py" "$ROOT/build-arm64/ChunkBaseUI_1.5.8.levipack"
python3 "$ROOT/scripts/static-qa.py" "$ROOT/build-arm64/libchunkbase_ui.so"
echo "ChunkBaseUI 1.5.8 ARM64 native package verified."
