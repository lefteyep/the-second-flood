# Balance-Vorschlag R1 (23.12.2026)
Gemessen, NICHT übernommen, von Paulo nicht freigegeben. Je 200 Partien mit 1, 2 und 3 Spielern je Team, nur Computergegner auf Normal. R1 ist der beste von etwa 15 Versuchen mit denselben Startzahlen, eine Gegenprobe mit neuen fehlt.

| Tabelle | Zeile | Spalte | Alt | Neu |
|---|---|---|---|---|
| abilities | HE_StormMage,Q Frostkreis | Amount1 / AmountPerLevel / Radius | 105 / 30 / 5 | 50 / 12 / 4 |
| abilities | HE_StormMage,W Kettenblitz | Amount1 / AmountPerLevel | 85 / 22 | 60 / 15 |
| abilities | HE_WarPriest,Q Heilwelle | Amount1 / AmountPerLevel | 110 / 35 | 80 / 25 |
| abilities | HE_Gaoler,Q Kettenwurf | Cooldown | 12 | 8 |
| abilities | HE_GraveKing,Q Grabsteinwurf | Radius | 3.5 | 3 |
| heroes | HE_Mourner | Health / Damage | 810 / 46 | 950 / 60 |
| units | HU_RuneGuard | Range | 5.0 | 3.5 |
| units | UN_GraveGuard | Health | 416 | 436 |
| units | EL_ThornWeaver | Damage | 50 | 60 |

Neue Regel (im Probe-Code heißt sie `group`, bei beiden 1):
- Fernschuss (HE_Huntress,Q) trifft zusätzlich alle gegnerischen Soldaten auf seiner Linie mit vollem Schaden.
- Kettenwurf (HE_Gaoler,Q) trifft, wenn der Haken einen Gegner erwischt, zusätzlich alle anderen gegnerischen Soldaten im Umkreis von 4 m um Morrin.
- Der Computergegner nutzt beide auch gegen Gruppen. Code: `A.group` in trial_FootmenCore.cpp.txt.

Siege in Prozent mit R1 (25 = gleich; Schwankung etwa 6 je Volk, 10 je Held), 1 / 2 / 3 je Team:
Menschen 21.0 / 28.0 / 29.5, Orcs 25.5 / 24.5 / 27.0, Elfen 34.0 / 18.0 / 21.0, Untote 19.5 / 29.5 / 22.5. Mittlere Dauer 26.5 / 28.8 / 29.6 min.
Noch schief: Morrin 11.9 / 15.6 / 13.8, Maelis 34.7 / 10.4 / 13.5, Thessar allein 40.7, Hadrek zu zweit 45.9, Urmok allein 11.7, Shezra gewinnt 91 % der Zweikämpfe (R1 selbst nicht im Zweikampf gemessen).
Am besten belegt: Frostkreis schwächer (Orvell 80 auf 52 %) und die neue Regel für Sunnive.
