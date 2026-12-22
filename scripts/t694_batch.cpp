// Replay Python's shuffle draws on forty control columns with shared word widths.
#include <algorithm>
#include <cstdint>
#include <vector>

extern "C" int counts(const uint8_t *letters, const int *upper, const int *lower,
                      const int *bounds, int groups, const uint32_t *draws,
                      int capacity, int repeats, int *result, uint16_t *freq) {
    constexpr int columns = 40;
    int used = 0;
    std::vector<int> shuffled(bounds[groups]);
    std::vector<int> position;
    if (freq) {
        position.resize(*std::max_element(lower, lower + bounds[groups]) + 1);
        for (int i = 0; i < bounds[groups]; ++i) position[lower[i]] = i;
    }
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
        if (freq) {
            auto *cell = freq;
            for (int g = 0; g < groups; ++g) {
                int width = bounds[g+1] - bounds[g];
                for (int i = bounds[g]; i < bounds[g+1]; ++i) {
                    ++cell[position[shuffled[i]] - bounds[g]];
                    cell += width;
                }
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

// Each block is a square table of upper and lower slot assignment counts.
extern "C" void totals(const uint8_t *letters, const int *upper, const int *lower,
                       const int *bounds, int groups, const uint16_t *freq, int64_t *result) {
    constexpr int columns = 20;
    for (int g = 0; g < groups; ++g) {
        for (int i = bounds[g]; i < bounds[g+1]; ++i) {
            const auto *a = letters + columns * upper[i];
            for (int j = bounds[g]; j < bounds[g+1]; ++j) {
                const auto *b = letters + columns * lower[j];
                int weight = *freq++;
                for (int c = 0; c < columns; ++c) result[c] += a[c] == b[c] ? weight : 0;
            }
        }
    }
}
