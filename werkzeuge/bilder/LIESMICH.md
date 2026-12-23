# Bilder und Filme der Startseite

Alle Fotos, der Film im Auftakt, die Druckplatten, die Auslage und die Draufsichten sind aus den Netzen in `data/*.json` gerechnet.
Ändert sich ein Modell, werden erst die Netze ausgetauscht und dann die Bilder hier neu gerechnet.

## Was gebraucht wird

- Python 3.13 mit `bpy` (Blender als Paket, Cycles rechnet auf dem Prozessor), dazu `numpy`
- für Nachbearbeitung und Aufnahmen aus dem Spiel: `opencv-python`, `pillow`, `playwright` und `ffmpeg`
- im Hauptordner ein Server: `python3 -m http.server 8803`

Alle Skripte laufen aus einem leeren Arbeitsordner heraus und legen dort `pano/`, `film/` und `fertig/` an.

## Reihenfolge

1. **Himmel und Landschaft** kommen als Rundumbild aus dem Flugspiel:
   `pano.py felder felder 180 95 620 1024`, `pano.py kueste kueste -900 70 -600 1024`, `pano.py alpen alpen -60 170 420 1024`,
   `pano.py wueste wueste -200 120 -100 1024`, `pano.py traeger traeger -170 85 430 1024`.
   Danach je Ort `blur.py <ort> .8` (Unschärfe für den Hintergrund) und `boden.py <ort>` (Licht ohne grünen Schein von unten).
2. **3D-Schauraum**: `rundum.py` schreibt die Hintergründe für `images/rundum/`.
3. **Fotos**: `foto.py fertig 1800 1125 60 bf1,busch,f2,c160,vl3` und `ende.py fertig 2000 1100 60`
4. **Blick in den Flügel**: `NACHBAR=0 LICHT=150,70,46 BEL=.85 KAM=0.10,-1.75,2.45,.02,.00,.62,50,1.6,0 START=.58 N=96 TH=.03 druck.py fertig 2000 1125 90 7`
5. **Platten, Auslage, Draufsichten, Seitenansicht, Bauraum**: `platten.py fertig 640 60 1,2,3,4,5`, `auslage.py fertig 1780 48 gedruckt`,
   `auslage.py fertig 1040 56 gekauft`, `oben.py fertig/oben .62 40 bf1,busch,f2,c160,vl3`, `seite.py fertig 1600 48`, `iso.py fertig 800 48`.
   `oben.py` gibt zu jedem Modell Breite, Höhe und Millimeter aus. Diese Zahlen stehen in `index.html` in der Zeile `const OBEN=`.
6. **Film im Auftakt**: `flug.py` (Vorbeiflug, mit `hoch` fürs Handy), `druck.py` mit `MODUS=grund` und `MODUS=duese` (Düse am Flügel), `teile.py` (Teile finden zusammen),
   dann `CRF=22 schnitt_film.py breit` und `CRF=24 schnitt_film.py hoch`. Beim Vorbeiflug und beim Zusammenfinden reicht jedes zweite Bild (`hoch` jedes dritte),
   die dazwischen rechnet `zwischen.py`. Die Düse braucht alle 96 Bilder.
7. **Fertig machen**: `entwickeln.py` gibt Kontrast und Farbe und schreibt die WebP-Dateien nach `images/`. `teilen.py` macht das Vorschaubild `og.jpg` für geteilte Links.

Jedes Skript beschreibt in der ersten Zeile seine Angaben. Zum Ausprobieren reichen kleine Größen und 12 bis 16 Durchgänge.
