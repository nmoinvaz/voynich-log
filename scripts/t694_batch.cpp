// Replay Python's shuffle draws on forty control columns with shared word widths.
#include <algorithm>
#include <cstdint>
#include <vector>

extern "C" int counts(const uint8_t *letters, const int *upper, const int *lower,
                      const int *bounds, int groups, const uint32_t *draws,
                      int capacity, int repeats, int *result) {
    constexpr int columns = 40;
    int used = 0;
    std::vector<int> shuffled(bounds[groups]);
    for (int trial = 0; trial < repeats; ++trial) {
        int sums[columns] = {};
        std::copy_n(lower, bounds[groups], shuffled.begin());
        for (int g = 0; g < groups; ++g) {
            const int start = bounds[g];
            for (int size = bounds[g+1] - start; size > 1; --size) {
                unsigned j;
                do {
                    if (used == capacity) return -1;
                    j = draws[used++] >> __builtin_clz(static_cast<unsigned>(size));
                } while (j >= static_cast<unsigned>(size));
                std::swap(shuffled[start + size - 1], shuffled[start + j]);
            }
        }
        for (int i = 0; i < bounds[groups]; ++i) {
            const auto *a = letters + columns * upper[i];
            const auto *b = letters + columns * shuffled[i];
            for (int c = 0; c < columns; ++c) sums[c] += a[c] == b[c];
        }
        std::copy_n(sums, columns, result + columns * trial);
    }
    return used;
}
