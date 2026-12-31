# Filme der Startseite

Alle Filme sind mit Blender (Cycles) aus den Netzen in `data/*.json` gerechnet, der Film zum Flugspiel ist im echten Spiel aufgenommen.
Jeder Film hat 60 gerechnete Bilder je Sekunde und liegt so groß vor, dass er auf einem 1440er Bildschirm Punkt für Punkt passt.

| Datei in `images/film` | Szene | Bilder | Inhalt |
| --- | --- | --- | --- |
| `auftakt-…` | `auftakt_quer`, `kopf_druck_q`, `kopf_bau_q` | 312, 252, 254 | drei Szenen: der BF1 fliegt im Gegenlicht, die Düse druckt den Flügel, die Teile finden zusammen. Umlauf 764 Bilder |
| `auftakt-hoch-…` | `auftakt_hoch`, `kopf_druck_h`, `kopf_bau_h` | 312, 252, 254 | dasselbe im Hochformat für Handys |
| `buehne-…` | `buehne_s` | 480 | BF1 im Fotolicht über dem Flusstal, Schleife von 8 s |
| `fluegel-…` | `fluegel_waechst` | 348 | der Außenflügel wächst auf der Platte |
| `bauen-…` | `bau_breit` | 330 | die Teile finden zusammen |
| `spiel-…` | `spielfilm.py` | 648 | fünf Szenen aus dem Flugspiel, eine je Flugplatz |
| `schluss-…` | `schluss_s` | 480 | hinter dem BF1 her über den Fluss in den Abend, Schleife von 8 s |

Dazu kommen die fünf Druckplatten (`platte_1` bis `platte_5`, je 150 Bilder; seit Version 3.5 kommt die Lage der Teile auf Platte 4 und 5 und der Akkuplatte aus dem privaten Netz `data/bf1-platten.json`, es liegt nicht hier) und die Fotos der anderen Modelle (`foto_busch`, `foto_f2`, `foto_c160`, `foto_vl3`, `foto_vektor64`).
Auch die Ansichten in den Datenblättern (zusammengebaut, zerlegt, Haube offen) kommen von hier: `szenen_blatt.py`, 19 Bilder in 2000 × 1375 vor demselben dunklen Grund.

## Arbeitsordner

Ein Ordner außerhalb des Projekts mit `py/` (dieser Ordner), `data/` (Kopie aus dem Hauptordner), `seite/` (Kopie der Webseite, nur für `spielfilm.py`), `log/`, `out/` und `film/seite/`.
Gerechnet wurde unter Windows mit Blender 5.3 und einer RTX 5070, je Bild etwa zwei Sekunden. Für Probebilder reicht `bpy` auf dem Prozessor:
`AUS=out/probe python3 py/lauf.py auftakt_quer 640 360 8 0,300`

`py/` muss eine echte Kopie sein, kein Verweis auf einen anderen Ordner: Die Skripte suchen die Netze in `py/../data`.
Die Netze in `data/` dieses Verzeichnisses sind nur eine leichte Außenhaut. Sobald man in ein Modell hineinsieht (Bauszenen, Druckplatten), braucht es das feine Netz, sonst sind innen schwarze Löcher zu sehen. Das feine Netz liegt nicht hier.
Am Mac den Pfad zu Blender mit `LW_BLENDER` angeben, gerechnet wird dort mit Metal.

## Ablauf

1. `schlange.py` arbeitet `schlange.json` ab: rechnet jede Szene mit `lauf.py` und macht Platz, sobald ein Spiel läuft. Das Ergebnis sind EXR-Dateien, Licht und Farbe bleiben also änderbar.
2. `seitenfilm.py <name>` entwickelt sie mit `entwickeln.py` (Glühen, Kontrast, Farbe) und schreibt mit `kodieren.py` die Größen aus `filme.json`.
   Stehen dort `szenen`, hängt `blenden.py` sie mit kurzen Überblendungen aneinander, die letzte geht in den Anfang der ersten über.
   Wann das Bild oben auf der Seite dunkel ist, steht als `nacht` bei den Filmen in `index.html`. Dann wechselt die Kopfzeile auf helle Schrift.
   Bühne und Schluss brauchen keine Überblendung: ihre Landschaft (`landschaft_s.py`) wiederholt sich in Flugrichtung genau nach einem Umlauf, Bild 480 ist gleich Bild 0.
   Welche Landschaft herauskommt, bestimmt die Zahl `saat`. `ueber` in `filme.json` blendet bei Bedarf das Ende in den Anfang über.
   Jeder Schleifenfilm ist eine halbe Sekunde länger als sein Umlauf. Diese Zeit braucht die Webseite, um ohne Ruck auf den zweiten Abspieler zu wechseln.
3. `bilder.py <name>` macht daraus die Standbilder und die kleinen Filme der Druckplatten.
4. `mobil.sh spiel,fluegel,buehne,schluss` schneidet aus den großen Filmen die Fassungen fürs Handy (`…-mobil-1296.mp4`): derselbe Ausschnitt, den das Handy zeigt, bei halber Dateigröße.
5. `seitenprobe.py chrome 2545 1300 1 0` geht im echten Browser alle Filme durch: welche Datei, wie groß, wie gleichmäßig. `seitenprobe.py edge 390 844 3 1` macht dasselbe in Handygröße.
   `laufprobe.py` misst einen einzelnen Film länger.

Im Film zum Flugspiel ist die Szene `felder` vom 26.12.2026 (Flügel des BF1 20 mm weiter hinten). Die vier anderen Szenen sind auf das Flugverhalten vom 24.12. abgestimmt, dafür `SEITE` auf eine Kopie des Stands `9aea5a4` setzen.

Die Landschaft steht in `landschaft.py` und für die Schleifen in `landschaft_s.py`, die Kamerafahrten stehen in `szenen_seite.py`, die Datenblattbilder in `szenen_blatt.py`, die übrigen Bauteile in `szenen.py`.

Seit dem 31.12.2026 stehen oben und am Seitenende statt der Filme `auftakt` und `schluss` Standbilder mit dem BF2 (`images/start`, Einstellungen `bf2_quer`, `bf2_hoch`, `bf2_schluss`, Stufe `flug2`). Die alten Filme zeigen den BF1 und werden nicht mehr abgespielt.
