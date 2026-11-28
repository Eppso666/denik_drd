"""Pomůcky pro bestiář PJ (DrD 1.6).

Samotné nestvůry z příruček PJ v repozitáři NEJSOU (autorská práva) – PJ si je nahraje balíčkem
(JSON), který zůstane jen v jeho zařízení. Tady jsou jen převody údajů na čísla pro Souboj.
"""
from __future__ import annotations

import random
import re

BOOKS = ["Vše", "PPZ", "PPP", "PPE", "Moje"]
SIZES = ["Vše", "A0", "A", "B", "C", "D", "E"]

# Popisky údajů nestvůry v pořadí, jak je ukazuje karta (klíč, popisek)
FIELDS = [("zvt", "Životaschopnost"), ("uc", "Útočné číslo"), ("oc", "Obranné číslo"), ("odl", "Odolnost"),
          ("size", "Velikost"), ("boj", "Bojovnost"), ("zran", "Zranitelnost"), ("pohyb", "Pohyblivost"),
          ("vytr", "Vytrvalost"), ("manev", "Manévrovací schopnost"), ("inte", "Inteligence"),
          ("charisma", "Charisma"), ("zsm", "ZSM"), ("presv", "Přesvědčení"), ("poklady", "Poklady"),
          ("xp", "Zkušenost"), ("ochoc", "Ochočení"), ("vaha", "Váha"), ("jidlo", "Jídlo"), ("ostatni", "Ostatní"),
          ("sfera", "Sféra původu"), ("cil", "Cíl"), ("doba", "Doba výskytu"), ("oblast", "Oblast výskytu"),
          ("extra", "Zvláštní")]

_NUM = re.compile(r"[−-]?\d+")


def _int(s: str) -> int:
    return int(s.replace("−", "-"))


def attack(uc) -> tuple[int, int]:
    """ÚČ z bestiáře → (útočné číslo, útočnost) prvního útoku: „(+3+5/+1) = 8/+1 pařáty“ → (8, 1)."""
    if isinstance(uc, (int, float)):
        return int(uc), 0
    first = str(uc or "").split(";")[0].split(" + (")[0]
    part = first.split("=")[-1] if "=" in first else first
    m = re.search(r"([−-]?\d+)\s*/\s*([+−-]?\d+)", part)
    if m:
        return _int(m.group(1)), _int(m.group(2).replace("+", ""))
    m = _NUM.search(part)
    return (_int(m.group(0)), 0) if m else (0, 0)


def defense(oc) -> int:
    """OČ z bestiáře → číslo: „(+3+4) = 7“ → 7, „+1 + kvalita zbroje“ → 1."""
    if isinstance(oc, (int, float)):
        return int(oc)
    first = str(oc or "").split(",")[0]
    part = first.split("=")[-1] if "=" in first else first
    m = _NUM.search(part)
    return _int(m.group(0)) if m else 0


def xp_value(xp) -> int:
    if isinstance(xp, (int, float)):
        return int(xp)
    m = re.search(r"\d[\d ]*", str(xp or ""))
    return int(m.group(0).replace(" ", "")) if m else 0


def roll_hp(zvt, rng: random.Random | None = None) -> int:
    """Životy podle životaschopnosti: počet k10 (9 a 10 se háže znovu, tedy k8) + číslo za plusem; ½ = 1–4."""
    r = rng or random
    s = str(zvt if zvt is not None else "").replace(" ", "")
    if not s:
        return 10
    if s.startswith("½"):
        return r.randint(1, 4)
    m = re.match(r"(\d+)(?:\+(\d+))?", s)
    if not m:
        return 10
    dice, plus = int(m.group(1)), int(m.group(2) or 0)
    return max(1, sum(r.randint(1, 8) for _ in range(dice)) + plus)


def size_matches(size: str, want: str) -> bool:
    if want == "Vše":
        return True
    s = str(size or "").upper().replace("AŽ", "–").replace("-", "–")
    tokens = re.findall(r"A0|[A-E]", s)
    if not tokens:
        return False
    order = SIZES[1:]
    if "–" in s and len(tokens) >= 2:
        lo, hi = order.index(tokens[0]), order.index(tokens[-1])
        return lo <= order.index(want) <= hi
    return want in tokens
