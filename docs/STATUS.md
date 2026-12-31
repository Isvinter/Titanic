# Stand
## Was läuft
- **Rumpf, Raumplan**: 1321 Räume auf zehn Decks aus Werftriss und Shipbuilder-Plänen, mit Innenkabinen und Stichgängen. Eingerichtet mit rund 28 000 Gegenständen aus 353 Arten, dazu Emailleschilder, Bilder und Deckspläne. Rundes Heck nach den Plänen von 1911.
- **Kollision**: Fahrdynamik und Kontakt mit dem Eis ergeben die Leckflächen je Abteilung. Ein anderer Ruderbefehl ergibt andere Schäden, auch einen Fehlschuss oder Frontalstoß.
- **Flutung**: 81 Knoten im Kern, darunter Verteilung auf Räume durch Türen, Ritzen, Treppen. Türen klemmen ab 0,35 m Druckunterschied.
- **Untergang**: Bruch nach 155 min, Heck fort nach 158 min (Vorgabe 160 ± 10 %).
- **Einrichtung**: Starrkörper mit Auftrieb; rutscht ab etwa 20 Grad, Holz schwimmt auf.
- **Maschinen**: Kurbeln, Pleuel, Kreuzköpfe, Schieber, Wellen und Dynamos laufen mit der Drehzahl, die die Brücke befiehlt; die genauen Befehle jener Nacht sind umstritten.
- **Muster**: Linoleum, Teppiche, Tapeten, Seide und Stuckdecken sind eigene Entwürfe im Stil der Zeit (`Tools/gen_pat.py`), keine Kopien der Originale.
- **Wege**: alle Treppen führen von Tür zu Tür, zu den offenen Decks führen Außentreppen; Leitern enden auf festem Boden.
- **Wasser**: durchsichtig, Licht und Sicht nehmen mit der Tiefe ab.
- **Nacht**: Eis auf dem Welldeck, Dampf, acht Raketen, Boote nach historischer Reihenfolge, Licht bis zum Bruch, Klang nach Ort und Wasserstand.
- **Boote**: Davits schwenken aus, Taljen laufen, Insassen steigen ein, wenn niemand hinsieht, danach wird gerudert.
- **Bruch**: beide Bruchenden zeigen verbogene Platten, Trägerstümpfe, hängende Kabel und Rohre.
- **Technik unter Deck**: Rohre, Kabelbahnen, Lüftungskanäle, Kilroy-Anzeiger, Kesselraumtelegrafen, Aschejektoren.
- **Spielgerüst**: zehn Rollen, Freischaltung, Anzeige, Atem und Wärme, Speicherstand.

## Zuletzt geprüft
| Prüfung | Ergebnis |
|---|---|
| Simulationskern (`test.sh`) | kein Fehler |
| Türen (`walk.sh`) | 1273 von 1273 passierbar |
| Treppen und Leitern (`walk.sh`) | 147 von 147 Läufen begangen, Treppen in beide Richtungen, Leitern hinauf |
| Räume zu Fuß (`explore.sh`) | 1277 von 1279 erreichbar; zwei Kabinen auf dem G-Deck unter der schrägen Bordwand sind sehr eng |
| Bildrate bei 2560x1440 (RTX 5090, ohne Fenster, 10 Orte, Minute 2 und 40) | 5,4 bis 6,6 ms je Bild |
| `setup.sh` in frischem Klon (Texturen vorab kopiert; Stand PR 5, seither nicht wiederholt) | 3 min 17 s, danach startet das Spiel |
| Rollen, Ziellogik (Teleport) | alle zehn abschließbar |
| Rollen, Fußweg (Rechnung mit steigendem Wasser) | aus jedem Startraum rechtzeitig lösbar |

**Nicht geprüft:** Kein Mensch hat bisher einen Durchgang gespielt. Steuerungsgefühl, Schwierigkeit und Klangmischung sind ungetestet; die Anzeige samt Hinweisen (Tür, Leiter, Boot) ist nur auf Testbildern geprüft; die Klänge laden und laufen, abgehört hat sie niemand. Der Download der Texturen durch `setup.sh` wurde im Klontest übersprungen.

## Bekannte Schwächen
- Trimm zwischen Minute 100 und 145 um 0,5 bis 2,5 Grad unter den Zeugenwerten; beim Bruch 9 statt etwa 14 bis 17 Grad.
- Backbordneigung nur etwa 1,5 Grad statt bis zu 10. Keine eingeschlossene Luft.
- Das Kontaktmodell liefert für Vorpiek und Kesselraum 5 kein Leck; diese beiden kleinen Lecks sind gesetzt.
- Kabinen sind Rechtecke, nicht Kabine für Kabine nach Plan; Kohlenbunker sind keine eigenen Räume.
- Menschen gibt es nur in den Rettungsbooten, sonst ist das Schiff leer. Die Fristen der Rollen sind großzügig.

## Wiederaufnahme
`Tools/all.sh [mat]` erzeugt und importiert alles neu (vorher `gen_rooms.py`, falls der Plan sich ändert), `Tools/ue_build.sh` baut den Code, `Tools/roomshot.py` und `Tools/shots.sh` machen Bilder.
Schiff ruht in der Welt, Schwerkraft, Meer und Himmel kippen; nach dem Bruch ruht der Teil, auf dem der Spieler steht.
