# Titanic

Begehbare RMS Titanic in der Nacht vom 14. auf den 15. April 1912: Eisberg, Flutung Raum für Raum, Bruch und Untergang laufen als Physik, nicht als Animation. Gedacht als Umgebung für ein Roguelite. Unreal Engine 5.9, C++, alles aus Daten erzeugt.

![Übersicht](docs/bilder/uebersicht.jpg)

## Starten
Voraussetzung: Linux, Unreal 5.9 (`UE_ROOT`, Vorgabe `~/UnrealEngine`), `g++`, `python3` mit `numpy`, `scipy`, `Pillow`, Blender ab 4.2 (kleidet die Menschen an; ohne Blender bleibt das Schiff leer), Grafikkarte mit Raytracing.

```bash
Tools/setup.sh                      # einmalig: Texturen (CC0), Geometrie, Klänge, Bau, Import
Tools/play.sh                       # eine zufällige Rolle spielen
Tools/play.sh -role=heizer -seed=5  # bestimmte Rolle, wiederholbar
Tools/play.sh -free                 # nur umsehen, ohne Aufgabe; Beginn eine Minute vor dem Eisberg
Tools/play.sh -t=100 -at=E:scotland_road   # Minute 100 nach dem Aufprall, bestimmter Raum
Tools/play.sh -free -lead=28        # Ruder 28 statt 25 s vor dem Berg; -turn=0 hält Kurs
```
WASD gehen, Umschalt laufen, E benutzen (die Anzeige sagt, was E gerade bewirkt), F Lampe, L Licht im Raum, Leertaste springen und auftauchen, Strg ducken, T Zeit raffen.

## Rollen
`Data/runs.json` beschreibt zehn Rollen mit Startraum, Startzeit und Zielen (Heizer, Auswanderer, Steward, Postbeamter, Reisende der ersten Klasse, Funker, Ingenieur, blinder Passagier, Bäcker, Wachoffizier). Neue Rollen brauchen nur einen Eintrag dort. Vier sind von Anfang an offen, die übrigen nach ein bis drei geretteten Nächten.

## Prüfen
```bash
Tools/test.sh                                              # Simulationskern und Raumplan, ohne Unreal
Tools/walk.sh                                              # Kapsel durch alle Türen, Läufer von Tür zu Tür über alle Treppen und Leitern, auf und ab
Tools/explore.sh                                           # läuft das ganze Schiff zu Fuß ab: welche Räume sind erreichbar, was steht im Weg
Tools/look.sh 1 cab1@C#5 lounge smoking_room               # Bilder von Räumen (Minute, Raum@Deck#Nummer) nach build/look1.jpg, look2.jpg
python3 Tools/faces.py 20 12 && EXTRA=-folklook Tools/look.sh 20   # Gesichter aus Gesprächsabstand, alle sehen in die Kamera
python3 Tools/folkclash.py                                 # wer steckt in Möbeln, Treppen oder Wänden?
python3 Tools/gallery.py bell camel steering_engine        # Kontaktabzug einzelner Gegenstände nach build/gallery/sheet.jpg
python3 Tools/empty.py                                     # Räume mit wenig Einrichtung
python3 Tools/cells.py 91                                  # begehbare Zellen um einen Raum, nach explore.sh
Tools/shots.sh build/none.txt -runtest                     # Ziellogik aller Rollen, per Teleport
Tools/shots.sh build/none.txt -waterdump=$PWD/build/water.txt && python3 Tools/routes.py build/water.txt   # sind die Ziele zu Fuß rechtzeitig erreichbar?
```

- Entwurf: [docs/DESIGN.md](docs/DESIGN.md), Stand und bekannte Schwächen: [docs/STATUS.md](docs/STATUS.md), Quellen: [docs/research](docs/research)
- Texturen: ambientCG (CC0); Gemälde: Cleveland Museum of Art, Open Access (CC0); Körper, Gesichter, Haare und Schuhe der Menschen: MakeHuman (CC0); Sternörter und Helligkeiten: Yale Bright Star Catalogue, 5. Auflage (Hoffleit und Warren, 1991). Geometrie, Klänge und Code sind eigene Arbeit.
