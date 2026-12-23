import unittest
from decimal import Decimal, getcontext
from fractions import Fraction
from itertools import product

from cycliccoin.core import (
    GOLDEN_CYCLE_P,
    GOLDEN_WORDS,
    automaton_moments,
    automaton_pgf,
    border_weights,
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
    tournament,
    var_wait,
)


class TestProfile(unittest.TestCase):
    def test_profiles(self):
        self.assertEqual(profile("000"), ((1, 0), (2, 0), (3, 0)))
        self.assertEqual(profile("010"), ((1, 0), (3, 1)))
        self.assertEqual(profile("001"), ((3, 1),))
        self.assertEqual(profile("0110"), ((1, 0), (4, 2)))

    def test_census_counts(self):
        expected = {3: 6, 4: 10, 5: 18, 6: 27, 7: 42, 8: 62, 10: 128, 12: 242}
        for n, count in expected.items():
            self.assertEqual(len(profile_census(n)), count)

    def test_census_partition(self):
        groups = profile_census(7)
        self.assertEqual(sum(len(v) for v in groups.values()), 128)


class TestWaitingTime(unittest.TestCase):
    def test_mean_known(self):
        half = Fraction(1, 2)
        self.assertEqual(mean_wait("000", half), 14)
        self.assertEqual(mean_wait("010", half), 10)
        self.assertEqual(mean_wait("001", half), 8)
        self.assertEqual(mean_wait("1", Fraction(1, 3)), 3)

    def test_mean_var_vs_automaton(self):
        for p in (Fraction(1, 3), Fraction(2, 5)):
            for w in product((0, 1), repeat=6):
                mean, second = automaton_moments(w, p)
                self.assertEqual(mean_wait(w, p), mean)
                self.assertEqual(var_wait(w, p), second - mean * mean)

    def test_pgf_vs_automaton(self):
        p = Fraction(1, 3)
        for z in (Fraction(1, 2), Fraction(2, 3), Fraction(9, 10)):
            for w in product((0, 1), repeat=5):
                self.assertEqual(pgf_value(w, p, z), automaton_pgf(w, p, z))

    def test_pgf_at_one(self):
        self.assertEqual(pgf_value("01011", Fraction(1, 3), Fraction(1)), 1)


class TestRace(unittest.TestCase):
    def test_race_sums_to_one(self):
        win, tie, loss = race_exact("001", "010", Fraction(1, 3))
        self.assertEqual(win + tie + loss, 1)
        self.assertGreater(tie, 0)

    def test_race_symmetry(self):
        p = Fraction(2, 5)
        win, tie, loss = race_exact("0101", "0011", p)
        win2, tie2, loss2 = race_exact("0011", "0101", p)
        self.assertEqual((win, tie, loss), (loss2, tie2, win2))

    def test_same_profile_same_race(self):
        # Profile sufficiency: words sharing a profile race identically
        # against any opponent, at any bias.
        p = Fraction(1, 3)
        opponent = "00001"
        by_profile = {}
        for w in product((0, 1), repeat=5):
            result = race_exact(w, opponent, p)
            prof = profile(w)
            if prof in by_profile:
                self.assertEqual(result, by_profile[prof])
            else:
                by_profile[prof] = result

    def test_fair_ties_by_border_lengths(self):
        # At p = 1/2 the profile weights depend only on border lengths,
        # so profiles with the same border lengths tie exactly.
        half = Fraction(1, 2)
        # (3,1) vs (3,2): single border, same length.
        win, tie, loss = race_exact("001", "011", half)
        self.assertEqual(win, loss)
        # But a biased coin separates them.
        win, tie, loss = race_exact("001", "011", Fraction(1, 3))
        self.assertNotEqual(win, loss)

    def test_float_matches_exact_small(self):
        p = Fraction(1, 3)
        win, tie, loss = race_exact("01011", "00101", p)
        self.assertAlmostEqual(
            race_margin_float("01011", "00101", float(p)),
            float(win - loss),
            places=12,
        )

    def test_no_cycles_small(self):
        for n in (4, 5, 6):
            reps = representatives(n)
            for p in (0.5, 1 / 3, 0.4, 0.25):
                self.assertEqual(count_3cycles(tournament(reps, p)), 0)


class TestPenneyContrast(unittest.TestCase):
    def test_same_sequence_cycle_length3(self):
        half = Fraction(1, 2)
        cycle = ["110", "100", "001", "011"]
        expected = [Fraction(2, 3), Fraction(3, 4), Fraction(2, 3), Fraction(3, 4)]
        for i in range(4):
            self.assertEqual(
                penney_exact(cycle[i], cycle[(i + 1) % 4], half), expected[i]
            )

    def test_independent_race_no_cycle_same_words(self):
        margin = tournament(["110", "100", "001", "011"], 0.5)
        self.assertEqual(count_3cycles(margin), 0)


class TestGoldenTriple(unittest.TestCase):
    def test_golden_profiles(self):
        self.assertEqual(
            [profile(w) for w in GOLDEN_WORDS],
            [((6, 1), (16, 6)), ((5, 2), (16, 6)), ((4, 3), (16, 6))],
        )

    def test_border_weights_equal_at_golden_bias(self):
        # At p = 1/phi^2 (q^2 = p) the three proper-border weights
        # 1/(p q^5), 1/(p^2 q^3), 1/(p^3 q) are all equal, so the three
        # mean waiting times coincide.
        getcontext().prec = 50
        p = (Decimal(3) - Decimal(5).sqrt()) / 2
        weights = [
            border_weights(profile(w)[:1], p)[0] for w in GOLDEN_WORDS
        ]
        self.assertLess(abs(weights[0] - weights[1]), Decimal("1e-40"))
        self.assertLess(abs(weights[1] - weights[2]), Decimal("1e-40"))

    def test_golden_cycle_decimal(self):
        # Cycle (4,3) > (6,1) > (5,2) > (4,3) at GOLDEN_CYCLE_P,
        # margins of order 1e-16, verified in Decimal arithmetic.
        margins = [
            race_margin_decimal(GOLDEN_WORDS[2], GOLDEN_WORDS[0], GOLDEN_CYCLE_P, 50),
            race_margin_decimal(GOLDEN_WORDS[0], GOLDEN_WORDS[1], GOLDEN_CYCLE_P, 50),
            race_margin_decimal(GOLDEN_WORDS[1], GOLDEN_WORDS[2], GOLDEN_CYCLE_P, 50),
        ]
        for margin in margins:
            self.assertGreater(margin, 0)
            self.assertLess(margin, Decimal("1e-15"))

    def test_float64_fails_at_extreme_bias(self):
        # At p = 0.05 these length-16 words wait ~1e13 tosses; the true
        # margin is ~-4e-14 but float64 linear algebra returns ~+4e-7:
        # wrong sign and seven orders of magnitude too large.  Decimal
        # arithmetic is not optional in this regime.
        a = "0001111111110001"  # profile ((4, 1), (16, 10))
        b = "0010011111111001"  # profile ((3, 1), (16, 10))
        margin_decimal = race_margin_decimal(a, b, "0.05", 50)
        self.assertLess(margin_decimal, 0)
        self.assertLess(abs(margin_decimal), Decimal("1e-12"))
        margin_float = race_margin_float(a, b, 0.05)
        self.assertGreater(margin_float, 1e-9)


if __name__ == "__main__":
    unittest.main()
