# Doppel-K.-o.-System: eine zweite Chance

Siebtes und letztes Stück der **Turnierplanung**-Linie der "Konzepte"-Reihe von [sebastianhanisch.net](https://sebastianhanisch.net).
Interaktive Demo: `streamlit run app.py`.

**[→ Demo live ausprobieren](https://sebastianhanisch-double-elimination-demo.streamlit.app/)**

## Ergebnis in Kürze

Echte strukturelle Variante von Stück 2 (K.-o.-System mit Setzliste): ein **Verlierer-Baum** gibt jedem
Team eine zweite Chance, ein im E-Sport häufiges Format - erst zwei Niederlagen werfen raus.
Gemessen (3.000 Wiederholungen je Teilnehmerzahl, Rating-Vorsprung 500 für Setzplatz 1):

| Teams | P(Favorit gewinnt) Einzel | P(Favorit gewinnt) Doppel | Ø Spiele Einzel | Ø Spiele Doppel |
|---|---|---|---|---|
| 8  | 85,5 % | 96,4 % | 7,0  | 14,2 |
| 16 | 80,5 % | 94,7 % | 15,0 | 30,2 |
| 32 | 75,8 % | 93,3 % | 31,0 | 62,2 |

Bei Rating-Vorsprung 500 gewinnt der stärkste Teilnehmer im Doppel-K.-o. häufiger als im Einzel-K.-o.
(um 10,9 bis 17,5 Prozentpunkte bei 8 bis 32 Teams) - **zum Preis** von doppelt so vielen Spielen. Der
Gewinn braucht einen Stärkeunterschied: bei Rating-Vorsprung 0 (Preset "Ausgeglichenes Feld") hat jedes
Team in beiden Formaten rechnerisch genau die Siegchance 1/n.

## Was die Demo zeigt

1. **Ein Team auf seinem Weg**: die Route eines gewählten Teams durch Gewinner- und Verlierer-Baum,
   Spiel für Spiel - Kernerzählung eines Doppel-K.-o.-Systems ("verloren, zurückgekämpft, ...").
2. **Gewinner-Baum + Verlierer-Baum**: beide als echter Turnierbaum, im selben visuellen Stil wie
   Stück 2 - der Verlierer-Baum zeigt zusätzlich farblich, welche Teams frisch aus dem Gewinner-Baum
   durchgefallen sind.
3. **📐 Schützt der Verlierer-Baum den wirklich stärksten Teilnehmer?**: Sieg-Wahrscheinlichkeit im
   Vergleich zu Stück 2s Einzel-K.-o., gerechnet mit dem eingestellten Rating-Vorsprung.
4. **🔬 Experiment**: der Spielanzahl-Preis der zweiten Chance.
5. **🚧 Wo die Annahmen enden**: nur Zweierpotenzen, vereinfachte Verlierer-Baum-Paarung, kein Remis.

## Modell und Verfahren

- **Gewinner-Baum**: identische Setzlisten-Rekursion wie Stück 2 (`standard_seed_order`).
- **Verlierer-Baum** (`de2_bracket.py`, Aufbau wie im Wikipedia-Artikel unten): jede Gewinner-Baum-Runde
  liefert frische Verlierer. Jede Etappe des Verlierer-Baums hat eine **Minor-Phase** (bisherige Teilnehmer
  spielen gegeneinander) und eine **Major-Phase** (Minor-Sieger gegen die frischen Gewinner-Baum-Verlierer
  derselben Ebene). Die frischen Verlierer werden **gekreuzt** eingeordnet (eigene Regel dieser Demo): der
  Minor-Sieger $i$ trifft den Verlierer des Nachbarspiels ($i \oplus 1$). Ohne Kreuzung kam es in der ersten
  Major-Runde bei gleich starken Teams in 75 % der Turniere mit 8 Teams (über 90 % ab 16 Teams) zu einem
  Wiederholungsspiel; mit Kreuzung gibt es in den Major-Runden bis zur vorletzten Stufe keines. Wiederholungen
  kommen vor in der letzten Stufe (Verlierer des Gewinner-Baum-Finales gegen den Rest des Verlierer-Baums), im
  Finale und in den Minor-Runden (Paarung nach Listenreihenfolge): dort bei gleich starken Teams in 25 % (8),
  57 % (16) bzw. 83 % (32 Teams) der Turniere (4.000 Läufe). Für $n=2^k$ Teams: $k-1$ solcher Doppel-Etappen,
  $2(k-1)$ Verlierer-Baum-Runden insgesamt.
- **Bracket-Reset**: Finale zwischen Gewinner-Baum-Champion (0 Niederlagen) und Verlierer-Baum-Champion
  (1 Niederlage) - gewinnt Letzterer, folgt ein entscheidendes zweites Spiel (beide stünden bei 1
  Niederlage). Gesamtspielzahl: $2n-2$ ohne Reset, $2n-1$ mit Reset (jedes ausscheidende Team verliert
  exakt zweimal, der Champion höchstens einmal).
- **Quellen**: [Wikipedia, "Double-elimination tournament"](https://en.wikipedia.org/wiki/Double-elimination_tournament)
  (Minor-/Major-Rundenstruktur, Bracket-Reset/"if game"); [Toornament Knowledge Base, "Introducing the
  Loser Bracket"](https://help.toornament.com/structures/introducing-the-loser-bracket) (Turnierorganisatoren
  besetzen den Verlierer-Baum mit verschiedenen Verfahren, meist mit dem Ziel, Wiederholungen möglichst spät
  zuzulassen; Doppel-K.-o. ist im E-Sport sehr beliebt).

## Was diese Demo nicht kann

Nur Zweierpotenzen als Teilnehmerzahl (kein Freilos-Mechanismus). Die Verlierer-Baum-Paarung ist eine
wohldefinierte, aber nicht die einzig "offizielle" Regel; in den Minor-Runden sind Wiederholungsspiele
häufig (siehe oben). Kein Remis, reiner Elo-Münzwurf wie in Stück 2.

## Verifikation

- **Strukturell** (`tests/test_bracket.py`): Setzliste reproduziert die bekannte 16er-Tafel, jedes
  ausscheidende Team hat exakt 2 Niederlagen, Gesamtspielzahl folgt der $2n{-}2$/$2n{-}1$-Formel,
  Bracket-Reset erzeugt genau 2 Finalspiele.
- **Format-Vergleich** (`tests/test_evaluation.py`): bei Rating-Vorsprung 500 und 4, 8, 16 Teams gewinnt
  der Favorit im Doppel-K.-o. häufiger als im Einzel-K.-o. und es braucht rund doppelt so viele Spiele; ohne
  Rating-Vorsprung ist der Abstand bei 8 Teams kleiner.
- **Regressionstests** (`tests/test_claims.py`): die Zahlen der Tabelle oben, die Wiederholungsraten der
  Minor-Runden und der ersten Major-Runde ohne Kreuzung.
- **Orakel** (`tests/test_oracle_double_elimination.py`): alle Spielausgänge für 4 und 8 Teams durchgerechnet (Siegwahrscheinlichkeit, Spielzahl, Reset-Rate gegen die Simulation) und die Kreuzung des Verlierer-Baums (keine Wiederholung in der Major-Phase bis zur vorletzten Stufe).

## Dateistruktur

```
app.py                 Streamlit-Oberfläche
de2_constants.py        Regler-Grenzen, Presets
de2_elo.py               Elo-Erwartungswert
de2_bracket.py            Einzel- und Doppel-K.-o.-Simulation
de2_evaluation.py         Vergleich, Sweeps
de2_presets.py            Permalink-Muster
de2_visualization.py      Plotly-Grafiken
tests/                    pytest-Suite
```

## Lokal starten

```bash
python -m venv venv
venv\Scripts\activate  # Windows; unter Linux/Mac: source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
python -m pytest tests/ -v
```

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Turnierplanung: 7 Wege zum Turnierplan](https://sebastianhanisch.net/konzepte-turnierplanung.html).
