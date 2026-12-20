#pragma once

#include <jni.h>

namespace chunkbase_ui::website_chrome {

bool initialize(JNIEnv* env) noexcept;
void poll(JNIEnv* env) noexcept;

} // namespace chunkbase_ui::website_chrome
