# Anzeigen-Videos THE TRIBE

| Datei | Was | Stand |
|---|---|---|
| `kampagne-2027-01_muenster.mp4` | Neues Video: vier echte Fotos (Rooftop, zu viert, Wandern, Café), alle Leute drauf, Schrift hinter den Köpfen, 4,8 s | ersetzt seit 01.01.2027 das alte in Münster |
| `kampagne-2027-01_bielefeld.mp4` | dasselbe mit „Neu in Bielefeld?“ | fertig, noch nicht geschaltet |
| `alt-neu-in-muenster.mp4` / `alt-neu-in-bielefeld.mp4` | bisherige Anzeigen (fremde Clips, schwarze Endkarte) | Münster pausiert, Bielefeld läuft weiter |

**Ausgangswerte der alten Videos (02.12.2026–01.01.2027):** Bielefeld 15, Münster 15 Gruppen-Klicks; Ansehen im Schnitt 2 s; rund 19 % schauen länger als 3 s. Budget und Zielgruppe sind beim Wechsel gleich geblieben.

**Regeln von Maik (01.01.2027):** immer nur ein Bild pro Szene, bildschirmfüllend, niemand abgeschnitten, kein Schwarz und keine Farbfläche, keine unscharfen Ränder, kein Pulsieren; kurz lassen, Stimme und Musik behalten. Beide Städte identisch, nur der Stadtname wechselt.

Bau: `bau/seg.py` (Freistellen mit den rembg-Modellen `isnet-general-use` und `u2net_human_seg`, nicht im Repo), dann `bau/kampagne.py`; Ton aus dem alten Video übernehmen.
