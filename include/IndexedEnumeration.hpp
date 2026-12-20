#pragma once
namespace chunkbase_ui::indexed {
inline constexpr int maxCount = 0x7fffffff;
constexpr int baseCount(int count) noexcept { return count < 0 ? 0 : count; }
constexpr int withExtra(int count) noexcept {
    const int n = baseCount(count);
    return n < maxCount ? n + 1 : n;
}
constexpr bool isExtra(int count, int index) noexcept {
    const int n = baseCount(count);
    return n < maxCount && index == n;
}
}
