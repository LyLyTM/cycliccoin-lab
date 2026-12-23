"""Cyclic coin races: exact profile, waiting-time and race computations.

Two players toss independent coins of the same bias p = P(1), each waiting
for a chosen binary word.  A beats B when P(T_A < T_B) > P(T_B < T_A),
where T_w is the waiting time for word w in its owner's own sequence.
Simultaneous completion is a tie and counts for neither side.

The *profile* of a word records (length, number of ones) of every prefix
that is also a suffix (every border, including the full word).  The waiting
time distribution depends only on the profile: with a_b = 1 / P(prefix_b)
for each border b,

    E[z^T] = 1 / (1 + (1 - z) * sum_b a_b z^{-|b|}),
    E[T]   = sum_b a_b,
    Var(T) = E[T]^2 - 2 * sum_b |b| a_b + E[T].

All exact computations use Fraction; the length-16 cyclic example needs
Decimal arithmetic at 40+ digits because its winning margins are ~1e-16
and float64 linear algebra returns margins wrong by ~1e-6 there.
Standard library only.
"""

from decimal import Decimal, getcontext
from fractions import Fraction
from itertools import combinations, product


def parse(word):
    """'00101' -> (0, 0, 1, 0, 1); tuples pass through."""
    if isinstance(word, str):
        return tuple(int(c) for c in word)
    return tuple(word)


def show(word):
    return "".join(str(b) for b in parse(word))


def profile(word):
    """Tuple of (length, ones) for every border, shortest first."""
    w = parse(word)
    n = len(w)
    return tuple(
        (length, sum(w[:length]))
        for length in range(1, n + 1)
        if w[:length] == w[n - length:]
    )


def transition(word, state, bit):
    """KMP automaton: longest prefix of word that is a suffix of
    word[:state] + (bit,).  Returns len(word) on completion."""
    w = parse(word)
    s = w[:state] + (bit,)
    for length in range(min(len(w), len(s)), 0, -1):
        if s[-length:] == w[:length]:
            return length
    return 0


def border_weights(prof, p):
    """a_b = 1 / P(prefix_b) for each border entry of a profile."""
    q = 1 - p
    return [1 / (p**ones * q ** (length - ones)) for length, ones in prof]


def mean_wait(word, p):
    """Exact E[T] from the profile (p a Fraction)."""
    return sum(border_weights(profile(word), p), Fraction(0))


def var_wait(word, p):
    """Exact Var(T) from the profile (p a Fraction)."""
    prof = profile(word)
    weights = border_weights(prof, p)
    mu = sum(weights, Fraction(0))
    return mu * mu - 2 * sum(
        length * a for (length, _), a in zip(prof, weights)
    ) + mu


def pgf_value(word, p, z):
    """Exact E[z^T] from the profile formula (p, z Fractions)."""
    prof = profile(word)
    weights = border_weights(prof, p)
    s = sum(
        (a / z**length for (length, _), a in zip(prof, weights)),
        Fraction(0),
    )
    return 1 / (1 + (1 - z) * s)


def solve_linear(matrix, rhs):
    """Gaussian elimination with partial pivoting; works for Fraction,
    float and Decimal entries.  Returns the solution vector."""
    n = len(rhs)
    a = [row[:] for row in matrix]
    b = list(rhs)
    zero = b[0] * 0
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(a[r][c]))
        if piv != c:
            a[c], a[piv] = a[piv], a[c]
            b[c], b[piv] = b[piv], b[c]
        row_c = a[c]
        pivval = row_c[c]
        for r in range(c + 1, n):
            if a[r][c] != zero:
                f = a[r][c] / pivval
                row_r = a[r]
                for cc in range(c, n):
                    if row_c[cc] != zero:
                        row_r[cc] -= f * row_c[cc]
                b[r] -= f * b[c]
    x = [zero] * n
    for i in range(n - 1, -1, -1):
        s = b[i]
        row = a[i]
        for j in range(i + 1, n):
            if row[j] != zero:
                s -= row[j] * x[j]
        x[i] = s / row[i]
    return x


def automaton_moments(word, p):
    """Oracle: (E[T], E[T^2]) by solving the KMP automaton equations
    directly (p a Fraction).  Independent of the profile formulas."""
    w = parse(word)
    n = len(w)
    q = 1 - p
    matrix = [[Fraction(0)] * n for _ in range(n)]
    for i in range(n):
        matrix[i][i] = Fraction(1)
        for bit in (0, 1):
            prob = p if bit else q
            j = transition(w, i, bit)
            if j < n:
                matrix[i][j] -= prob
    mean = solve_linear(matrix, [Fraction(1)] * n)
    # E[T^2] from state i: 1 + 2 E[next] + E[next^2] summed over steps,
    # with E = 0 after absorption.
    rhs = []
    for i in range(n):
        total = Fraction(1)
        for bit in (0, 1):
            prob = p if bit else q
            j = transition(w, i, bit)
            if j < n:
                total += 2 * prob * mean[j]
        rhs.append(total)
    second = solve_linear(matrix, rhs)
    return mean[0], second[0]


def automaton_pgf(word, p, z):
    """Oracle: E[z^T] by solving automaton equations (p, z Fractions)."""
    w = parse(word)
    n = len(w)
    q = 1 - p
    matrix = [[Fraction(0)] * n for _ in range(n)]
    rhs = [Fraction(0)] * n
    for i in range(n):
        matrix[i][i] = Fraction(1)
        for bit in (0, 1):
            prob = p if bit else q
            j = transition(w, i, bit)
            if j == n:
                rhs[i] += z * prob
            else:
                matrix[i][j] -= z * prob
    return solve_linear(matrix, rhs)[0]


def _race_system(a, b, p, one, zero):
    """Product-chain linear system for the margin P(T_a<T_b)-P(T_b<T_a)
    and the tie probability.  Returns (matrix, margin_rhs, tie_rhs)."""
    wa, wb = parse(a), parse(b)
    na, nb = len(wa), len(wb)
    q = 1 - p
    n = na * nb
    matrix = [[zero] * n for _ in range(n)]
    margin_rhs = [zero] * n
    tie_rhs = [zero] * n
    for i in range(na):
        for j in range(nb):
            k = i * nb + j
            matrix[k][k] = one
            for bit_a in (0, 1):
                pa = p if bit_a else q
                ia = transition(wa, i, bit_a)
                for bit_b in (0, 1):
                    pb = p if bit_b else q
                    jb = transition(wb, j, bit_b)
                    prob = pa * pb
                    if ia == na and jb == nb:
                        tie_rhs[k] += prob
                    elif ia == na:
                        margin_rhs[k] += prob
                    elif jb == nb:
                        margin_rhs[k] -= prob
                    else:
                        matrix[k][ia * nb + jb] -= prob
    return matrix, margin_rhs, tie_rhs


def race_exact(a, b, p):
    """(P(T_a<T_b), P(tie), P(T_a>T_b)) as exact Fractions."""
    matrix, margin_rhs, tie_rhs = _race_system(
        a, b, p, Fraction(1), Fraction(0)
    )
    margin = solve_linear(matrix, margin_rhs)[0]
    tie = solve_linear(matrix, tie_rhs)[0]
    win = (1 - tie + margin) / 2
    loss = (1 - tie - margin) / 2
    return win, tie, loss


def race_margin_float(a, b, p):
    """Margin P(T_a<T_b)-P(T_b<T_a) in float64 (fast, but see module
    docstring: unusable when margins are far below 1e-9)."""
    matrix, margin_rhs, _ = _race_system(a, b, float(p), 1.0, 0.0)
    return solve_linear(matrix, margin_rhs)[0]


def race_margin_decimal(a, b, p_str, prec=50):
    """Margin in Decimal arithmetic at the given precision; p_str is a
    decimal string so biases with many digits can be specified exactly."""
    getcontext().prec = prec
    p = Decimal(p_str)
    matrix, margin_rhs, _ = _race_system(a, b, p, Decimal(1), Decimal(0))
    return solve_linear(matrix, margin_rhs)[0]


def profile_census(n):
    """Dict profile -> list of words, over all 2^n binary words."""
    groups = {}
    for w in product((0, 1), repeat=n):
        groups.setdefault(profile(w), []).append(w)
    return groups


def representatives(n):
    """One word per profile of length n, sorted by profile."""
    groups = profile_census(n)
    return [groups[prof][0] for prof in sorted(groups)]


def tournament(words, p):
    """Float margin matrix between the given words at bias p."""
    m = len(words)
    margin = [[0.0] * m for _ in range(m)]
    for i in range(m):
        for j in range(i + 1, m):
            margin[i][j] = race_margin_float(words[i], words[j], p)
            margin[j][i] = -margin[i][j]
    return margin


def count_3cycles(margin, tol=1e-11):
    """Number of directed 3-cycles in a margin matrix."""
    m = len(margin)
    cycles = 0
    for i, j, k in combinations(range(m), 3):
        if (
            margin[i][j] > tol
            and margin[j][k] > tol
            and margin[k][i] > tol
        ) or (
            margin[i][k] > tol
            and margin[k][j] > tol
            and margin[j][i] > tol
        ):
            cycles += 1
    return cycles


def penney_exact(a, b, p):
    """Same-sequence Penney race: P(a occurs before b) in one shared
    sequence, exact Fraction.  Contrast with the independent race."""
    wa, wb = show(a), show(b)
    # States: strings that are a proper prefix of a or of b.
    states = {""}
    frontier = [""]
    transitions = {}
    while frontier:
        s = frontier.pop()
        for bit in "01":
            t = s + bit
            if t.endswith(wa) and t.endswith(wb):
                transitions[(s, bit)] = "tie"
            elif t.endswith(wa):
                transitions[(s, bit)] = "a"
            elif t.endswith(wb):
                transitions[(s, bit)] = "b"
            else:
                cand = ""
                for length in range(min(len(t), max(len(wa), len(wb)) - 1), 0, -1):
                    suffix = t[-length:]
                    if wa.startswith(suffix) or wb.startswith(suffix):
                        cand = suffix
                        break
                transitions[(s, bit)] = cand
                if cand not in states:
                    states.add(cand)
                    frontier.append(cand)
    ordered = sorted(states, key=lambda s: (len(s), s))
    index = {s: i for i, s in enumerate(ordered)}
    n = len(ordered)
    matrix = [[Fraction(0)] * n for _ in range(n)]
    rhs = [Fraction(0)] * n
    q = 1 - p
    for s in ordered:
        i = index[s]
        matrix[i][i] = Fraction(1)
        for bit in "01":
            prob = p if bit == "1" else q
            result = transitions[(s, bit)]
            if result == "a":
                rhs[i] += prob
            elif result in ("b", "tie"):
                pass
            else:
                matrix[i][index[result]] -= prob
    return solve_linear(matrix, rhs)[index[""]]


# The length-16 golden triple: one proper border each, same composition
# (6 ones), border weights in geometric progression at p = 1/phi^2 where
# q^2 = p.  In a p-interval of width ~2e-14 just below the pairwise
# crossing point the three profiles form a directed cycle
# (4,3) > (6,1) > (5,2) > (4,3) with margins of order 1e-16.
GOLDEN_WORDS = (
    "0000011111000001",  # profile ((6, 1), (16, 6))
    "0001100001100011",  # profile ((5, 2), (16, 6))
    "0111000000000111",  # profile ((4, 3), (16, 6))
)
GOLDEN_CYCLE_P = "0.38196169939847715179541316563436188227969082019423713786455"
