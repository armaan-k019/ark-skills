#!/usr/bin/env python3
"""Could this difference be luck? Compares two columns of a CSV, one row per run.

  compare.py results.csv --a baseline --b new [--paired] [--worth 0.02]

--paired  row i of both columns is the same seed, input, or fold.
--worth   the smallest difference that would matter. Also says how many runs
          it takes to see one that size (80% of the time, at the 5% level).

Prints the mean difference (b minus a), a 95% bootstrap interval, and a
permutation p value. Same answer every time. Standard library only.
"""
import argparse
import csv
import itertools
import math
import random
import statistics as st
import sys

DRAWS = 10_000


def read(path, a, b, paired):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or a not in rows[0] or b not in rows[0]:
        sys.exit(f"{path} needs rows and columns named {a!r} and {b!r}")
    out = ([], [])
    for n, row in enumerate(rows, 2):
        cells = [(row[c] or "").strip() for c in (a, b)]
        if paired and "" in cells and any(cells):
            sys.exit(f"line {n}: a pair with one side missing. A failed run is a result, so decide how to count it")
        for col, cell in zip(out, cells):
            if cell:
                try:
                    value = float(cell)
                except ValueError:
                    value = math.nan
                if not math.isfinite(value):
                    sys.exit(f"line {n}: {cell!r} is not a number")
                col.append(value)
    if min(map(len, out)) < 2:
        sys.exit("needs at least 2 runs of each")
    return out


def interval(a, b, paired, rng):
    if paired:
        d = [y - x for x, y in zip(a, b)]
        draws = sorted(st.fmean(rng.choices(d, k=len(d))) for _ in range(DRAWS))
    else:
        draws = sorted(st.fmean(rng.choices(b, k=len(b))) - st.fmean(rng.choices(a, k=len(a))) for _ in range(DRAWS))
    return draws[int(DRAWS * 0.025)], draws[int(DRAWS * 0.975) - 1]


def p_value(a, b, paired, rng):
    """How often shuffled labels give a difference this big. Returns (p, smallest p possible)."""
    seen = abs(st.fmean(b) - st.fmean(a))
    near = seen - 1e-12 * max(1, seen)
    if paired:
        d = [y - x for x, y in zip(a, b)]
        total = 2 ** len(d)
        stat = lambda signs: abs(sum(s * x for s, x in zip(signs, d)) / len(d))
        every = (stat(s) for s in itertools.product((1, -1), repeat=len(d)))
        one = lambda: stat(rng.choices((1, -1), k=len(d)))
    else:
        both, n = a + b, len(a)
        whole, total = math.fsum(both), math.comb(len(both), n)
        stat = lambda part: abs((whole - math.fsum(part)) / len(b) - math.fsum(part) / n)
        every = (stat(c) for c in itertools.combinations(both, n))
        one = lambda: stat(rng.sample(both, n))
    floor = (1 if not paired and len(a) != len(b) else 2) / total
    if total <= 20_000:
        return sum(s >= near for s in every) / total, floor
    return (sum(one() >= near for _ in range(DRAWS)) + 1) / (DRAWS + 1), floor


def needed(a, b, paired, worth):
    var = st.variance([y - x for x, y in zip(a, b)]) if paired else st.variance(a) + st.variance(b)
    # With fewer, the permutation p value cannot reach 0.05.
    return max(6 if paired else 4, math.ceil((1.96 + 0.84) ** 2 * var / worth ** 2))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--a", required=True, help="baseline column")
    ap.add_argument("--b", required=True, help="new column")
    ap.add_argument("--paired", action="store_true")
    ap.add_argument("--worth", type=float)
    o = ap.parse_args()
    if o.worth is not None and not o.worth > 0:
        sys.exit("--worth must be above 0")
    a, b = read(o.csv, o.a, o.b, o.paired)
    rng = random.Random(0)
    low, high = interval(a, b, o.paired, rng)
    p, floor = p_value(a, b, o.paired, rng)

    for name, x in ((o.a, a), (o.b, b)):
        print(f"{name}: n={len(x)}, mean {st.fmean(x):.4g}, sd {st.stdev(x):.2g}")
    print(f"difference: {st.fmean(b) - st.fmean(a):+.4g}, 95% interval {low:+.4g} to {high:+.4g}, p={p:.2g}")
    if o.paired:
        print(f"pairs: {o.b} higher in {sum(y > x for x, y in zip(a, b))}, lower in {sum(y < x for x, y in zip(a, b))}, of {len(a)}")
    if floor > 0.05:
        print(f"too few runs: p cannot go below {floor:.2g} here, whatever the data says")
    if min(len(a), len(b)) < 10:
        print("under 10 runs: the real interval is wider than this one")
    print("the interval includes 0: no difference shown, which is not the same as no difference" if low <= 0 <= high
          else "the interval leaves out 0")
    if o.worth:
        if max(abs(low), abs(high)) < o.worth:
            print(f"any difference is smaller than {o.worth:g}")
        elif low < o.worth and high > -o.worth:
            print(f"not settled whether it is as big as {o.worth:g}")
        else:
            print(f"at least {o.worth:g}, going by the interval")
        print(f"runs to plan for {o.worth:g}: about {needed(a, b, o.paired, o.worth)} {'pairs' if o.paired else 'of each'}, new ones, going by this spread")


if __name__ == "__main__":
    main()
