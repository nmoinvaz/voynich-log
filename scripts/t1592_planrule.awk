# T378's rule on one counts_*.csv, the plan's conventions, over every plant seed
BEGIN { FS = "," }
$1 == "latin" && $3 != "*" && !top { top = $6 }
$1 == "A+B" && $3 == "k/t" { r = $5; z = $6 }
$1 == "planted" && $3 == "V/u" { p[$2] = $5 }
END {
    zbar = top + 2 < 5 ? 5 : top + 2
    for (s in p) { n++; if (z >= zbar && r >= .5 * p[s]) c++ }
    printf "%s plan reading: z bar %.2f, k/t z %.2f, k/t candidate in %d/%d seeds\n", FILENAME, zbar, z, c, n
}
