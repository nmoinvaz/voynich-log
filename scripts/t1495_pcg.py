"""numpy's default_rng(seed).integers(high, size=count) in the standard library."""
M32, M64, M128 = (1 << 32) - 1, (1 << 64) - 1, (1 << 128) - 1
MULT = 0x2360ED051FC65DA44385DF649FCCF645


def seed_words(seed, count=8):
    const = 0x43B0D7E5

    def hashmix(value):
        nonlocal const
        value ^= const
        const = const * 0x931E8875 & M32
        value = value * const & M32
        return value ^ value >> 16

    def mix(x, y):
        value = (0xCA01F9DD * x - 0x4973F715 * y) & M32
        return value ^ value >> 16

    pool = [hashmix(v) for v in (seed, 0, 0, 0)]
    for src in range(4):
        for dst in range(4):
            if src != dst:
                pool[dst] = mix(pool[dst], hashmix(pool[src]))
    const, out = 0x8B51F9DD, []
    for i in range(count):
        value = pool[i % 4] ^ const
        const = const * 0x58F38DED & M32
        value = value * const & M32
        out.append(value ^ value >> 16)
    return out


def words32(seed):
    w = seed_words(seed)
    v = [w[i] | w[i + 1] << 32 for i in range(0, 8, 2)]
    inc = ((v[2] << 64 | v[3]) << 1 | 1) & M128
    state = (inc + (v[0] << 64 | v[1])) & M128
    state = (state * MULT + inc) & M128
    while True:
        state = (state * MULT + inc) & M128
        rot = state >> 122
        x = (state >> 64) ^ (state & M64)
        x = (x >> rot | x << (64 - rot)) & M64
        yield x & M32
        yield x >> 32


def integers(seed, high, count):
    if high == 1:
        return [0] * count
    stream, out = words32(seed), []
    threshold = (M32 - (high - 1)) % high
    for _ in range(count):
        m = next(stream) * high
        while (m & M32) < threshold:
            m = next(stream) * high
        out.append(m >> 32)
    return out
