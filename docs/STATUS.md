# Stand (für die Wiederaufnahme nach dem Neustart)
**Fertig (alles ohne Unreal, `Tools/test.sh` prüft es):**
- Rumpf aus Werftriss: `Tools/build_hull.py` -> `Data/hull.json|txt` (`fit_hull.py` ist die Vorstufe).
- Flutungsnetz: `Tools/gen_ship.py` -> `Data/ship.txt` aus `Data/bulkheads.json` und `Data/tune.json`.
- Kalibrierung: `Tools/calibrate.py [s]` (8 Prozesse, nice) -> `Data/tune.json`. Ergebnis: Bruch 155, Untergang 158 min.
- Eisberg: `SimCore/*/IcebergCollision.*`, Lecks aus Fahrdynamik. Standardlauf nutzt die dokumentierten Leckflächen.
- Raumplan: `Tools/gen_rooms.py [bild.png]` -> `Data/rooms.json` (1059 Räume, Türen, Treppen, je Raum der Flutungsknoten).
**Als Nächstes (nach dem Neustart):** Unreal-Projekt mit C++-Modul, Rumpf und Decks aus `Data/` erzeugen.
**Git:** öffentliches Repo, Feature-Zweige mit gestapelten Pull Requests, Binärdateien über LFS.
**Bekannte Schwächen:** Trimm 100-145 min 0,5-2,5 Grad unter den Zeugenwerten; Trimm beim Bruch 9 statt ~14-17 Grad;
Backbordneigung nur ~1,5 statt bis 10 Grad; keine eingeschlossene Luft; Modell liefert für Vorpiek und KR5 kein Leck.
**Regeln:** bis zum Neustart nur leichte Last. Schiff ruht in der Welt, Schwerkraft kippt (CharacterMovement::SetGravityDirection,
Chaos FGravityForces::SetAcceleration). Unreal 5.9: ~/UnrealEngine (Installed Build).
