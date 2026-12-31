# Werkzeuge für das Flugspiel

Damit sind die Bilder in `images/spiel`, die Kacheln und der Film entstanden. Das Spiel selbst (`fliegen.html`) braucht diesen Ordner nicht.

| Ordner | Ergebnis | Aufruf |
| --- | --- | --- |
| `himmel` | `himmel-heiter`, `himmel-dramatisch`, `himmel-klar` | `gcc -O3 -march=native -ffast-math -fopenmp wolken.c -lm -o wolken`, dann je Himmel `./wolken heiter 4096 1024 heiter.raw`, zuletzt `python3 enc.py` |
| `pflanzen` | `laub`: Zweige, Blätter, Gras und Feldfrüchte. `boden`: zwölf Böden aus der Nähe. `haus`: Ansichten der Modellflughalle | erst in Blender rechnen, dann packen und zur Tafel zusammensetzen, siehe unten |
| `rauch` | `rauch`: acht Rauchballen | `gcc -O3 -march=native -ffast-math -fopenmp puff.c -lm -o puff && ./puff`, dann `python3 enc.py` |
| `modelle` | die Linien an Stößen und Rudern in den feinen Netzen | `FEIN=<privater Ordner> python3 kanten.py bf1 busch f2 c160 vl3 vektor64`, vor `grob.py` |
| `modelle` | feines Netz der Vektor 64 aus den STL-Dateien der Konstruktion | `python3 druckteile.py <stl-Ordner> <privater Ordner>/vektor64.json`, dann `kanten.py`, zuletzt `druckteile.py ordnen <privater Ordner>/vektor64.json` |
| `modelle` | `data/*.json` für Website und Spiel: grobes Schaubild aus den feinen Netzen | `python3 grob.py <privater Ordner mit den feinen Netzen> ../../data bf1 busch c160 f2 vektor64 vl3` |
| `modelle` | glatte Wände im Einlauf und im Schubrohr der Vektor 64, direkt im fertigen Schaubild | `python3 kanal.py ../../data/vektor64.json`, immer zuletzt, nach `grob.py` |
| `modelle/bf2` | BF2: setzt die Druckteile aus dem 3MF zum Flugzeug zusammen. Netz, Maße und Ruderachsen stammen aus der Testflug-Fassung 3 vom 31.12.2026 | `BF2=<privater Ordner>` setzen und das 3MF dort nach `3mf/` entpacken, dann `lesen.py`, `bau.py` (zeigt eine Ansicht und die Lage von Rudern und Servos), `fein.py`, `kanten.py bf2`, `grob_bf2.py .25`, zuletzt `grob/bf2.json` nach `data/` kopieren. `foto.py` macht das feine Netz fürs Foto |
| `modelle` | BF1 ab Version 3.5: Haube, Haubenschieber, Akkuplatte, Ruder und Scharniere in `data/bf1.json` sind neu, Rumpf und Flügel sind außen unverändert und stammen noch aus dem Lauf davor. Die kleinen Gelenke am Leitwerk sind aus einfachen Körpern nachgebaut, nicht aus der Konstruktion | die Scharniere heißen `Scharnier_quer_*` und `Scharnier_heck_*` und gehören in der zerlegten Ansicht zu den Rudern |

`data/vektor64.json` stammt aus den Druckteilen vom 27.12.2026 (Ordner `stl7` der Konstruktion). Holme, Stifte, Kaufteile und der Hebel der Haube stehen mit ihren Maßen in `druckteile.py`. Ändert sich das Modell, werden daraus Netz, Draufsicht, Foto und die vier Bilder fürs Datenblatt neu gerechnet. Scharnierlinien und Servos stehen in `schauraum.js`, `fliegen.html` und `startfilme/py/modell.py`. Das drehende Laufrad und die beiden Bowdenzüge am Heck gibt es nur im Spiel, sie stehen in `fliegen.html` bei `fan` und `zuege`. Wer das Netz neu rechnet, zählt in `fliegen.html` und `schauraum.js` die Nummer hinter `.json?v=` hoch.

**Wichtig:** `data/` ist öffentlich. Dort liegt nur ein grobes Schaubild: offene Haut ohne Taschen, Schlitze und Innenleben, 0,4 mm ungenau und in Schuppen zerlegt, damit niemand die Modelle daraus druckt. Feine Netze, STL-, 3MF- und CAD-Dateien gehören nie in dieses Verzeichnis, auch nicht vorübergehend.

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
