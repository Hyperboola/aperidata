"""Prepara la cartina delle regioni italiane (brand/mappa/regioni.json) dai confini ISTAT.

    python scripts/prepara_mappa.py [limits_IT_regions.geojson]

Sorgente: openpolis/geojson-italy, confini ISTAT ridistribuiti con licenza CC BY.
Se il file non è indicato, si scarica da GitHub. Si usa una volta sola: il programma legge il JSON
già pronto, quindi `shapely` serve solo qui, non per far girare la pipeline.

Cosa fa: semplifica i confini (circa 1 km di tolleranza), toglie le isolette, proietta le coordinate su un piano
(la longitudine accorciata dal coseno della latitudine) e scrive un percorso SVG per ogni regione.
"""
import json
import math
import sys
import urllib.request
from pathlib import Path

from shapely.geometry import shape

URL = "https://raw.githubusercontent.com/openpolis/geojson-italy/master/geojson/limits_IT_regions.geojson"
USCITA = Path(__file__).resolve().parent.parent / "brand" / "mappa" / "regioni.json"
TOLLERANZA = 0.010      # gradi: circa 1 km
AREA_MINIMA = 0.006     # gradi quadrati: sotto, un'isola non si vede e si toglie
LARGHEZZA = 700         # unità dell'SVG


def poligoni(geom):
    return list(geom.geoms) if geom.geom_type == "MultiPolygon" else [geom]


def main() -> None:
    sorgente = Path(sys.argv[1]).read_text(encoding="utf-8") if len(sys.argv) > 1 else urllib.request.urlopen(URL).read().decode()
    regioni = {}
    for f in json.loads(sorgente)["features"]:
        pezzi = [p for p in poligoni(shape(f["geometry"])) if p.area >= AREA_MINIMA]
        regioni[f["properties"]["reg_name"]] = [p.simplify(TOLLERANZA, preserve_topology=True) for p in pezzi]
    tutti = [p for ps in regioni.values() for p in ps]
    x0, y0, x1, y1 = (min(p.bounds[i] for p in tutti) if i < 2 else max(p.bounds[i] for p in tutti) for i in range(4))
    k = math.cos(math.radians((y0 + y1) / 2))       # una latitudine corta più della longitudine
    scala = LARGHEZZA / ((x1 - x0) * k)
    proietta = lambda lon, lat: (round((lon - x0) * k * scala, 1), round((y1 - lat) * scala, 1))  # noqa: E731
    altezza = round((y1 - y0) * scala, 1)

    def percorso(p):
        anelli = [p.exterior, *p.interiors]
        return "".join("M" + "L".join(f"{x},{y}" for x, y in (proietta(*c) for c in a.coords[:-1])) + "Z" for a in anelli)

    dati = {"viewBox": [0, 0, LARGHEZZA, altezza],
            "fonte": "Confini: ISTAT (CC BY 4.0), via openpolis/geojson-italy",
            "regioni": {nome: "".join(percorso(p) for p in ps) for nome, ps in sorted(regioni.items())}}
    USCITA.parent.mkdir(parents=True, exist_ok=True)
    USCITA.write_text(json.dumps(dati, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{USCITA.relative_to(USCITA.parent.parent.parent)}: {len(dati['regioni'])} regioni, "
          f"{USCITA.stat().st_size // 1000} KB, viewBox {dati['viewBox']}")


if __name__ == "__main__":
    main()
