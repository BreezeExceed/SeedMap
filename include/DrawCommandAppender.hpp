#pragma once

#include <jni.h>

namespace chunkbase_ui::draw {

jobjectArray appendFrame(JNIEnv* env, jobjectArray original) noexcept;

} // namespace chunkbase_ui::draw
