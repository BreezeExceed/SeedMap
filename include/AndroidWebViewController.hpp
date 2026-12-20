#pragma once

#include <jni.h>

namespace chunkbase_ui::webview {

bool show(JNIEnv* env) noexcept;
bool hide(JNIEnv* env) noexcept;
bool destroy(JNIEnv* env) noexcept;
bool updateGeometry(JNIEnv* env) noexcept;
void pollResolution(JNIEnv* env) noexcept;
bool isAlive() noexcept;
bool isVisible() noexcept;

} // namespace chunkbase_ui::webview
