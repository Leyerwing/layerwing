# Werkzeuge für das Flugspiel

Damit sind die Bilder in `images/spiel`, die Kacheln und der Film entstanden. Das Spiel selbst (`fliegen.html`) braucht diesen Ordner nicht.

| Ordner | Ergebnis | Aufruf |
| --- | --- | --- |
| `himmel` | `himmel-heiter`, `himmel-dramatisch`, `himmel-klar` | `gcc -O3 -march=native -ffast-math -fopenmp wolken.c -lm -o wolken`, dann je Himmel `./wolken heiter 4096 1024 heiter.raw`, zuletzt `python3 enc.py` |
| `pflanzen` | `laub`: Zweige, Blätter, Gras und Feldfrüchte. `boden`: zwölf Böden aus der Nähe. `haus`: Ansichten der Modellflughalle | erst in Blender rechnen, dann packen und zur Tafel zusammensetzen, siehe unten |
| `rauch` | `rauch`: acht Rauchballen | `gcc -O3 -march=native -ffast-math -fopenmp puff.c -lm -o puff && ./puff`, dann `python3 enc.py` |
| `modelle` | die feinen Linien an Stößen und Rudern in `data/*.json` | `python3 kanten.py bf1 busch f2 c160 vl3 vektor7`, nach jedem neuen Modell |
| `modelle` | `data/vektor7.json` aus den STL-Dateien und der `plan.json` der Konstruktion | `python3 druckteile.py <stl-Ordner> <plan.json> ../../data/vektor7.json`, dann `kanten.py vektor7`, zuletzt `druckteile.py ordnen ../../data/vektor7.json` |

Die Filme der Startseite (`index.html`), die Kacheln der Plätze und das Vorschaubild `images/fliegen/teilen.jpg` entstehen in [startfilme](startfilme/LIESMICH.md), die übrigen Standbilder in [bilder](bilder/LIESMICH.md).

## Pflanzen, Böden und Halle

Alles wird aus echten Körpern in Blender (Cycles) von vorn oder von oben gerechnet, nichts ist gemalt. Je Feld entstehen Farbe mal Verschattung, Deckung und Neigung; das Licht setzt erst das Spiel.

```
blender -b --factory-startup --python pflanzen.py -- out/pfl
blender -b --factory-startup --python packen.py -- out/pfl pflanzen.npz
python3 tafel.py pflanzen.npz ../../images/spiel
```

Genauso mit `boden3d.py` und `bodentafel.py` für die Böden und mit `haus.py` und `haustafel.py` für die Halle. `bodentafel.py` gibt am Ende die Farbachsen aus, sie stehen im Spiel in `DAX`.
Hinter dem Zielordner lassen sich einzelne Felder nennen: `boden3d.py -- out/bod acker,fels`.

Gebraucht werden Python mit numpy, Pillow, opencv-python und fonttools, Blender 5.3 und für die Filme ffmpeg und Google Chrome oder Edge.
