# Werkzeuge für das Flugspiel

Damit sind die Bilder in `images/spiel`, die Kacheln und der Film entstanden. Das Spiel selbst (`fliegen.html`) braucht diesen Ordner nicht.

| Ordner | Ergebnis | Aufruf |
| --- | --- | --- |
| `himmel` | `himmel-heiter`, `himmel-dramatisch`, `himmel-klar` | `gcc -O3 -march=native -ffast-math -fopenmp wolken.c -lm -o wolken`, dann je Himmel `./wolken heiter 4096 1024 heiter.raw`, zuletzt `python3 enc.py` |
| `laub` | `laub`: Zweige, Blätter, Gras, Feldfrüchte | `python3 laub.py` |
| `boden` | `boden`: acht Böden aus der Nähe | `python3 boden.py` |
| `rauch` | `rauch`: acht Rauchballen | `gcc -O3 -march=native -ffast-math -fopenmp puff.c -lm -o puff && ./puff`, dann `python3 enc.py` |
| `film` | `images/fliegen/flugspiel-film`, `images/plaetze`, `images/modelle-spiel` | zuerst im Hauptordner `python3 -m http.server 8803`, dann `python3 film.py`, `python3 kacheln.py`, `python3 modelle.py`, `python3 teilen.py` |

Die Bilder und der Film der Startseite (`index.html`) entstehen in `bilder`, siehe [bilder/LIESMICH.md](bilder/LIESMICH.md).

Gebraucht werden Python mit numpy, Pillow, opencv-python und cairocffi, für den Film dazu playwright, Google Chrome und ffmpeg.
