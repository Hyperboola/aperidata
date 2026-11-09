"""La cartina delle regioni italiane: riconoscere le regioni dai nomi dei dati e fornire i percorsi da colorare.

I confini stanno in brand/mappa/regioni.json (si rifanno con scripts/prepara_mappa.py). Fonte: ISTAT, CC BY 4.0.
"""
from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache

from config import ROOT

FILE = ROOT / "brand" / "mappa" / "regioni.json"


@lru_cache(maxsize=1)
def cartina() -> dict:
    """{"viewBox": [0, 0, larghezza, altezza], "regioni": {nome ufficiale: percorso SVG}, "fonte": ...}"""
    return json.loads(FILE.read_text(encoding="utf-8"))


def _chiave(nome: str) -> str:
    """'Trentino-Alto Adige/Südtirol' → 'trentino alto adige'; "Valle d'Aosta" → 'valle d aosta'."""
    nome = str(nome).split("/")[0].replace("’", "'").replace("‘", "'")  # l'apostrofo tipografico è lo stesso apostrofo
    testo = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]+", " ", testo).strip()


def riconosci_regioni(nomi: dict[str, str]) -> dict[str, str] | None:
    """codice → nome ufficiale della regione, se tra i nomi ci sono tutte e 20 le regioni.
    Se ne manca anche solo una, None: una cartina con un buco direbbe il falso."""
    ufficiali = {_chiave(n): n for n in cartina()["regioni"]}
    trovate: dict[str, str] = {}
    for codice, nome in nomi.items():
        ufficiale = ufficiali.get(_chiave(nome))
        if ufficiale and ufficiale not in trovate.values():
            trovate[codice] = ufficiale
    return trovate if len(trovate) == len(ufficiali) else None


@lru_cache(maxsize=1)
def _ufficiali() -> frozenset[str]:
    return frozenset(_chiave(n) for n in cartina()["regioni"])


def e_regione(nome: str) -> bool:
    """Il nome è quello di una delle 20 regioni (qualunque sia il suo codice)?"""
    return _chiave(nome) in _ufficiali()


def regioni_mancanti(nomi: dict[str, str]) -> list[str]:
    """Le regioni che non si ritrovano tra i nomi: serve a capire perché una mappa non è possibile."""
    trovate = {_chiave(n) for n in nomi.values()}
    return [n.split("/")[0] for n in cartina()["regioni"] if _chiave(n) not in trovate]
