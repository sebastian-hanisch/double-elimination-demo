"""Regressionstests gegen die konkreten Zahlen aus README.md - reine Python-Simulation, deterministisch
bei festem Seed, daher enge Toleranzen zulaessig."""

import random

import pytest

import de2_bracket
from de2_evaluation import compare_single_vs_double, ratings_with_favorite


def _rematch_share(n, matches_of_interest, reps=4000):
    """Anteil der Turniere (gleich starke Teams) mit mindestens einem Wiederholungsspiel unter den gewählten Partien."""
    ratings = ratings_with_favorite(n, 0)
    hits = 0
    for i in range(reps):
        seen, found = set(), False
        for match in de2_bracket.simulate_double_elimination(n, ratings, random.Random(10_000 + i)).matches:
            pair = frozenset((match.seed_a, match.seed_b))
            found = found or (matches_of_interest(match.label) and pair in seen)
            seen.add(pair)
        hits += found
    return hits / reps


@pytest.mark.parametrize("n, share", [(8, 0.25), (16, 0.57), (32, 0.83)])
def test_rematch_rates_in_minor_rounds(n, share):
    assert _rematch_share(n, lambda label: "minor" in label) == pytest.approx(share, abs=0.005)


def test_rematch_rates_in_the_first_major_round_without_crossing(monkeypatch):
    """README: ohne Kreuzung 75 % bei 8 und über 90 % ab 16 Teams. Die Kreuzung wird über die Quelle abgeschaltet."""
    import types

    source = open(de2_bracket.__file__, encoding="utf-8").read()
    assert source.count("wb_losers[i ^ 1]") == 1
    module = types.ModuleType("de2_bracket_ohne_kreuzung")
    monkeypatch.setitem(__import__("sys").modules, module.__name__, module)
    exec(compile(source.replace("wb_losers[i ^ 1]", "wb_losers[i]"), module.__name__, "exec"), module.__dict__)
    monkeypatch.setattr(de2_bracket, "simulate_double_elimination", module.simulate_double_elimination)
    assert _rematch_share(8, lambda label: label == "LB1-major") == pytest.approx(0.75, abs=0.01)
    assert _rematch_share(16, lambda label: label == "LB1-major") > 0.9
    assert _rematch_share(32, lambda label: label == "LB1-major") > 0.9


@pytest.mark.parametrize(
    "n, p_single, p_double, m_single, m_double",
    [
        (8, 0.855, 0.964, 7.0, 14.19),
        (16, 0.805, 0.947, 15.0, 30.21),
        (32, 0.758, 0.933, 31.0, 62.24),
    ],
)
def test_readme_numbers(n, p_single, p_double, m_single, m_double):
    stats = compare_single_vs_double(n, n_reps=3000, favorite_edge=500)
    assert stats.p_favorite_wins_single == pytest.approx(p_single, abs=0.01)
    assert stats.p_favorite_wins_double == pytest.approx(p_double, abs=0.01)
    assert stats.mean_matches_single == pytest.approx(m_single, abs=0.01)
    assert stats.mean_matches_double == pytest.approx(m_double, abs=0.05)


@pytest.mark.parametrize("n, gap", [(8, 0.109), (16, 0.142), (32, 0.175)])
def test_readme_advantage_in_percentage_points(n, gap):
    stats = compare_single_vs_double(n, n_reps=3000, favorite_edge=500)
    assert stats.p_favorite_wins_double - stats.p_favorite_wins_single == pytest.approx(gap, abs=0.0015)


@pytest.mark.parametrize("edge", range(50, 801, 50))
def test_exact_favourite_probability_is_higher_in_double_elimination(edge):
    """App: „Rechnerisch ist die Siegchance des Favoriten im Doppel-K.-o. höher.“ Die anderen Teams sind gleich stark,
    der Weg des Favoriten hängt deshalb nur von seinen eigenen Spielen ab."""
    p = 1 / (1 + 10 ** (-edge / 400))
    for k in (2, 3, 4, 5):
        double = p**k * (p + (1 - p) * p)  # nie im Gewinner-Baum verloren: Finale, notfalls Reset
        for r in range(1, k + 1):  # erste Niederlage in Gewinner-Baum-Runde r, dann Verlierer-Baum und zweimal Finale
            lb_wins = 2 * (k - 1) if r == 1 else 2 * (k - r) + 1
            double += p ** (r - 1) * (1 - p) * p**lb_wins * p * p
        assert double > p**k


def test_readme_double_elimination_roughly_doubles_matches_at_n16():
    stats = compare_single_vs_double(16, n_reps=3000, favorite_edge=500)
    ratio = stats.mean_matches_double / stats.mean_matches_single
    assert 1.9 < ratio < 2.1
