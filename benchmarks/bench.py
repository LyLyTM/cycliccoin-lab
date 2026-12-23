"""Benchmarks for cycliccoin-lab: 8 tables, standard library only.

Run: python3 -m benchmarks.bench
"""

import time
from decimal import Decimal, getcontext
from fractions import Fraction
from itertools import combinations, product

from cycliccoin.core import (
    GOLDEN_CYCLE_P,
    GOLDEN_WORDS,
    automaton_moments,
    automaton_pgf,
    count_3cycles,
    mean_wait,
    penney_exact,
    pgf_value,
    profile,
    profile_census,
    race_exact,
    race_margin_decimal,
    race_margin_float,
    representatives,
    show,
    tournament,
    var_wait,
)


def table1_census():
    print("== 1. Profile census: distinct profiles by word length ==")
    print(" n   words  profiles  max group  one-proper-border profiles")
    for n in range(1, 17):
        groups = profile_census(n)
        one_border = sum(1 for prof in groups if len(prof) == 2)
        print(
            f"{n:2d}  {2**n:6d}  {len(groups):8d}  "
            f"{max(len(v) for v in groups.values()):9d}  {one_border:8d}"
        )


def table2_formulas():
    print("\n== 2. Profile formulas vs automaton oracle (exact Fraction) ==")
    for p in (Fraction(1, 3), Fraction(2, 5)):
        bad = 0
        total = 0
        for w in product((0, 1), repeat=7):
            mean, second = automaton_moments(w, p)
            total += 1
            if mean_wait(w, p) != mean or var_wait(w, p) != second - mean * mean:
                bad += 1
        print(f"p={p}: mean/var mismatches {bad}/{total} words (n=7)")
    p = Fraction(1, 3)
    for z in (Fraction(1, 2), Fraction(9, 10)):
        bad = sum(
            1
            for w in product((0, 1), repeat=6)
            if pgf_value(w, p, z) != automaton_pgf(w, p, z)
        )
        print(f"p={p}, z={z}: pgf mismatches {bad}/64 words (n=6)")


def table3_sufficiency():
    print("\n== 3. Profile sufficiency: same profile, same race (exact) ==")
    p = Fraction(1, 3)
    opponent = "000001"
    by_profile = {}
    bad = 0
    for w in product((0, 1), repeat=6):
        result = race_exact(w, opponent, p)
        prof = profile(w)
        if prof in by_profile and by_profile[prof] != result:
            bad += 1
        by_profile.setdefault(prof, result)
    print(f"n=6, p=1/3 vs {opponent}: {bad} deviations over 64 words, "
          f"{len(by_profile)} profiles")


def table4_tournaments():
    print("\n== 4. Equal-length tournaments: 3-cycles, ties, mean order ==")
    print(" n     p  profiles  cycles  tied pairs  min |margin|  mean-order violations")
    for n in (5, 6, 7, 8, 9):
        reps = representatives(n)
        for p in (0.5, 1 / 3, 0.4, 0.25):
            if n == 9 and p not in (0.4, 1 / 3):
                continue
            margin = tournament(reps, p)
            m = len(reps)
            means = [float(mean_wait(w, Fraction(p).limit_denominator(1000))) for w in reps]
            ties = 0
            violations = 0
            min_margin = 1.0
            for i, j in combinations(range(m), 2):
                if abs(margin[i][j]) <= 1e-11:
                    ties += 1
                else:
                    min_margin = min(min_margin, abs(margin[i][j]))
                    if (margin[i][j] > 0) != (means[i] < means[j]):
                        violations += 1
            print(
                f"{n:2d}  {p:.3f}  {m:8d}  {count_3cycles(margin):6d}  "
                f"{ties:10d}  {min_margin:.3e}  {violations:8d}"
            )


def table5_unequal():
    print("\n== 5. Unequal lengths (all profiles of length <= 6) ==")
    profs = {}
    for n in range(2, 7):
        for w in product((0, 1), repeat=n):
            profs.setdefault(profile(w), w)
    reps = list(profs.values())
    for p in (0.5, 1 / 3, 0.4, 0.25, 0.1):
        margin = tournament(reps, p)
        print(f"p={p:.3f}: {len(reps)} profiles, "
              f"{count_3cycles(margin)} directed 3-cycles")


def table6_fair_ties():
    print("\n== 6. Fair-coin ties: profiles sharing border lengths ==")
    print(" n  profiles  border-length classes  tied pairs (combinatorial)")
    for n in range(3, 13):
        groups = profile_census(n)
        by_lengths = {}
        for prof in groups:
            by_lengths.setdefault(tuple(l for l, _ in prof), []).append(prof)
        tied = sum(len(v) * (len(v) - 1) // 2 for v in by_lengths.values())
        print(f"{n:2d}  {len(groups):8d}  {len(by_lengths):8d}  {tied:8d}")


def table7_penney():
    print("\n== 7. Same-sequence Penney vs independent race (n=3, fair) ==")
    half = Fraction(1, 2)
    cycle = ["110", "100", "001", "011"]
    for i in range(4):
        a, b = cycle[i], cycle[(i + 1) % 4]
        penney = penney_exact(a, b, half)
        win, tie, loss = race_exact(a, b, half)
        print(f"{a} vs {b}: Penney P(first)={penney} ({float(penney):.4f}); "
              f"independent win/tie/loss = {float(win):.4f}/{float(tie):.4f}/{float(loss):.4f}")


def table8_golden():
    print("\n== 8. Golden triple at n=16: cycle in a ~2e-14-wide p-interval ==")
    getcontext().prec = 50
    p0 = (Decimal(3) - Decimal(5).sqrt()) / 2
    print(f"words: {[show(w) for w in GOLDEN_WORDS]}")
    print(f"profiles: {[profile(w) for w in GOLDEN_WORDS]}")
    print(f"golden bias p0 = 1/phi^2 = {p0}")
    labels = ["(6,1)", "(5,2)", "(4,3)"]
    points = [
        ("p0 - 1e-5", str(p0 - Decimal("1e-5"))),
        ("p0", str(p0)),
        ("cycle point", GOLDEN_CYCLE_P),
        ("p0 + 1e-6", str(p0 + Decimal("1e-6"))),
    ]
    for name, p_str in points:
        margins = [
            race_margin_decimal(GOLDEN_WORDS[i], GOLDEN_WORDS[j], p_str, 50)
            for i, j in [(2, 0), (0, 1), (1, 2)]
        ]
        signs = "".join("+" if m > 0 else "-" for m in margins)
        print(f"{name}: margins (4,3)>(6,1), (6,1)>(5,2), (5,2)>(4,3) "
              f"signs {signs}, values {[f'{m:.3e}' for m in margins]}")
    # float64 failure at extreme bias, for contrast
    a, b = "0001111111110001", "0010011111111001"
    print(f"float64 check p=0.05, {a} vs {b}: "
          f"float margin {race_margin_float(a, b, 0.05):.3e}, "
          f"Decimal margin {race_margin_decimal(a, b, '0.05', 50):.3e}")


def main():
    start = time.time()
    table1_census()
    table2_formulas()
    table3_sufficiency()
    table4_tournaments()
    table5_unequal()
    table6_fair_ties()
    table7_penney()
    table8_golden()
    print(f"\ntotal {time.time() - start:.1f}s")


if __name__ == "__main__":
    main()
