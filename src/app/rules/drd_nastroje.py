"""Nástroje PJ z Příručky PJ DrD 1.6 (PPZ PJ s. 109, 115–129).

Jen čísla a krátké připomínky vlastními slovy s odkazem na stranu.
"""
from __future__ import annotations

import random

# =============================================================================================== Zkušenosti (s. 117)
XP_PAGE = "PPZ PJ s. 117"
XP_KINDS = [
    ("Použití schopnosti", "5–30 za každé použití; alchymista a zloděj mimo boj ×2 až ×4; nepovedlo se jen náhodou "
                           "(a hráč chybu uvidí) ×2; výrazně posune cíl ×5."),
    ("Překážka", "past, hádanka, těžká překážka 20–200 – tomu, kdo ji zdolal (nebo rozděl podle zásluh)."),
    ("Informace", "10–20 za pokus získat informaci; něco významnějšího 30–80."),
    ("Splnění cíle", "200–1000 celé družině rovnoměrně, uprav podle počtu postav."),
    ("Nestvůra", "zkušenost z bestiáře – za zabití; přelstění nebo vyhnutí se zbytečnému boji 2× až 4× víc."),
    ("Hraní postavy", "desítky bodů za dobré hraní psychických vlastností."),
    ("Prémie", "desítky bodů za cokoli, co stojí za odměnu; zkušenosti jde i odečítat."),
]


def xp_skill(base: int, multiplier: int = 1, lucky_fail: bool = False, big_step: bool = False) -> int:
    v = int(base) * max(1, int(multiplier))
    if lucky_fail:
        v *= 2
    if big_step:
        v *= 5
    return v


def xp_monster(base: int, outwitted_mult: int = 1) -> int:
    return int(base) * max(1, int(outwitted_mult))


def xp_split(total: int, n: int) -> tuple[int, int]:
    """Rovnoměrné rozdělení: (na postavu, zbytek)."""
    if n <= 0:
        return 0, total
    return total // n, total % n


# =============================================================================================== Čas (s. 109)
TIME_PAGE = "PPZ PJ s. 109"
ROUNDS_PER_MIN = 6          # 1 minuta = 6 kol
MIN_PER_SHIFT = 10          # 1 směna = 10 minut
STEPS = [("+1 kolo", 1 / 6), ("+1 směna", 10), ("+1 hodina", 60), ("+8 hodin", 480), ("+1 den", 1440)]


def fmt_time(minutes: float) -> str:
    """Herní čas od začátku: „2. den, 14:30 (směna 87)“."""
    m = int(minutes)
    day, rest = divmod(m, 1440)
    h, mi = divmod(rest, 60)
    return f"{day + 1}. den, {h:02d}:{mi:02d}"


def fmt_left(minutes: float) -> str:
    m = max(0.0, minutes)
    if m < 1:
        return f"{int(round(m * 6))} kol"
    if m < 60:
        return f"{int(m // 10)} směn {int(m % 10)} min" if m >= 10 else f"{int(m)} min"
    h = m / 60
    return f"{h:.1f} h".replace(".", ",") if h < 48 else f"{h / 24:.1f} dne".replace(".", ",")


DURATIONS = [("1 kolo", 1 / 6), ("1 minuta", 1), ("1 směna", 10), ("1 hodina", 60), ("1 den", 1440)]


# =============================================================================================== Pasti (s. 125–126)
TRAP_PAGE = "PPZ PJ s. 125–126; hod na past PPZ s. 87"
ATTRS = ["Síl", "Obr", "Odl", "Int", "Chr"]
# druh pasti → (vlastnost, ztráta/účinek při neúspěchu, krátká připomínka)
TRAPS = [
    ("Čepel", "Obr", "1–6 až 2–12 životů", "vymrští se a zasáhne; může zmizet a čekat znovu"),
    ("Jas", "Odl", "oslepení na čas", "oslnivý záblesk"),
    ("Jedovatý plyn", "Odl", "jed podle PJ", "otráví okolí, účinek klesá se vzdáleností"),
    ("Kouzlo", "Int", "účinek kouzla", "narafičený předmět sešle kouzlo (blesk, psychické)"),
    ("Mlha", "Odl", "postižení (chichotání, zbabělost, vztek…)", "jako plyn, ale bez zranění"),
    ("Oheň", "Obr", "2–12 životů", "vzplanutí prášku nebo hořlavé kapaliny"),
    ("Padací dveře", "Obr", "pád 1–6 a víc", "propadne se do šachty nebo jiné místnosti"),
    ("Padající předměty", "Obr", "3–18 a víc (často smrt)", "kvádr nebo balvan ze stropu"),
    ("Přelud", "Int", "zmatení", "vyděsí, dá špatnou nápovědu, naláká"),
    ("Šipka", "Obr", "1–6 + jed / ochromení", "skrytý mechanismus vypálí šipky"),
    ("Voda", "Síl", "utonutí (jako vodník)", "vchody se uzavřou, voda stoupá"),
    ("Výbuch", "Obr", "2–12 až 4–24 podle vzdálenosti", "ohnivá hlína, výbušný plyn"),
]
DANGER_LEVELS = [("snadná", 4, 6), ("střední", 7, 9), ("těžká", 10, 12), ("smrtící", 13, 15)]
TRAP_NOTE = ("Hod na past: k10 + oprava vlastnosti; stejně nebo víc než nebezpečnost = štěstí. Pasti zpočátku jen "
             "občas, nedělej z nich klíčový motiv a na nízkých úrovních nepoužívej příliš nebezpečné.")


def trap_generate(rng: random.Random | None = None, level: str | None = None) -> dict:
    r = rng or random
    name, attr, effect, note = r.choice(TRAPS)
    lvl = next((x for x in DANGER_LEVELS if x[0] == level), None) or r.choice(DANGER_LEVELS[:3])
    return {"name": name, "attr": attr, "effect": effect, "note": note, "level": lvl[0],
            "danger": r.randint(lvl[1], lvl[2])}


def trap_roll(attr_value: int, danger: int, rng: random.Random | None = None) -> tuple[int, int, bool]:
    from .drd import bonus, trap
    return trap(bonus(int(attr_value)), int(danger), rng)


# =============================================================================================== Poklady (s. 127–129)
TREASURE_PAGE = "PPZ PJ s. 127–129"
JEWELS = [("prsten, náušnice", 10, 100, "1–5 mn"), ("náramek, jehlice", 15, 150, "2–10 mn"),
          ("diadém, náhrdelník", 50, 200, "3–15 mn"), ("koruna, žezlo", 100, 1000, "5–20 mn")]
# kámen, barva, hodnota zl (u opracovaných; * neopracované desetkrát méně)
GEMS = [("diamant", "čirý", 25), ("diamant", "žlutý", 28), ("diamant", "modrý", 27), ("diamant", "červený", 32),
        ("diamant", "zelený", 29), ("diamant", "šedý", 33), ("smaragd", "zelený", 27), ("rubín", "červený", 21),
        ("opál", "duhový", 24), ("korund", "čirý", 15), ("korund", "červený", 16), ("korund", "modrý", 18),
        ("korund", "fialový", 19), ("korund", "žlutý", 21), ("korund", "oranžový", 25), ("topaz", "čirý", 12),
        ("topaz", "žlutý", 13), ("topaz", "modrý", 13), ("topaz", "červený", 16), ("topaz", "růžový", 15.5),
        ("topaz", "hnědý", 17), ("tyrkys", "modrý", 10), ("jaspis", "žlutozelený", 3.5), ("onyx", "černý", 3),
        ("nefrit", "zelený", 3), ("nefrit", "šedý", 5), ("granát", "červený", 2), ("jantar", "medový", 0.9),
        ("citrín", "zlatavý", 2.5), ("malachit", "zelený", 2.5), ("akvamarín", "azurový", 2),
        ("akvamarín", "tyrkysový", 2.5), ("olivín", "žlutozelený", 1.5), ("achát", "pestrý", 1.5),
        ("spinel", "modrý", 1), ("ametyst", "fialový", 0.8), ("vltavín", "zelený", 0.4), ("růženín", "růžový", 0.4),
        ("křišťál", "čirý", 0.3), ("perla", "bílá", 10), ("perla", "růžová", 15), ("perla", "černá", 30)]
TREASURE_NOTES = ("Hodnota pokladu má odpovídat nebezpečí a tomu, co postavy potřebují na přechod na další úroveň. "
                  "Drahokamům nikdy neříkej jméno, jen popis (barva, velikost). Kouzelné předměty jsou vzácné; zbraň "
                  "nebo zbroj je prokletá při 1–2 na k6 (horší parametry, v boji na smrt se odhalí). Kouzelné "
                  "zbraně: asi 50 magů za +1 ÚČ, 100 magů za +1 OČ. Šperk 5–10× cena kovu; mince = desetina mn "
                  "ryzího kovu (1 mn zlata asi 10 zl).")


def treasure_generate(value_zl: int, rng: random.Random | None = None, magic: bool = False) -> dict:
    """Obyčejný poklad dané hodnoty: mince (zl, st, md), drahokamy a šperky. Kouzelný předmět jen jako připomínka."""
    r = rng or random
    left = max(0, int(value_zl))
    gems, jewels = [], []
    # asi třetina v šperku, třetina v drahokamech, zbytek mince
    budget_j = left // 3
    while budget_j >= 10 and len(jewels) < 6:
        name, lo, hi, w = r.choice(JEWELS)
        price = min(budget_j, r.randint(lo, hi))
        if price < lo:
            break
        jewels.append({"name": name.split(",")[r.randint(0, 1)].strip(), "price": price, "weight": w})
        budget_j -= price
        left -= price
    budget_g = left // 2
    tries = 0
    while budget_g >= 1 and len(gems) < 12 and tries < 50:
        tries += 1
        stone, color, price = r.choice(GEMS)
        if price > budget_g:
            continue
        gems.append({"name": f"{color} kámen", "real": stone, "price": price})
        budget_g -= price
        left -= price
    left = int(left)
    coins = {"zl": int(left * 0.6), "st": int(left * 0.3 * 10), "md": int(round(left * 0.1 * 100))}
    out = {"coins": coins, "gems": gems, "jewels": jewels}
    if magic:
        out["magic"] = {"cursed": r.randint(1, 6) <= 2}
    return out


def treasure_total(t: dict) -> float:
    c = t["coins"]
    return c["zl"] + c["st"] / 10 + c["md"] / 100 + sum(g["price"] for g in t["gems"]) + sum(
        j["price"] for j in t["jewels"])


SECRET_NOTE = ("Tajné informace: zvláštní schopnosti ras a povolání, co postava sama vidí (trpasličí infravidění, "
               "krollův ultrasluch) a role v příběhu sděluj jen hráči, kterého se týkají. (PPZ PJ s. 117)")
EDIT_NOTE = ("PJ smí upravit hodnoty postavy (životy, vlastnosti, zkušenosti), když to vyžaduje děj – kletba, lektvar, "
             "zranění, odměna. (PPZ PJ s. 115)")
