#include "FloatingButtonController.hpp"

#include "JniHelpers.hpp"
#include "RuntimeState.hpp"

namespace chunkbase_ui::floating_button {
namespace {
constexpr const char* kManagerClass =
    "org/levimc/launcher/core/mods/inbuilt/overlay/InbuiltOverlayManager";
constexpr const char* kManagerType =
    "()Lorg/levimc/launcher/core/mods/inbuilt/overlay/InbuiltOverlayManager;";
constexpr unsigned kPollInterval = 30;
unsigned pollFrames = 0; // Accessed only on the launcher UI thread.

class LocalFrame {
public:
    explicit LocalFrame(JNIEnv* env) noexcept : env_(env) {
        active_ = env_ && env_->PushLocalFrame(24) == 0;
        if (!active_) (void)jni::clearException(env_);
    }
    ~LocalFrame() { if (active_) (void)env_->PopLocalFrame(nullptr); }
    LocalFrame(const LocalFrame&) = delete;
    LocalFrame& operator=(const LocalFrame&) = delete;
    explicit operator bool() const noexcept { return active_; }
private:
    JNIEnv* env_;
    bool active_{};
};

jobject managerInstance(JNIEnv* env, jclass& managerClass) noexcept {
    managerClass = env->FindClass(kManagerClass);
    if (jni::clearException(env) || !managerClass) return nullptr;
    const auto get = env->GetStaticMethodID(managerClass, "getInstance", kManagerType);
    if (jni::clearException(env) || !get) return nullptr;
    jobject manager = env->CallStaticObjectMethod(managerClass, get);
    return jni::clearException(env) ? nullptr : manager;
}

bool runtimeActive(JNIEnv* env, jclass cls, jobject manager) noexcept {
    // Verified on the 1.7.8 Java surface; the method is optional on earlier
    // launcher revisions. Avoid resurrecting overlays when the HUD is disposed.
    const auto method = env->GetMethodID(cls, "isRuntimeEnabled", "()Z");
    if (jni::clearException(env) || !method) return true;
    const bool enabled = env->CallBooleanMethod(manager, method) == JNI_TRUE;
    return !jni::clearException(env) && enabled;
}

bool requestVisibility(JNIEnv* env, jclass cls, jobject manager, bool enabled) noexcept {
    const auto method = env->GetMethodID(cls, "handleExternalModuleToggle", "(Ljava/lang/String;Z)V");
    if (jni::clearException(env) || !method) return false;
    jstring moduleId = jni::makeString(env, kModuleId);
    if (jni::clearException(env) || !moduleId) return false;
    env->CallVoidMethod(manager, method, moduleId, enabled ? JNI_TRUE : JNI_FALSE);
    return !jni::clearException(env);
}

jobject readOverlay(JNIEnv* env, jobject map, jmethodID get, jstring id) noexcept {
    jobject overlay = env->CallObjectMethod(map, get, id);
    return jni::clearException(env) ? nullptr : overlay;
}

void fixPadding(JNIEnv* env, jobject overlay) noexcept {
    jclass overlayClass = env->GetObjectClass(overlay);
    if (jni::clearException(env) || !overlayClass) return;
    // JNI GetFieldID searches superclasses as well.
    const auto field = env->GetFieldID(overlayClass, "overlayView", "Landroid/view/View;");
    if (jni::clearException(env) || !field) return;
    jobject view = env->GetObjectField(overlay, field);
    if (jni::clearException(env) || !view) return;
    jclass cls = env->FindClass("android/view/View");
    if (jni::clearException(env) || !cls) return;
    const auto set = env->GetMethodID(cls, "setPadding", "(IIII)V");
    if (jni::clearException(env) || !set) return;
    env->CallVoidMethod(view, set, jint(0), jint(0), jint(0), jint(0));
    gState.buttonPaddingFixed = !jni::clearException(env);
}
} // namespace

bool ensure(JNIEnv* env) noexcept {
    if (!env || !gState.moduleEnabled || !jni::isMainThread(env)) return false;
    LocalFrame frame(env);
    if (!frame) return false;
    jclass managerClass = nullptr;
    jobject manager = managerInstance(env, managerClass);
    if (!manager || !runtimeActive(env, managerClass, manager)) return false;
    const auto mapField = env->GetFieldID(managerClass, "externalButtonOverlayMap", "Ljava/util/Map;");
    if (jni::clearException(env) || !mapField) return false;
    jobject map = env->GetObjectField(manager, mapField);
    if (jni::clearException(env) || !map) return false;
    jclass mapClass = env->FindClass("java/util/Map");
    if (jni::clearException(env) || !mapClass) return false;
    const auto get = env->GetMethodID(mapClass, "get", "(Ljava/lang/Object;)Ljava/lang/Object;");
    if (jni::clearException(env) || !get) return false;
    jstring buttonId = jni::makeString(env, kFloatingButtonId);
    if (jni::clearException(env) || !buttonId) return false;

    jobject overlay = readOverlay(env, map, get, buttonId);
    if (!overlay) {
        gState.buttonPaddingFixed = false;
        // The launcher creates its own real ExternalButtonOverlay using our
        // count/info/icon/event bridge. Its map guards against duplicates.
        if (!requestVisibility(env, managerClass, manager, true)) return false;
        overlay = readOverlay(env, map, get, buttonId);
        if (!overlay) return false;
    }
    fixPadding(env, overlay);
    return true;
}

void poll(JNIEnv* env) noexcept {
    if (!gState.moduleEnabled || !env || !jni::isMainThread(env)) return;
    // Re-check even when padding was previously fixed: the manager may have
    // recreated its overlay while entering a world, resuming, or resizing.
    if (pollFrames != 0) {
        --pollFrames;
        return;
    }
    pollFrames = kPollInterval - 1;
    (void)ensure(env);
}

bool updateGeometry(JNIEnv* env) noexcept { return ensure(env); }

bool destroy(JNIEnv* env) noexcept {
    if (!env || !jni::isMainThread(env)) return true;
    gState.buttonPaddingFixed = false;
    pollFrames = 0;
    LocalFrame frame(env);
    if (!frame) return false;
    jclass cls = nullptr;
    jobject manager = managerInstance(env, cls);
    if (!manager) return true; // Activity already disposed.
    (void)requestVisibility(env, cls, manager, false);
    return true;
}
} // namespace chunkbase_ui::floating_button
