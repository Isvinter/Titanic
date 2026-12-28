# Titanic – Entwurf

## Ziel
Begehbare, möglichst akkurate Titanic (14./15.04.1912) als Umgebung für ein späteres Roguelite:
wechselnde Startpunkte und Ziele, das Sinken ist die Uhr. Zielhardware: 7950X3D, RTX 5090, Ubuntu.

## Vom Nutzer entschieden
- Umfang A: ganzes Schiff begehbar, komplette Flutung; wenige Schauplätze aufwendig, Rest schlichter.
- Sinkdauer 2 h 40 min +/- 10 % (144-176 min).
- Umsetzung ist freigestellt; Unreal und Blender dürfen genutzt werden.

## Betrachtete Wege
1. **Unreal 5.9 + C++, prozedural aus Daten (gewählt)**: Nanite/Lumen/Chaos vorhanden, Schiff reproduzierbar.
2. Eigene Engine: volle Kontrolle, aber Renderer/Physik verschlingen das Budget.
3. Alles in Blender modellieren: gute Einzelräume, aber hunderte Kabinen nicht wartbar.

## Eigene Festlegungen
- **SimCore** ist reines C++17 ohne Unreal: Hydrostatik, Flutungsnetz, Bruch. Headless testbar und
  schneller als Echtzeit, daher billig kalibrierbar. Unreal bindet dieselben Quellen ein.
- **Eine Datenquelle**: `Data/` (Rumpf, Decks, Schotten, Räume, Öffnungen) speist Simulation und Geometrie.
- **Schiff ruht in der Welt**, Schwerkraft, Meer und Himmel kippen. Gelenke und Stapel bleiben stabil und
  die Geometrie darf statisch sein. Nach dem Bruch ruht der Teil, auf dem der Spieler ist.
- **Flutung**: Räume als Knoten, Türen/Treppen/Schottoberkanten/Lecks als Öffnungen (Torricelli),
  Wasserstand je Raum als weltwaagerechte Ebene. Keine Strömungssimulation (CFD).
- **Einrichtung**: nahe am Spieler volle Starrkörperphysik samt Auftrieb, weiter weg schlafend.
- Einheiten: Meter, Tonnen, Sekunden. x nach vorn ab Hauptspant, y nach Steuerbord, z ab Kiel.

## Nicht-Ziele (vorerst)
Fertiges Spiel, KI-Passagiere mit Verhalten, durchgehender Photorealismus in jeder Kabine.

## Reihenfolge
1. SimCore mit Tests, Kalibrierung  2. Raumplan aller Decks  3. Unreal-Projekt, Rumpf und Decks begehbar
4. Wasser und Physik im Schiff  5. Eisberg  6. Schauplätze, Material, Licht  7. Lauf-Gerüst (Start, Ziel, Uhr)
