#pragma once

#include <jni.h>

namespace chunkbase_ui::adblock {

enum class Target {
    Chunkbase,
    Website,
};

bool installClient(JNIEnv* env, jobject activity, jobject webView, Target target) noexcept;
void releaseClient(JNIEnv* env, Target target) noexcept;
bool initialize(JNIEnv* env, Target target) noexcept;
void poll(JNIEnv* env) noexcept;

} // namespace chunkbase_ui::adblock
