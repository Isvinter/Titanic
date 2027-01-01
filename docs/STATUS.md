# Stand
## Was läuft
- **Rumpf, Raumplan**: 1360 Räume auf zehn Decks aus Werftriss und Shipbuilder-Plänen, mit Innenkabinen und Stichgängen. Eingerichtet mit rund 32 800 Gegenständen aus 560 Arten, dazu Emailleschilder auf allen Decks, Bilder, Deckspläne und Bleiglasfenster vor den Bullaugen. Friseursalon, Funkraum mit Abstimmer, Magnetdetektor, Induktor und Funkenstrecke, Kommandobrücke mit Steuerhaus, offener Fensterfront und Nocken, Toilettenkabinen. Alle Uhren laufen nach Bordzeit. Rundes Heck nach den Plänen von 1911.
- **Kollision**: Fahrdynamik und Kontakt mit dem Eis ergeben die Leckflächen je Abteilung. Ein anderer Ruderbefehl ergibt andere Schäden, auch einen Fehlschuss oder Frontalstoß.
- **Flutung**: 83 Knoten im Kern, darunter Verteilung auf Räume durch Türen, Ritzen, Treppen. Türen klemmen ab 0,35 m Druckunterschied.
- **Untergang**: Bruch nach 155 min, Heck fort nach 159 min (Vorgabe 160 ± 10 %). Schlagseite erst 3,5 Grad nach Steuerbord, ab Minute 60 nach Backbord bis 7 Grad. Das Heck sackt nach dem Bruch zurück, richtet sich auf und legt sich dabei bis 50 Grad nach Backbord; der Bug gleitet aufrecht und schräg in die Tiefe.
- **Schornsteine**: stürzen, wenn das Wasser den Fuß erreicht, der Rumpf daneben reißt oder die Neigung zu groß wird, in Richtung der Schwerkraft; sie können den Spieler erschlagen.
- **Einrichtung**: Starrkörper mit Auftrieb; rutscht ab etwa 20 Grad, Holz schwimmt auf. Lose Möbel haben gestufte Kollisionskörper, damit Dinge auf Sitzflächen liegen bleiben.
- **Möbel und Hausrat**: Sofas, Sessel und Stühle mit Knopfheftung, Keder und Ziernägeln; Betten mit Laken, Kissen und Decke, gemacht oder verlassen; Tischdecken mit Faltenwurf, Bücherschränke, Flaschen, beschriftete Koffer, Kisten, Gepäckstapel und Postsäcke. In den Rahmen hängen siebzehn Gemälde aus dem CC0-Bestand des Cleveland Museum of Art; welche Bilder wirklich in den Kabinen hingen, ist nicht überliefert. Schränke, Waschtische und Schreibtische sind aus Brettern, Füllungen und Profilen gebaut (`Tools/cabinet.py`), Waschbecken, Wannen, Heizöfen, Bänke, Kamine und Klaviere in `Tools/fittings.py`, Brücke, Küchen, Turnraum und Hospital in `Tools/workplaces.py`. Alle Modelllisten stehen in `Tools/catalog.py`. Häufige Dinge kommen in mehreren Ausführungen vor (`VAR` in `Tools/furnish.py`). Stiefel, Mäntel, Putto und Uhrenfiguren entstehen aus Abstandsfunktionen (`Tools/sculpt.py`).
- **Betriebsräume**: Werkstatt mit Vorgelegen, Drehbänken, Bohrmaschine und Schleifbock; Maschinenräume mit Ventilkästen, Öltanks und Siebtöpfen; Hospital und Operationsraum mit weißen Möbeln (`Tools/plant.py`); Anrichten mit Wasserbad, Kaffeemaschinen, Tellerregalen, Eierkocher, Messerputz- und Aufschnittmaschine (`Tools/servery.py`). Ersatzteile und Werkzeug für die Maschinisten: Lagerschalen, Kolbenringe, Bolzen, Ventilspindeln, Ventile, Ölfässer, Flaschenzüge (`Tools/spares.py`). Bauform nach Geräten der Zeit, nicht nach Belegen für dieses Schiff.
- **Freizeit**: Schwimmbad mit Marmorrand und Messinggeländer, Squashhalle mit Ahornboden und Ballspuren, Efeu in den Cafés (`Tools/recreation.py`), Globus mit einer Weltkarte von 1912 (`Tools/gen_globe.py`). Der Aufzugschacht ist getäfelt und hat drei Scherengitter.
- **Gebrauchsspuren**: Kratzer, Flecken, Ölfilm an Maschinen und verschraubte Flurplatten im Grundmaterial.
- **Gedrucktes**: Bordzeitung, Speisekarten vom 14. April, Briefe, Funktelegramme mit Eiswarnungen, Logbuch, Kalender, Noten, Zifferblatt des Maschinentelegrafen und Kompassrose sind lesbar (`Tools/gen_papers.py`). Speisekarten und Eiswarnungen folgen den historischen Texten, Zeitung und Briefe sind erfunden.
- **Stahl und Planken**: genietete Schotten und verlegte Decksplanken mit eigenen Texturen; Rettungsboote in Klinkerbauweise mit Namen.
- **Maschinen**: Kurbeln, Pleuel, Kreuzköpfe, Schieber, Wellen und Dynamos laufen mit der Drehzahl, die die Brücke befiehlt; die genauen Befehle jener Nacht sind umstritten.
- **Dampf und Gischt**: Nach dem Stopp blasen die Kessel rund 50 Minuten lang sichtbar Dampf über die drei vorderen Schornsteine ab; stürzende Schornsteine werfen Fontänen auf, an schnell sinkenden Deckskanten schäumt das Wasser, im Freien ist der Atem zu sehen (`TitanicAir.cpp`).
- **Oberdeck**: genietete Schornsteine mit Dampfpfeifen und Abspannung bis auf Deck oder Dach, Wellenbrecher, Engelhardt-Faltboote, Ankerkette mit Stegen (`Tools/heavy.py`).
- **Kessel**: gewellte Flammrohre mit Glut hinter den Feuertüren; die Feuer brennen unabhängig vom Strom und erlöschen erst im Wasser.
- **Muster**: Linoleum, Teppiche, Tapeten, Seide und Stuckdecken sind eigene Entwürfe im Stil der Zeit (`Tools/gen_pat.py`), keine Kopien der Originale.
- **Wege**: alle Treppen führen von Tür zu Tür, zu den offenen Decks führen Außentreppen; Leitern enden auf festem Boden. Auch die Achterbrücke und das Krähennest (Leiter im Inneren des Vormasts) sind begehbar.
- **Wasser**: durchsichtig, Licht und Sicht nehmen mit der Tiefe ab.
- **Spiegel**: zeigen den Raum mit richtigem Licht statt aus dem groben Zwischenspeicher; das kostet rund 5 ms je Bild.
- **Nacht**: Eis auf dem Welldeck, Dampf, acht Raketen, Boote nach historischer Reihenfolge, Licht bis zum Bruch, Klang nach Ort und Wasserstand.
- **Boote**: Davits schwenken aus, Taljen laufen, Insassen steigen ein, wenn niemand hinsieht, danach wird gerudert.
- **Bruch**: beide Bruchenden zeigen verbogene Platten, Trägerstümpfe, hängende Kabel und Rohre.
- **Technik unter Deck**: Rohre, Kabelbahnen, Lüftungskanäle, Kilroy-Anzeiger, Kesselraumtelegrafen, Aschejektoren.
- **Menschen an Bord**: 60 Figuren in Kleidung von 1912, rund 1 170 Auftritte stehender und sitzender Leute, dazu rund 280 Gehende, mit den Schlafenden bis zu 860 Menschen gleichzeitig. Körper, Gesichter und Haare kommen aus dem CC0-Bestand von MakeHuman; die Kleider fallen im Stofflöser von Blender um die jeweilige Haltung (`Tools/folk*.py`). Wer wann wo ist, folgt den Schilderungen der Nacht (`Tools/gen_folk.py`): Kartenspieler im Rauchsalon, Heizer vor den Feuern, Stewards in den Gängen, Gruppen an den Booten, die Kapelle erst in der Halle, dann auf dem Bootsdeck, am Ende das Gedränge achtern. Niemand ist einer wirklichen Person nachgebildet. Die Leute stehen auch bei Schlagseite lotrecht, atmen, sehen den Spieler an, weichen Wasser und steilem Deck; gegangen wird mit bewegten Beinen und schwingendem Saum im Material, hin und her auf freien Linien (`TitanicFolk.cpp`).
- **Schlafende und dunkle Kabinen**: Um 23.40 Uhr liegen rund 610 Menschen in ihren Betten (`folk_cast.py`, 25 Figuren; die Decke fällt im Stofflöser über den liegenden Körper). In ihren knapp 300 Kabinen ist das Licht aus. Nach Klasse und Lage wachen sie zwischen Minute 2 und 52 auf, dann brennt Licht und die Decke liegt zurückgeschlagen da (`bed_sim.py`, 14 gerechnete Formen). Mit **L** schaltet man das Licht in kleinen Räumen; wer geweckt wird, steht auf. Die Stewardrolle weckt jetzt wirkliche Schläfer.
- **Sternhimmel jener Nacht**: 8 751 Sterne des Yale-Katalogs am richtigen Ort für 41,8° Nord, 50° West, dazu Planeten und Milchstraße (`gen_stars.py`, `--sky` druckt Azimut und Höhe). Jupiter steht beim Aufprall 6° hoch im Südosten, in den folgenden Stunden geht im Osten die Milchstraße auf. Die Himmelskugel dreht sich mit der Zeit; das Schiff schwingt nach dem Stillstand mit dem Bug nach Norden (Zeitverlauf geschätzt). Die helleren Sterne spiegeln sich im Meer, das Schiff verdeckt ihre Spiegelbilder.
- **Fenster mit Raumlicht**: Jedes Bullauge kennt seinen Raum: dunkel, solange dort geschlafen wird, sonst verschieden hell oder mit zugezogenem Vorhang; überflutete Räume leuchten unter Wasser, bis die Lampen ausgehen.
- **Bullaugen**: 654 runde Fenster mit Messingflansch, Scharnier und Flügelmuttern (`scuttles.py`), 38 davon stehen offen oder angelehnt. Innenrahmen und Laibungen aller Fenster waren bis dahin verkehrt herum und deshalb unsichtbar.
- **Wasserdichte Türen**: 19 Schiebeschotte laufen auf Schienen vor dem Schott, mit Getriebe und Welle zum Deck darüber; 11 Fallschotte auf dem Tankdeck hängen in Führungen. Die 22 Schotte zwischen schmalen Gängen und zwei im Tunnel verschwinden weiter in einer Tasche in der Wand.
- **Treppen**: Haupttreppen mit Brüstung um die Podeste und Täfelung darunter, zweite Klasse mit gedrechselten Geländern und Pfosten, die das Podest tragen; an jeder Öffnung ist die Dicke des Decks zu sehen.
- **Außenhaut**: Steven und Heck folgen jetzt auf jeder Höhe dem Profil, statt zu stufen; die mittlere Schraube dreht im Schraubenfenster vor dem Rudersteven. Name und Heimathafen, Tiefgangsmarken, Buganker in ihren Klüsen (`marks.py`). Buchstabenhöhe 18 und 12 Zoll nach Forumsangaben zum Takelriss; Schriftschnitt, genaue Lage und arabische statt römischer Ziffern sind angenommen.
- **Hallen um die großen Treppen**: Sitzgruppen und Sofas in Blau, Palmen in erhöhten Haltern, Eichenpfeiler und Eichenbalken, über den Podesten von B bis E je ein Ölgemälde statt der Uhr, das Klavier auf dem Bootsdeck, das achtere Foyer auf B weiß getäfelt mit Korbmöbeln. Grundlage ist der Wikipedia-Artikel „Grand Staircase of the Titanic“, nicht die Bauzeichnung. Form der Möbel, Zahl und Ort der Gruppen, das Fliesenmuster (60 cm) und die Motive der Gemälde sind angenommen.
- **Promenade auf dem A-Deck**: vorn auf 198 Fuß je Seite mit Fenstern geschlossen, wie es die Vermessungsurkunde der Titanic angibt (nach Mark Chirnside); zwei Fenster je Feld, ihre Größe und die Kurbeln sind angenommen. Einige stehen offen.
- **Gangway-Türen**: drei Paar Pforten in der Bordwand, in der ersten und zweiten Klasse hinter schmiedeeisernen Gittern (`gangway.py`). Zahl und Lage richten sich nach dem Raumplan, nicht nach einer Aufnahme des Schiffs; sie lassen sich nicht öffnen.
- **Prüflicht**: `Tools/shots.sh liste.txt -sun=-130` beleuchtet das Schiff von außen wie bei Tag. Im Spiel bleibt es Nacht.
- **Musik und Stimmen**: Die Kapelle spielt den Donauwalzer, zuletzt „Näher, mein Gott, zu dir“ (Melodie Bethany; welche Weise es wirklich war, ist umstritten). Beides ist aus eigenen synthetischen Streichern gesetzt (`Tools/gen_music.py`). In der Nähe von Menschen ist leises Reden ohne verständliche Worte zu hören, ein stürzender Schornstein schlägt hörbar ins Wasser.
- **Spielgerüst**: zehn Rollen, Freischaltung, Anzeige, Atem und Wärme, Speicherstand.

## Zuletzt geprüft
| Prüfung | Ergebnis |
|---|---|
| Simulationskern (`test.sh`) | kein Fehler |
| Türen (`walk.sh`) | 1294 von 1294 passierbar |
| Treppen und Leitern (`walk.sh`) | 148 von 148 Läufen begangen, Treppen in beide Richtungen, Leitern hinauf |
| Einrichtung unter dem A-Deck gegen die Außenhaut (`poke.py`) | 29 374 Stücke, keines ragt durch die Bordwand |
| Wände, Böden und Rohre gegen die Außenhaut (`outside.py`) | 4 Dreiecke stehen bis 5 mm vor, der Rest liegt dahinter; vorher stachen am Bug ganze Wandstreifen durch |
| Gegenstände ineinander (`clash.py`) | 162 Paare überdecken sich zu mehr als 12 %, meist Karaffe am Waschtisch, Vorhang vor dem Bullauge, Trennwände von Waschkabinen und Kohlen im Haufen |
| Fehlende Flächen (`holes.py`, 400 000 Blicke aus Augenhöhe) | 0,4 % treffen eine Rückseite; die häufigsten Stellen sind im Bild geprüft und geschlossen |
| Räume zu Fuß (`explore.sh`) | 1317 von 1318 erreichbar; einer ist unter der schrägen Bordwand zu eng |
| Bildrate bei 2560x1440 (RTX 5090, ohne Fenster, 10 Orte, Minute 2 und 40) | 9,8 bis 14,0 ms je Bild, mit voll beleuchteten Spiegelungen |
| `setup.sh` in frischem Klon samt allen Downloads (34 Texturen, 16 Gemälde), Stand `fd98b3f`, seither nicht wiederholt; Unreal war bereits installiert | 12 min 43 s, 972 von 972 Meshes importiert, danach startet das Spiel (zwei Testbilder) |
| Rollen, Ziellogik (Teleport) | alle zehn abschließbar |
| Rollen, Fußweg (Rechnung mit steigendem Wasser) | aus jedem Startraum rechtzeitig lösbar |

**Nicht geprüft:** Einen ganzen Durchgang hat noch niemand gespielt; ein erster kurzer Spieltest führte zu den Korrekturen an Treppen und Leitern. Steuerungsgefühl, Schwierigkeit und Klangmischung sind ungetestet; die Anzeige samt Hinweisen (Tür, Leiter, Boot) ist nur auf Testbildern geprüft; die Klänge laden und laufen, abgehört hat sie niemand. `setup.sh` lief bisher nur auf diesem einen Rechner.

## Bekannte Schwächen
- Startabstürze: Der Trace-Thread der Engine stürzte selten beim Start ab (1 von 36 Starts); alle Startskripte schalten ihn jetzt aus, danach 32 von 32 Starts mit leerem Shader-Cache ohne Fehler. Einmal stürzte außerdem der NVIDIA-Treiber beim ersten Bild ab; das ließ sich nicht nachstellen, die Ursache ist offen.
- Trimm zwischen Minute 100 und 145 um 0,5 bis 2,5 Grad unter den Zeugenwerten; beim Bruch 11,6 statt etwa 14 bis 17 Grad.
- Keine eingeschlossene Luft. Für die Sekunden nach dem Bruch (Doppelboden, Auftrieb der Aufbauten, Angriffspunkt des Widerstands) sind die Werte geschätzt; der Bug steht dabei kurz fast senkrecht, vermutlich steiler als in Wirklichkeit.
- Stürzende Schornsteine zerstören nichts, was unter ihnen steht.
- Das Kontaktmodell liefert für Vorpiek und Kesselraum 5 kein Leck; diese beiden kleinen Lecks sind gesetzt.
- Kabinen sind Rechtecke, nicht Kabine für Kabine nach Plan; Kohlenbunker sind keine eigenen Räume.
- Die Menschen haben feste Haltungen und gehen nur auf geraden Strecken innerhalb eines Raums; sie reden nicht, öffnen keine Türen, steigen keine Treppen und stürzen nicht. Wird es zu nass oder zu steil, verschwinden sie, sobald niemand hinsieht.
- Die Fristen der Rollen sind großzügig.

## Wiederaufnahme
`Tools/all.sh [mat]` erzeugt und importiert alles neu (vorher `gen_rooms.py`, falls der Plan sich ändert), `Tools/ue_build.sh` baut den Code, `Tools/roomshot.py` und `Tools/shots.sh` machen Bilder.
Schiff ruht in der Welt, Schwerkraft, Meer und Himmel kippen; nach dem Bruch ruht der Teil, auf dem der Spieler steht.
