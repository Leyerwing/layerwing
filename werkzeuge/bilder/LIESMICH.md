# Standbilder der Startseite

Auslage, Draufsichten, Seitenansicht und Bauraum sind aus den Netzen in `data/*.json` gerechnet.
Die Filme, die Fotos der sechs Modelle und die Druckplatten entstehen in [`startfilme`](../startfilme/LIESMICH.md).
Ändert sich ein Modell, werden erst die Netze ausgetauscht und dann die Bilder neu gerechnet.

## Was gebraucht wird

- Python 3.13 mit `bpy` (Blender als Paket, Cycles rechnet auf dem Prozessor), dazu `numpy`
- für Nachbearbeitung und Aufnahmen aus dem Spiel: `opencv-python`, `pillow`, `playwright` und `ffmpeg`
- im Hauptordner ein Server: `python3 -m http.server 8803`

## Reihenfolge

1. **Auslage, Draufsichten, Seitenansicht, Bauraum**: `auslage.py fertig 1780 48 gedruckt`, `auslage.py fertig 1040 56 gekauft`,
   `oben.py fertig/oben .62 40 bf1,busch,f2,c160,vl3,vektor7,vektor64`, `seite.py fertig 1600 48`, `iso.py fertig 800 48`.
   `oben.py` gibt zu jedem Modell Breite, Höhe und Millimeter aus. Diese Zahlen stehen in `index.html` in der Zeile `const OBEN=`.
2. **Fertig machen**: `entwickeln.py` gibt Kontrast und Farbe und schreibt die WebP-Dateien nach `images/`.
3. **Licht für die 3D-Ansicht**: `pano.py felder felder 180 95 620 1024` holt ein Rundumbild aus dem Flugspiel (ebenso `kueste kueste -900 70 -600 1024`,
   `alpen alpen -60 170 420 1024`, `wueste wueste -200 120 -100 1024`, `traeger traeger -170 85 430 1024`), `boden.py <ort>` nimmt den grünen Schein von unten weg,
   `rundum.py` schreibt `images/rundum/<ort>-licht.webp`. Den Hintergrund der 3D-Ansicht zeichnet `schauraum.js` selbst.
4. **Vorschaubild für geteilte Links**: `teilen.py` macht aus dem ersten Bild des Eröffnungsfilms `og.jpg`.

Jedes Skript beschreibt in der ersten Zeile seine Angaben. Zum Ausprobieren reichen kleine Größen und 12 bis 16 Durchgänge.
