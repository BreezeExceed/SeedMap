#pragma once

#include <jni.h>

namespace chunkbase_ui::chrome {

bool initialize(JNIEnv* env) noexcept;
void poll(JNIEnv* env) noexcept;

} // namespace chunkbase_ui::chrome
