#pragma once

#include "CoreTypes.hpp"
#include <jni.h>

namespace chunkbase_ui::settings {

bool load(JNIEnv* env) noexcept;
bool save(JNIEnv* env) noexcept;
void resetLoadedState() noexcept;
bool setWebsiteUrl(const char* value) noexcept;
bool setToggleKeyCode(int keyCode) noexcept;
bool setWebsiteToggleKeyCode(int keyCode) noexcept;
bool deriveWebsiteActionName(
    const char* url,
    char* output,
    usize capacity) noexcept;

} // namespace chunkbase_ui::settings
