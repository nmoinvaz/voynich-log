#!/bin/sh
# Build glibc 2.39's log2 (fused multiply-add path) into DIR/libglog2.dylib.
D=${1:?usage: t1100_glog2_build.sh DIR}
mkdir -p "$D/glibc" "$D/shim" && cd "$D" || exit 1
for f in e_log2.c e_log2_data.c math_config.h; do
    curl -sfSL -o glibc/$f https://raw.githubusercontent.com/bminor/glibc/glibc-2.39/sysdeps/ieee754/dbl-64/$f || exit 1
done
for h in math-svid-compat.h libm-alias-finite.h libm-alias-double.h math_private.h nan-high-order-bit.h; do : > shim/$h; done
cat > shim/shim.h <<'H'
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#define attribute_hidden
#define __glibc_likely(x) (x)
#define __glibc_unlikely(x) (x)
#define HIGH_ORDER_BIT_IS_SET_FOR_SNAN 0
H
cat > shim/stubs.c <<'C'
#include <math.h>
#include <stdint.h>
double shim_divzero(uint32_t s) { return s ? -INFINITY : INFINITY; }
double shim_invalid(double x) { return (x - x) / (x - x); }
C
clang -std=gnu11 -O2 -ffp-contract=fast -shared -include shim/shim.h -I shim -I glibc -D__log2=glibc_log2 \
    -D__math_divzero=shim_divzero -D__math_invalid=shim_invalid -Wl,-undefined,dynamic_lookup \
    -o libglog2.dylib glibc/e_log2.c glibc/e_log2_data.c shim/stubs.c && shasum -a 256 glibc/*
