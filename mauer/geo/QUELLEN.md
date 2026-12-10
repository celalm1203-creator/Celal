# Geodaten für die Karten (tools/map_cold.py)

| Datei | Quelle | Lizenz |
|---|---|---|
| `ne_subset.geojson` | Natural Earth 10m (Bundesländer, Staaten, Seen, Flüsse), auf Mitteleuropa zugeschnitten | Public Domain |
| `berliner-bezirke.geojson` | 12 Berliner Bezirke, Amt für Statistik Berlin-Brandenburg (über github.com/m-hoerz/berlin-shapes) | CC BY |
| `berlin_wall_hinterlandmauer.geojson` | Verlauf der Berliner Mauer 1989 (Hinterlandmauer), Geoportal Berlin / FIS-Broker (über npm `berlin-wall-shape`) | GeoNutzV-Berlin (kommerziell erlaubt, Quellenvermerk + Veränderungshinweis), siehe `berlin_wall_LICENSE.md` |
| `berlin_west_ost.geojson` | daraus abgeleitet mit `tools/berlin_split.py` (West ≈ 482 km², Ost ≈ 402 km²) | – |

Quellenvermerk in der Karte M1_03 und in der YouTube-Beschreibung:
„Geodaten: Natural Earth · Amt für Statistik Berlin-Brandenburg (CC BY) · Geoportal Berlin, Mauerverlauf (bearb.)“

Die Zonengrenze USA/Frankreich in Baden-Württemberg ist von Hand nach den alten
Kreisgrenzen gezogen (Karlsruhe, Pforzheim, Leonberg, Böblingen, Nürtingen, Göppingen und Ulm
amerikanisch; Rastatt, Calw, Tübingen, Reutlingen, Münsingen und Ehingen französisch), auf etwa ±3 km genau.
Der Kreis Lindau (französisch) ist wegen seiner Größe nicht eigens dargestellt.
