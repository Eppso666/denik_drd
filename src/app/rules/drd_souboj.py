"""Souboj podle Příručky PJ DrD 1.6 (PPZ PJ s. 108–109, PPP PJ s. 130).

Jen čísla a krátké připomínky vlastními slovy s odkazem na stranu.
"""
from __future__ import annotations

import random
import re

PAGE_INI = "PPZ PJ s. 108"
PAGE_MULTI = "PPZ PJ s. 109"
PAGE_SKY = "PPP PJ s. 130"

# --- iniciativa ----------------------------------------------------------------------------------
INI_BONUS_PER_ATTACK = 6  # vícenásobné útoky: +6 k iniciativě za každý útok za kolo nad jeden (s. 109)
TIE_NOTE = ("Při shodě hodu rozhoduje postupně: obratnost (vyšší), kvalita zbroje, zranění, náklad (nižší), "
            "síla (vyšší), inteligence (nižší).")


def tie_key(x: dict) -> tuple:
    """Klíč pro shodu iniciativy (menší = dřív): vyšší Obr, nižší KZ, menší zranění, menší náklad, vyšší Síl, nižší Int."""
    a = x.get("attrs") or []
    obr = a[1] if len(a) > 1 else 0
    sil = a[0] if len(a) > 0 else 0
    inte = a[3] if len(a) > 3 else 99
    hurt = int(x.get("hpm", 0) or 0) - int(x.get("hp", 0) or 0)
    return (-int(obr or 0), int(x.get("kz", 0) or 0), hurt, int(x.get("load", 0) or 0), -int(sil or 0), int(inte or 99),
            random.random())


def order_key(x: dict) -> tuple:
    return (-(int(x.get("ini", 0)) + int(x.get("ini_bonus", 0))),) + tie_key(x)


SURPRISE = {"Nikdo": None, "Družina": "player", "Nestvůry": "monster"}
SURPRISE_NOTE = ("Překvapení: kdo nedává pozor (spí, jde hlučně), v 1. kole nejedná. Kdo se plíží, má jen menší šanci "
                 "se prozradit. Neviditelní při prvním útoku překvapí vždy. Hlídku nepřekvapí nikdo.")

# --- postavení: kolik hexů (sáhů) nestvůra zabírá (s. 108–109) --------------------------------------
HEXES = {"A0": "1 (i dvě na hexu)", "A": "1", "B": "2", "C": "3 (1 × 3)", "D": "4–10 (nosorožec 1 × 4, slon 2 × 5)",
         "E": "desítky (drak asi 50)"}


def hexes(size: str) -> str | None:
    m = re.search(r"A0|[A-E]", str(size or "").upper())
    return HEXES.get(m.group(0)) if m else None


# --- vícenásobné útoky nestvůr ---------------------------------------------------------------------
def attacks(uc) -> list[tuple[str, int, int]]:
    """Útoky nestvůry z údaje ÚČ: [(název, ÚČ, útočnost)] – jeden řádek za každý útok v kole.

    „(+2+2/+1) = 4/+1 drápy + (+2+2/+1) = 4/+1 tlama“ → drápy, tlama;
    „(+7+5/+2, 5/+2) = 12/+2 + 12/+2 pařáty; (+7+9/+2) = 16/+2 tlama“ → pařáty, pařáty, tlama;
    „… 2× za kolo“ → dvakrát. Alternativy (s rozběhem, nebo, se zbraní…) se nepočítají navíc.
    """
    from .drd_bestiar import attack
    if isinstance(uc, (int, float)):
        return [("útok", int(uc), 0)]
    text = str(uc or "").strip()
    if not text:
        return [("útok", 0, 0)]
    out: list[tuple[str, int, int]] = []
    segments = text.split(";")
    for i, seg in enumerate(segments):
        seg = seg.strip()
        if i > 0 and (re.search(r"rozběh|rozlet|vystřel|plivnut|zbraně|luk|nebo|jen zvl", seg) or not out):
            continue  # alternativa k prvnímu útoku
        pieces = re.split(r"\s\+\s(?=[(\d])", seg)
        parts: list[str] = []
        for pc in pieces:  # „12/+2 + 12/+2 pařáty“: kus bez názvu útoku patří k dalšímu
            if parts and not re.search(r"[a-zá-ž]", parts[-1].split("=")[-1], re.I):
                parts[-1] += " + " + pc
            else:
                parts.append(pc)
        for part in parts:
            tail = re.sub(r"\(\d×[^)]*\)", "", part.split("=")[-1])
            label = re.sub(r"[\d()+−\-/=,.×\s]+", " ", tail).strip()
            label = re.sub(r"\b(zvl|za|nebo)\b.*", "", label).strip() or "útok"
            if "síla zbraně" in part:
                label = "zbraň"
            n = 1
            if "×" in part:
                mm = re.search(r"(\d)×\s*za\s*kolo", part)
                n = int(mm.group(1)) if mm else 1
            elif "=" in part and "," in part.split("=")[0]:
                n = part.split("=")[0].count(",") + 1  # „(+7+5/+2, 5/+2)“ = dva pařáty
            elif "=" not in part and re.search(r"\d+/[+−-]?\d+,\s*\d+/", part):
                n = part.count(",") + 1  # „16/+2, 16/+2 pařáty“
            u, d = attack(part)
            out += [(label, u, d)] * n
        if i == 0 and not re.search(r"pařát|dráp|kopyt|spár", seg):
            break  # druhý řádek po středníku bývá jiná možnost – kromě draků (pařáty; tlama)
    return out or [("útok", *attack(text))]


def multi_ini_bonus(n_attacks: int) -> int:
    return INI_BONUS_PER_ATTACK * max(0, int(n_attacks) - 1)


# --- útěk (PPZ PJ s. 109) ---------------------------------------------------------------------------
def escape(lead_sahu: float, environment: str) -> tuple[int, int, bool]:
    """(stupně náskoku, potřeba, podaří se?) – 1 stupeň ≈ 5 sáhů, potřeba z Tabulky nutného náskoku."""
    from .drd_pj import LEAD, lead_needed
    need = dict(LEAD).get(environment, 6)
    got = lead_needed(lead_sahu)
    return got, need, got >= need


ESCAPE_NOTE = ("PJ může udělat výjimku: zavřené dveře, roh, dýmová clona… Vliv má i tma, světlo a znalost cesty.")

# --- střelba a kouzlení (PPZ PJ s. 108) ------------------------------------------------------------
SHOOT_NOTE = ("Střelba přes obsazené hexy je zakázaná; výjimka jen ve zcela jasných případech (kroll s kuší přes hobita). "
              "Neřízená střelba obloukem do skupiny může zasáhnout kohokoliv – dostřel lze zvýšit.")
SPELL_NOTE = ("Kouzla se měří na kola, ne na akce: kouzlo trvající kola počítá kolo, ve kterém bylo sesláno, "
              "i když kouzelník prohrál iniciativu.")

# --- boj pod širým nebem (PPP PJ s. 130) -----------------------------------------------------------
WATER = [(10, -2), (20, -3), (30, -4), (40, -5), (50, -6), (10 ** 9, -7)]


def water_penalty(depth_sahu: int, light: bool = False, night: bool = False, storm: bool = False) -> int:
    """Postih suchozemců k útoku i obraně ve vodě. Se zdrojem světla o 1 menší, v noci −7, bouře do 10 sáhů −3."""
    if depth_sahu <= 0:
        return 0
    if night:
        return -7
    pen = next(p for d, p in WATER if depth_sahu <= d)
    if storm and depth_sahu <= 10:
        pen = min(pen, -3)
    if light:
        pen = min(0, pen + 1)
    return pen


def brawl_split(dmg: int, defended: bool) -> tuple[int, int]:
    """Rvačka: (stínové, skutečné). Nebrání-li se postava a zranění je 4+, polovina (nahoru) je skutečná."""
    if defended or dmg < 4:
        return dmg, 0
    real = (dmg + 1) // 2
    return dmg - real, real


BRAWL_NOTE = ("Rvačka: bez zbraní, vícenásobné útoky jako v boji beze zbraně (lupič podle boje v útoku); válečník "
              "od 10. úrovně 3× za 2 kola, od 15. úrovně 2× za kolo.")
DEATH_NOTE = ("Zabití postavy: nová postava o 2–5 úrovní níž s životopisem; peníze asi 10 zl na 2. úrovni, 20 zl na 3., "
              "30 zl na 4. …, na 5. úrovni 1–2 dočasné kouzelné předměty.")
