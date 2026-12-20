#include "CoreTypes.hpp"

extern "C" __attribute__((visibility("hidden")))
void* memcpy(void* destination, const void* source, chunkbase_ui::usize count) noexcept {
    auto* out = static_cast<chunkbase_ui::u8*>(destination);
    const auto* in = static_cast<const chunkbase_ui::u8*>(source);
    for (chunkbase_ui::usize index = 0; index < count; ++index) {
        out[index] = in[index];
    }
    return destination;
}
