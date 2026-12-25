"""Doppel-K.-o.-System: Gewinner-Baum (identische Setzliste wie bracket-seeding-demo) + Verlierer-Baum
(Minor-/Major-Rundenstruktur) + Finale mit Bracket-Reset. Zum Vergleich auch der einfache Einzel-K.-o.
(identisch zu Stueck 2).

Verlierer-Baum-Konstruktion (Minor-/Major-Aufbau wie im Wikipedia-Artikel "Double-elimination tournament",
siehe README): jede Runde des Gewinner-Baums liefert frische Verlierer, die in den Verlierer-Baum
"durchfallen". Jede der k-1 Verlierer-Baum-Etappen (n = 2^k) besteht aus zwei Phasen - Minor (die bisherigen Verlierer-Baum-Teilnehmer spielen gegeneinander)
und Major (die Minor-Sieger spielen gegen die frischen Gewinner-Baum-Verlierer derselben Ebene). Das
verhindert, dass zwei Teams, die gerade erst gegeneinander gespielt haben, sofort wieder aufeinandertreffen -
aber nur, wenn die frischen Verlierer GEKREUZT eingeordnet werden: in der Major-Phase trifft der Minor-Sieger i den
Verlierer des Nachbarspiels (i xor 1). So kommt es bis zur vorletzten Stufe zu keiner Wiederholung eines früheren
Spiels in der Major-Phase; in der letzten Stufe (Verlierer des Gewinner-Baum-Finales gegen den Rest des Verlierer-Baums),
in den Minor-Runden (einfache Listenpaarung) und im Finale sind Wiederholungen möglich.

Bewusste Vereinfachung (siehe README "Was diese Demo nicht kann"): für die GENAUE Paarung im Verlierer-Baum
gibt es verschiedene Verfahren - innerhalb einer Minor-Runde steht hier eine einfache, wohldefinierte Regel (Reihenfolge der Verlierer-Baum-Liste), keine Behauptung, eine bestimmte Plattform
exakt nachzubilden. Nur Zweierpotenzen als Teilnehmerzahl (kein Freilos-Fall)."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from de2_elo import expected_score


def standard_seed_order(size: int) -> list[int]:
    if size < 1 or size & (size - 1) != 0:
        raise ValueError("size muss eine Zweierpotenz sein")
    seeds = [1]
    while len(seeds) < size:
        m = 2 * len(seeds) + 1
        seeds = [x for s in seeds for x in (s, m - s)]
    return seeds


def simulate_match(rating_a: float, rating_b: float, rng: random.Random) -> bool:
    """True, wenn Team A gewinnt (kein Remis)."""
    return rng.random() < expected_score(rating_a, rating_b)


@dataclass(frozen=True)
class Match:
    seed_a: int
    seed_b: int
    winner: int
    bracket: str  # "WB" | "LB" | "GF"
    label: str


@dataclass(frozen=True)
class SingleEliminationResult:
    n_seeds: int
    rounds: tuple[tuple[int, ...], ...]  # rounds[0] = Startbelegung, rounds[-1] = [Sieger]
    matches: tuple[Match, ...]
    champion: int


def simulate_single_elimination(n_seeds: int, ratings: dict, rng: random.Random) -> SingleEliminationResult:
    if n_seeds < 2 or n_seeds & (n_seeds - 1) != 0:
        raise ValueError("n_seeds muss eine Zweierpotenz sein")
    slots = standard_seed_order(n_seeds)
    rounds = [tuple(slots)]
    matches = []
    round_no = 1
    while len(slots) > 1:
        next_slots = []
        for i in range(0, len(slots), 2):
            a, b = slots[i], slots[i + 1]
            a_wins = simulate_match(ratings[a], ratings[b], rng)
            winner = a if a_wins else b
            matches.append(Match(a, b, winner, "WB", f"R{round_no}"))
            next_slots.append(winner)
        slots = next_slots
        rounds.append(tuple(slots))
        round_no += 1
    return SingleEliminationResult(n_seeds=n_seeds, rounds=tuple(rounds), matches=tuple(matches), champion=slots[0])


@dataclass(frozen=True)
class DoubleEliminationResult:
    n_seeds: int
    wb_rounds: tuple[tuple[int, ...], ...]
    matches: tuple[Match, ...]
    champion: int
    n_matches: int
    reset_happened: bool
    losses: dict  # Setzplatz -> Anzahl Niederlagen


def simulate_double_elimination(n_seeds: int, ratings: dict, rng: random.Random) -> DoubleEliminationResult:
    if n_seeds < 4 or n_seeds & (n_seeds - 1) != 0:
        raise ValueError("n_seeds muss eine Zweierpotenz >= 4 sein")
    k = n_seeds.bit_length() - 1
    losses = {s: 0 for s in range(1, n_seeds + 1)}
    matches: list[Match] = []

    def play(a: int, b: int, bracket: str, label: str) -> tuple[int, int]:
        a_wins = simulate_match(ratings[a], ratings[b], rng)
        winner, loser = (a, b) if a_wins else (b, a)
        losses[loser] += 1
        matches.append(Match(a, b, winner, bracket, label))
        return winner, loser

    wb_slots = standard_seed_order(n_seeds)
    wb_rounds = [tuple(wb_slots)]

    winners, losers_r1 = [], []
    for i in range(0, len(wb_slots), 2):
        w, l = play(wb_slots[i], wb_slots[i + 1], "WB", "R1")
        winners.append(w)
        losers_r1.append(l)
    wb_rounds.append(tuple(winners))
    wb_current = winners
    lb_current = losers_r1

    for wb_round in range(2, k + 1):
        wb_winners, wb_losers = [], []
        for i in range(0, len(wb_current), 2):
            w, l = play(wb_current[i], wb_current[i + 1], "WB", f"R{wb_round}")
            wb_winners.append(w)
            wb_losers.append(l)
        wb_current = wb_winners
        wb_rounds.append(tuple(wb_current))

        minor_winners = []
        for i in range(0, len(lb_current), 2):
            w, _l = play(lb_current[i], lb_current[i + 1], "LB", f"LB{wb_round-1}-minor")
            minor_winners.append(w)

        # Kreuzung: der Minor-Sieger i trifft den frischen Verlierer des NACHBARspiels (i xor 1), nicht den des eigenen Spiels:
        # Minor-Runde i fasst die Verlierer derselben Gewinner-Baum-Spiele zusammen, aus denen auch das Gewinner-Baum-Spiel i hervorging -
        # ohne Kreuzung träfe in der ersten Major-Runde in der Mehrzahl der Turniere (gemessen 75 % bei 8, über 90 % ab 16 Teams) ein Team sofort das Team wieder, das es aus dem Gewinner-Baum geworfen hat.
        crossed = [wb_losers[i ^ 1] for i in range(len(wb_losers))] if len(wb_losers) > 1 else wb_losers
        major_winners = []
        for mw, wl in zip(minor_winners, crossed):
            w, _l = play(mw, wl, "LB", f"LB{wb_round-1}-major")
            major_winners.append(w)
        lb_current = major_winners

    wb_champion = wb_current[0]
    lb_champion = lb_current[0]

    winner1, _loser1 = play(wb_champion, lb_champion, "GF", "Finale")
    reset = winner1 != wb_champion
    champion = winner1
    if reset:
        champion, _ = play(wb_champion, lb_champion, "GF", "Finale (Reset)")

    return DoubleEliminationResult(
        n_seeds=n_seeds,
        wb_rounds=tuple(wb_rounds),
        matches=tuple(matches),
        champion=champion,
        n_matches=len(matches),
        reset_happened=reset,
        losses=losses,
    )
