# Stand
## Was läuft
- **Rumpf, Raumplan**: 1059 Räume auf zehn Decks aus Werftriss und Shipbuilder-Plänen, eingerichtet mit rund 13 400 Gegenständen, davon etwa 6500 lose.
- **Kollision**: Fahrdynamik und Kontakt mit dem Eis ergeben die Leckflächen je Abteilung. Ein anderer Ruderbefehl ergibt andere Schäden, auch einen Fehlschuss oder Frontalstoß.
- **Flutung**: 81 Knoten im Kern, darunter Verteilung auf Räume durch Türen, Ritzen, Treppen. Türen klemmen ab 0,35 m Druckunterschied.
- **Untergang**: Bruch nach 155 min, Heck fort nach 158 min (Vorgabe 160 ± 10 %).
- **Einrichtung**: Starrkörper mit Auftrieb; rutscht ab etwa 20 Grad, Holz schwimmt auf.
- **Nacht**: Eis auf dem Welldeck, Dampf, acht Raketen, Boote nach historischer Reihenfolge, Licht bis zum Bruch, Klang nach Ort und Wasserstand.
- **Spielgerüst**: zehn Rollen, Freischaltung, Anzeige, Atem und Wärme, Speicherstand.

## Zuletzt geprüft
| Prüfung | Ergebnis |
|---|---|
| Simulationskern (`test.sh`) | kein Fehler |
| Türen | 1111 von 1114 passierbar; drei auf dem F-Deck klemmen an Nachbartüren, die Räume sind anders erreichbar |
| Treppen und Leitern | 82 von 82 begangen |
| Bildrate bei 2560x1440 (RTX 5090, ohne Fenster, vier Orte) | 6,5 bis 7,2 ms je Bild |
| `setup.sh` in frischem Klon (Texturen vorab kopiert) | 3 min 17 s, danach startet das Spiel |
| Rollen, Ziellogik (Teleport) | alle zehn abschließbar |
| Rollen, Fußweg (Rechnung mit steigendem Wasser) | aus jedem Startraum rechtzeitig lösbar |

**Nicht geprüft:** Kein Mensch hat bisher einen Durchgang gespielt. Steuerungsgefühl, Schwierigkeit und Klangmischung sind ungetestet; die Anzeige ist nur auf Testbildern (`-hudtest`) geprüft; die Klänge laden und laufen, abgehört hat sie niemand. Der Download der Texturen durch `setup.sh` wurde im Klontest übersprungen.

## Bekannte Schwächen
- Trimm zwischen Minute 100 und 145 um 0,5 bis 2,5 Grad unter den Zeugenwerten; beim Bruch 9 statt etwa 14 bis 17 Grad.
- Backbordneigung nur etwa 1,5 Grad statt bis zu 10. Keine eingeschlossene Luft.
- Das Kontaktmodell liefert für Vorpiek und Kesselraum 5 kein Leck; diese beiden kleinen Lecks sind gesetzt.
- Kabinen sind gleichmäßig geteilte Rechtecke; Kohlenbunker sind keine eigenen Räume.
- Keine Menschen an Bord, auch nicht in den Booten. Die Fristen der Rollen sind großzügig.

## Wiederaufnahme
`Tools/all.sh [mat]` erzeugt und importiert alles neu (vorher `gen_rooms.py`, falls der Plan sich ändert), `Tools/ue_build.sh` baut den Code, `Tools/roomshot.py` und `Tools/shots.sh` machen Bilder.
Schiff ruht in der Welt, Schwerkraft, Meer und Himmel kippen; nach dem Bruch ruht der Teil, auf dem der Spieler steht.
