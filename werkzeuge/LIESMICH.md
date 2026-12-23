# Werkzeuge für das Flugspiel

Damit sind die Bilder in `images/spiel`, die Kacheln und der Film entstanden. Das Spiel selbst (`fliegen.html`) braucht diesen Ordner nicht.

| Ordner | Ergebnis | Aufruf |
| --- | --- | --- |
| `himmel` | `himmel-heiter`, `himmel-dramatisch`, `himmel-klar` | `gcc -O3 -march=native -ffast-math -fopenmp wolken.c -lm -o wolken`, dann je Himmel `./wolken heiter 4096 1024 heiter.raw`, zuletzt `python3 enc.py` |
| `laub` | `laub`: Zweige, Blätter, Gras, Feldfrüchte | `python3 laub.py` |
| `boden` | `boden`: acht Böden aus der Nähe | `python3 boden.py` |
| `rauch` | `rauch`: acht Rauchballen | `gcc -O3 -march=native -ffast-math -fopenmp puff.c -lm -o puff && ./puff`, dann `python3 enc.py` |
| `film` | `images/modelle-spiel`, `images/fliegen/teilen.jpg` | zuerst im Hauptordner `python3 -m http.server 8803`, dann `python3 modelle.py`, `python3 teilen.py`. `film.py` beschreibt die Szenen für den Film der Startseite |

Die Filme der Startseite (`index.html`) und die Kacheln der Plätze entstehen in [startfilme](startfilme/LIESMICH.md), die übrigen Standbilder in [bilder](bilder/LIESMICH.md).

Gebraucht werden Python mit numpy, Pillow, opencv-python und cairocffi, für den Film dazu playwright, Google Chrome und ffmpeg.
