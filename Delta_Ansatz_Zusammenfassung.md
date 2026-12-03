# Delta-Ansatz: Zusammenfassung (Stand 2026-12-04)

## 1. Ausgangsidee (von Danil)
Pro Person wird die Veränderung (Delta) zwischen vorher und nachher je Kategorie berechnet. Es wird gepaart pro Person gerechnet und nicht auf Item-Ebene, weil vorher und nachher dieselben Fragen gestellt wurden.

1. Pro Person und Kategorie: Mittelwert der zugehörigen Items vor dem Material (t1, `xx01_`) und nach dem Material (t2, `xx02_`).
2. Delta = **post − pre** (t2 − t1), pro Person und Kategorie.
3. Über alle Personen: Mittelwert und Standardabweichung der Deltas (Stichproben-SD, n−1), zusätzlich Min und Max.

**Kategorien (7):**

| Konstrukt | Kategorie | Items |
|---|---|---|
| Mental Model | Functions | 11, 12, 14, 16, 17, 18, 19, 20, 23 |
| Mental Model | Limitations | 6, 9, 10, 13, 15, 21, 22, 24 |
| Mental Model | Operations | 25, 26, 27 |
| Acceptance | Usefulness | 1, 3, 5, 7, 9 |
| Acceptance | Satisfaction | 2, 4, 6, 8 |
| Trust | Trust | 6–12 (TR_12 vorläufig, Rafas Bestätigung steht aus) |
| Trust | Distrust | 1–5 |

MM-Items 01–05, 07, 08 gehören zu keiner Kategorie und werden nicht ausgewertet.

## 2. Abgleich mit der bestehenden Auswertung
- Die Methode `person_score` in `analysis.py` bildete schon das Personen-Mittel je Kategorie, getrennt für t1 und t2. Das Mittel der Deltas war dort bereits als `delta_M` enthalten.
- **Neu** ist die SD, Min und Max der Personen-Deltas. Die SD von t1 und t2 getrennt ist nicht dasselbe wie die SD der gepaarten Differenz.
- Die Methode `item_aggregate` (Mittel der Item-SDs) passt nicht zum neuen Ansatz und wird dafür nicht verwendet.

## 3. Abgestimmte Entscheidungen
- Auswertung entlang der drei Forschungsfragen:
  - **RQ1:** Wie verändern sich Mental Model, Trust und Acceptance nach dem Material?
  - **RQ2:** Wie unterscheiden sich die Veränderungen zwischen den 4 Material-Varianten (Gruppen)?
  - **RQ3:** Wie unterscheiden sie sich zwischen Handbook (Manual) und Video innerhalb jeder Variante?
- Vorzeichen bleibt unverändert, auch bei Distrust: ein positives Delta bedeutet dort **mehr** Distrust (weniger Vertrauen).
- Rein deskriptiv, keine Signifikanztests.
- Die Zellen Gruppe × Material haben nur n = 2 bis 5. Dort ist die SD kaum aussagekräftig.

## 4. Verarbeitung der Daten
Eingabe ist `output/data_clean.csv` (N = 30, aus `preprocessing.py`). Die Umkodierungen sind schon erledigt: `MM_06` umgekehrt, AC auf −2…+2 umgerechnet.

1. **`analysis.py`**: `person_delta()` bildet pro Person das Kategorie-Mittel für t2 und t1 und zieht ab. `export_delta()` berechnet daraus pro Schnitt und Kategorie n, M_before, M_after, M_delta, SD_delta, Min_delta, Max_delta.
   - Schnitte: gesamt, pro Gruppe, pro Material, pro Gruppe × Material.
   - Ausgabe: `output/Auswertung_Delta.csv` (105 Zeilen = 15 Schnitte × 7 Kategorien).
2. **`visualization.py`**: Plots direkt aus denselben Deltas (gleiche Funktion `person_delta`).
3. **Cross-Check:** Alle 105 Zeilen wurden unabhängig aus den Rohspalten (inklusive eigener Umkodierung von `MM_06` und AC) nachgerechnet, **0 Abweichungen**. Die Zuordnung `RG01` → Gruppe und Material wurde ebenfalls geprüft. Die Delta-Mittel stimmen mit `delta_M` aus `results_descriptive.csv` überein.

## 5. Plots (`output/plots/`, alle als SVG)
- **Darstellung:** Mean = großer gefüllter Marker mit schwarzem Rand, ±SD als Whisker. Jede Person ist eine kleine hohle Raute mit leichtem Jitter. Das sind alle Einzelwerte, keine Ausreißer. Y-Achse: „Delta (post-pre)“, Nulllinie, graue vertikale Trennlinien zwischen den Kategorien.
- `delta_groups_mm.svg`, `delta_groups_ac.svg`, `delta_groups_tr.svg` (RQ1/RQ2): je Konstrukt eine Datei, Titel „Change in …“, die 4 Material Variants nebeneinander, Manual und Video zusammengefasst.
- `delta_media_mm.svg`, `delta_media_ac.svg`, `delta_media_tr.svg` (RQ3): je Konstrukt eine Datei mit 2×2 Subplots (Material Variant 1–4), Handbook (blau, Punkt) gegen Video (rot, Quadrat), gemeinsame Y-Achse. Die Legende nennt n pro Variante und Medium.
- `delta_heatmap.svg` (zweite Version): Mittel-Delta pro Kategorie, Zeilen = 4 Material Variants und 8 Variant × Medium, Farbe pro Spalte um 0 skaliert (rot = Anstieg, blau = Rückgang, bei Distrust also rot = mehr Distrust).

## 6. Ergebnis gesamt (N = 30, Mittel-Delta post − pre)
| Kategorie | Delta M | Delta SD |
|---|---|---|
| MM Functions | +0,126 | 0,541 |
| MM Limitations | +0,408 | 1,184 |
| MM Operations | +0,233 | 0,723 |
| AC Usefulness | −0,053 | 0,452 |
| AC Satisfaction | +0,042 | 0,704 |
| TR Trust | +0,329 | 0,708 |
| TR Distrust | −0,067 | 0,994 |

Nur beschreibend: Im Mittel steigen alle MM-Kategorien und Trust leicht. Acceptance und Distrust bleiben nahezu unverändert. Die SDs sind teils größer als die Mittelwerte.

## 7. Offen
- Rafas Bestätigung: `TR_12` in Trust, Ausschluss der MM-Items ohne Kategorie, Stichproben-SD (n−1).
- Ältere Plots (Spaghetti, Boxplot) heißen weiterhin „Manual“ und „Group N“. Nur die Delta-Plots nutzen „Handbook“ und „Material Variant N“.
