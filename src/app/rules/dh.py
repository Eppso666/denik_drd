"""Pravidla Dračí Hlídky (Příručka pro hráče, 2021).

Tabulky jsou převzaté z kapitol Tvorba postavy, Herní mechaniky a Dovednosti.
Kostky: k10 pro ověřovací hody a pasti, k6 pro boj.
"""
from __future__ import annotations

import random

from .common import d, open_d6

SYSTEM = "dh"
NAME = "Dračí Hlídka"
SHORT = "DH"
DICE = ["k6", "k6+", "k10"]

ATTRS = ["SIL", "OBR", "ODO", "INT", "CHAR"]
ATTR_NAMES = ["Síla", "Obratnost", "Odolnost", "Inteligence", "Charisma"]

# Tabulka rodových atributů
RACES: dict[str, list[int]] = {
    "Člověk": [7, 7, 7, 7, 7],
    "Trpaslík": [10, 5, 10, 5, 5],
    "Elf": [6, 7, 5, 10, 9],
    "Barbar": [9, 8, 8, 5, 5],
    "Obr": [12, 3, 10, 3, 3],
    "Gnóm": [4, 10, 5, 9, 5],
    "Půlčík": [6, 9, 6, 7, 8],
}

# Dominantní vlastnosti povolání (+3)
CLASSES: dict[str, tuple[str, str]] = {
    "Válečník": ("SIL", "ODO"),
    "Hraničář": ("OBR", "INT"),
    "Alchymista": ("OBR", "ODO"),
    "Kouzelník": ("INT", "CHAR"),
    "Zloděj": ("OBR", "CHAR"),
    "Klerik": ("INT", "CHAR"),
}

MANA_NAME = {
    "Válečník": "Adrenalin",
    "Hraničář": "Duševní síla",
    "Alchymista": "Mana",
    "Kouzelník": "Mana",
    "Zloděj": "",
    "Klerik": "Přízeň",
}

# Zbraně a zbroje dle povolání: (název, útočnost, zranění, obrana, střelná), zbroj (název, kvalita)
START_GEAR: dict[str, tuple[tuple[str, int, int, int, bool], tuple[str, int] | None]] = {
    "Válečník": (("Krátký meč", 4, 1, 2, False), ("Prošívaná zbroj", 2)),
    "Hraničář": (("Krátký luk", 4, 0, 0, True), None),
    "Alchymista": (("Lehká kuše", 4, 1, 1, True), None),
    "Kouzelník": (("Dřevěná hůl", 5, 0, 1, False), None),
    "Zloděj": (("Lehká kuše", 4, 1, 1, True), None),
    "Klerik": (("Dřevěná hůl", 5, 0, 1, False), None),
}

# Tabulka základních dovedností: název -> výchozí vlastnost
SKILLS: dict[str, str] = {
    "Akrobacie": "OBR",
    "Atletika": "SIL",
    "Cizí jazyky": "INT",
    "Čtení a psaní": "INT",
    "Historie": "INT",
    "Jízda na zvířeti": "OBR",
    "Mechanika": "INT",
    "Plavání": "SIL",
    "Plížení": "OBR",
    "Postřeh": "INT",
    "První pomoc": "OBR",
    "Přežití v přírodě": "OBR",
    "Reflex": "OBR",
    "Řemesla": "OBR",
    "Umění": "CHAR",
    "Teologie": "INT",
    "Vůle": "CHAR",
    "Výdrž": "ODO",
    "Znalost přírody": "INT",
    "Zpracování zvěře": "OBR",
}

# Doporučené dovednosti pro začínající hráče (3 blízké na 3. stupni + 3 volitelné na 1.)
START_SKILLS: dict[str, list[tuple[str, int]]] = {
    "Válečník": [("Atletika", 3), ("První pomoc", 3), ("Výdrž", 3), ("Plavání", 1), ("Jízda na zvířeti", 1), ("Přežití v přírodě", 1)],
    "Hraničář": [("Přežití v přírodě", 3), ("První pomoc", 3), ("Znalost přírody", 3), ("Jízda na zvířeti", 1), ("Plavání", 1), ("Zpracování zvěře", 1)],
    "Alchymista": [("Znalost přírody", 3), ("Mechanika", 3), ("Čtení a psaní", 3), ("Reflex", 1), ("Postřeh", 1), ("Zpracování zvěře", 1)],
    "Kouzelník": [("Čtení a psaní", 3), ("Historie", 3), ("Cizí jazyky", 3), ("Vůle", 1), ("Postřeh", 1), ("Teologie", 1)],
    "Zloděj": [("Akrobacie", 3), ("Postřeh", 3), ("Reflex", 3), ("Umění", 1), ("Plížení", 1), ("Čtení a psaní", 1)],
    "Klerik": [("Čtení a psaní", 3), ("Teologie", 3), ("Vůle", 3), ("První pomoc", 1), ("Cizí jazyky", 1), ("Historie", 1)],
}

START_SKILL_POINTS = 3  # DH s. 32: tři dovednostní body na začátku (člověk +2 za Všestrannost)


def start_fixed_skills(cls: str) -> list[tuple[str, int]]:
    """Tři blízké dovednosti povolání na 3. stupni – postava je má pevně od začátku (DH s. 32)."""
    return [x for x in START_SKILLS.get(cls, []) if x[1] == 3]


def recommended_skills(cls: str) -> list[str]:
    """Doporučené volitelné dovednosti (v tabulce stupeň 1) – hráč si je může koupit za dovednostní body."""
    return [n for n, lvl in START_SKILLS.get(cls, []) if lvl == 1]


ADVANTAGE = 5  # Výhoda +5 / Nevýhoda −5


def bonus(value: int) -> int:
    """Tabulka oprav za atribut: 1 – −5, 2–3 – −4, …, 10–11 – 0, 12–13 – +1, … (+1 za každé 2 stupně)."""
    return value // 2 - 5


def generate_auto(race: str, cls: str, rng: random.Random | None = None) -> list[int]:
    """6× k6, nejnižší se škrtne, zbylých 5 se rozdělí (nejvyšší do dominantních), + rodový základ + 3 k dominantním."""
    return finalize(default_assignment(roll_attributes(rng)[:5], cls), race, cls)


def finalize(points: list[int], race: str, cls: str) -> list[int]:
    """Body z hodu (nebo rozdělení) + rodový základ + 3 k dominantním vlastnostem."""
    base = RACES[race]
    dom = CLASSES[cls]
    return [p + b + (3 if ATTRS[i] in dom else 0) for i, (p, b) in enumerate(zip(points, base))]


POINT_POOL = 20  # alternativní tvorba (DH s. 30): 20 bodů, do každé vlastnosti 1–6
POINT_MIN, POINT_MAX = 1, 6


def roll_attributes(rng: random.Random | None = None) -> list[int]:
    """Základní způsob (DH s. 28): 6× k6 – vrací všech šest hodů od nejvyššího (poslední se škrtá)."""
    return sorted((d(6, rng) for _ in range(6)), reverse=True)


def default_assignment(kept: list[int], cls: str) -> list[int]:
    """Rozdělení ponechaných pěti hodů: nejvyšší do dominantních vlastností povolání (hráč je může prohodit)."""
    dom = CLASSES[cls]
    order = [a for a in ATTRS if a in dom] + [a for a in ATTRS if a not in dom]
    vals = sorted(kept, reverse=True)[:5]
    assigned = dict(zip(order, vals))
    return [assigned[a] for a in ATTRS]


def roll_harsh(rng: random.Random | None = None) -> list[int]:
    """„Drsnější“ varianta po dohodě s PJ (DH s. 28): jen 5× k6 a čísla jdou popořadě SIL, OBR, ODO, INT, CHAR."""
    return [d(6, rng) for _ in range(5)]


# Rodové zvláštní schopnosti (DH s. 18–22): název, krátká připomínka vlastními slovy, strana
RACE_ABILITIES: dict[str, tuple[str, str, int]] = {
    "Barbar": ("Houževnatost", "Kdykoli se léčí (jakýmkoli způsobem), získá 2 životy navíc.", 19),
    "Člověk": ("Všestrannost", "2 dovednostní body navíc na začátku hry i při každém postupu na další úroveň.", 20),
    "Elf": ("Orlí zrak", "+2 ke všem ověřením ostrého zraku (Postřeh, Stopování…); ne k útoku ani obraně.", 20),
    "Gnóm": ("Zručnost", "+2 ke všem akcím jemné práce rukou (Řemesla, Umění, Mechanika, zámky…); "
                         "ne k akcím celého těla.", 21),
    "Obr": ("Hroší kůže", "+2 k Základní obraně (ZO) – už započteno v obraně.", 21),
    "Půlčík": ("Tichošlápek", "+2 ke všem nenápadným přesunům (Plížení, tichý pohyb); ne s hlučnou výbavou "
                             "nebo v botách.", 22),
    "Trpaslík": ("Vidění ve tmě", "Vidí i v naprosté tmě do 30 sáhů (v odstínech šedi).", 22),
}
RACE_ZO = {"Obr": 2}
RACE_HEAL_BONUS = {"Barbar": 2}
RACE_LEVEL_SKILL_POINTS = {"Člověk": 2}

# Doporučené vybavení pro začínající hráče (DH s. 31): společné + podle povolání, peníze podle povolání
START_KIT = ["Cestovní šaty", "Měšec", "Deka", "Kožená torna", "Železná zásoba", "Měch na vodu", "Obvazy",
             "Křesadlo"]
CLASS_KIT: dict[str, tuple[list[tuple[str, int]], int]] = {
    "Válečník": ([("Pochodeň (světlo)", 3), ("Lano (10 sáhů)", 1)], 2),
    "Hraničář": ([("Lano (10 sáhů)", 1), ("Lucerna", 1), ("Láhev oleje", 1), ("Toulec na šípy / šipky", 1),
                  ("Šíp (obyčejný)", 20)], 14),
    "Alchymista": ([("Alchymistická truhla (základní)", 1), ("Flakón", 5), ("Kotlík", 1),
                    ("Toulec na šípy / šipky", 1), ("Šipka (obyčejná)", 20)], 5),
    "Kouzelník": ([("Křída", 1), ("Psací potřeby", 1), ("Pergamen", 1)], 22),
    "Zloděj": ([("Velký vak", 1), ("Zlodějské vybavení", 1), ("Zrcátko", 1), ("Toulec na šípy / šipky", 1),
                ("Šipka (obyčejná)", 20)], 17),
    "Klerik": ([("Svěcená voda", 1), ("Obvazy", 1), ("Jehla a nit", 1)], 23),
}


def hit_points(attrs: list[int]) -> int:
    """Životy = 10 + oprava ODO."""
    return 10 + bonus(attrs[2])


def death_threshold(attrs: list[int]) -> int:
    """Hranice smrti = −(10 + ODO)."""
    return -(10 + bonus(attrs[2]))


def start_money(rng: random.Random | None = None) -> int:
    """Zlaťáky na začátku hry: 1k10 + 30."""
    return d(10, rng) + 30


def check(attr_bonus: int, level: int, difficulty: int, adv: int = 0, rng: random.Random | None = None):
    """Ověřovací hod: 1k10 + oprava + stupeň (+ výhoda ±5). Úspěch, pokud výsledek PŘEKONÁ obtížnost."""
    k = d(10, rng)
    total = k + attr_bonus + level + adv * ADVANTAGE
    return k, total, total > difficulty


def initiative(obr_bonus: int, rng: random.Random | None = None) -> tuple[int, int]:
    k = d(6, rng)
    return k, k + obr_bonus


def weapon_uc(weapon: dict, attrs: list[int]) -> int:
    """ÚČ = útočnost zbraně + SIL (boj tváří v tvář) / + OBR (střelecký souboj)."""
    idx = 1 if weapon.get("ranged") else 0
    return int(weapon.get("attack", 0)) + bonus(attrs[idx])


def base_defense(attrs: list[int], armor_quality: int, race: str | None = None) -> int:
    """ZO = OBR + kvalita zbroje (+2 obr – rodová schopnost Hroší kůže, DH s. 21)."""
    return bonus(attrs[1]) + armor_quality + RACE_ZO.get(race or "", 0)


def defense_oc(attrs: list[int], armor_quality: int, weapon_def: int, shield: int, race: str | None = None) -> int:
    """OČ = ZO + obrana zbraně + štít (boj tváří v tvář)."""
    return base_defense(attrs, armor_quality, race) + weapon_def + shield


def ranged_defense(attrs: list[int], armor_quality: int, shield: int, race: str | None = None) -> int:
    """Obrana proti střelbě = ZO + štít."""
    return base_defense(attrs, armor_quality, race) + shield


def wound(attack_total: int, defense_total: int, weapon_damage: int) -> int:
    """Zásah, pokud útok > obrana. Zranění = rozdíl + zranění zbraně (nejméně 1).

    Pozn.: přesné znění kapitoly „Boj a jeho pravidla“ ověř v příručce; vzorec ÚČ/OČ je z osobního deníku DH.
    """
    if attack_total <= defense_total:
        return 0
    return max(1, attack_total - defense_total + weapon_damage)


def combat_roll(exploding: bool, rng: random.Random | None = None) -> list[int]:
    return open_d6(rng) if exploding else [d(6, rng)]


# --- rozvoj postavy (kapitola Rozvoj postavy) --------------------------------------------------

# Tabulka dovednostních bodů: násobek úrovně za přestup
SKILL_POINTS = {"Válečník": 3, "Hraničář": 5, "Alchymista": 4, "Kouzelník": 3, "Zloděj": 8, "Klerik": 3}

# Tabulka zkušeností: úroveň 1–24
XP_TABLE = [0, 550, 1100, 2200, 4400, 8500, 15000, 24000, 36000, 51000, 69000, 90000, 114000, 141000, 170000,
            200000, 230000, 260000, 290000, 320000, 350000, 380000, 410000, 440000]
MAX_LEVEL = 24
ATTR_UP_EVERY = 3  # na každé třetí úrovni 2 charakterové body do dvou různých atributů


def xp_for_level(level: int) -> int | None:
    return XP_TABLE[int(level) - 1] if 1 <= int(level) <= MAX_LEVEL else None


def level_for_xp(xp: int) -> int:
    return max(i + 1 for i, v in enumerate(XP_TABLE) if xp >= v)


def attr_up_level(level: int) -> bool:
    return int(level) % ATTR_UP_EVERY == 0


def level_hp_roll(attrs: list[int], fixed: bool = False, rng: random.Random | None = None) -> tuple[int, int]:
    """Přírůstek životů = 1k6 + ODO (nebo pevně 3 + ODO), vždy alespoň 1."""
    k = 3 if fixed else d(6, rng)
    return k, max(1, k + bonus(attrs[2]))


# Duševní síla hraničáře (INT), mana kouzelníka (INT), přízeň klerika (CHAR): úroveň 1–6, sloupce stupeň 4–23
_COLS0 = 4
RANGER_POWER = {
    1: [4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13],
    2: [5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13, 14, 14, 15],
    3: [7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13, 14, 14, 15, 15, 16, 16],
    4: [8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13, 14, 14, 15, 15, 16, 16, 17, 17, 18],
    5: [10, 10, 11, 11, 12, 12, 13, 13, 14, 14, 15, 15, 16, 16, 17, 17, 18, 18, 19, 19],
    6: [11, 12, 12, 13, 13, 14, 14, 15, 15, 16, 16, 17, 17, 18, 18, 19, 19, 20, 20, 21],
}
WIZARD_MANA = {
    1: [2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12],
    2: [3, 4, 5, 5, 6, 7, 8, 8, 9, 10, 11, 11, 12, 13, 14, 14, 15, 16, 17, 17],
    3: [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23],
    4: [5, 6, 8, 9, 10, 11, 13, 14, 15, 16, 18, 19, 20, 21, 23, 24, 25, 26, 28, 29],
    5: [6, 8, 9, 11, 12, 14, 15, 17, 18, 20, 21, 23, 24, 26, 27, 29, 30, 32, 33, 35],
    6: [7, 9, 11, 12, 14, 16, 18, 19, 21, 23, 25, 26, 28, 30, 32, 33, 35, 37, 39, 40],
}
CLERIC_FAVOR = {
    1: [5, 6, 6, 7, 7, 7, 8, 8, 9, 9, 9, 10, 10, 11, 11, 11, 12, 12, 13, 13],
    2: [7, 8, 8, 9, 10, 10, 11, 11, 12, 13, 13, 14, 14, 15, 16, 16, 17, 17, 18, 19],
    3: [9, 10, 10, 11, 12, 13, 14, 14, 15, 16, 17, 18, 18, 19, 20, 21, 22, 22, 23, 24],
    4: [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29],
    5: [12, 13, 15, 16, 17, 18, 19, 21, 22, 23, 24, 25, 27, 28, 29, 30, 31, 33, 34, 35],
    6: [14, 15, 17, 18, 19, 21, 22, 24, 25, 26, 28, 29, 31, 32, 33, 35, 36, 38, 39, 41],
}
# Alchymista: mana a suroviny na začátku hry podle stupně OBR 4–21
ALCH_START_MANA = [20, 30, 40, 50, 60, 70, 75, 80, 90, 95, 100, 110, 120, 130, 145, 160, 180, 200]
ALCH_START_RAW = [90, 110, 125, 140, 155, 165, 175, 180, 185, 190, 200, 210, 220, 230, 240, 250, 260, 270]


def class_mana(cls: str, level: int, attrs: list[int]) -> int | None:
    """Mana / duševní síla / přízeň podle tabulek (úroveň 1–6; výše hodnota 6. úrovně). None = podle příručky ručně."""
    lvl = max(1, min(6, int(level)))
    if cls == "Hraničář":
        table, val = RANGER_POWER, attrs[3]
    elif cls == "Kouzelník":
        table, val = WIZARD_MANA, attrs[3]
    elif cls == "Klerik":
        table, val = CLERIC_FAVOR, attrs[4]
    elif cls == "Alchymista" and int(level) == 1:
        return ALCH_START_MANA[max(0, min(len(ALCH_START_MANA) - 1, attrs[1] - 4))]
    else:
        return None
    if val < _COLS0:
        return 0
    return table[lvl][min(len(table[lvl]) - 1, val - _COLS0)]


def alch_start_raw(attrs: list[int]) -> int:
    return ALCH_START_RAW[max(0, min(len(ALCH_START_RAW) - 1, attrs[1] - 4))]


# Únava (kapitola Užitečné informace): hranice únavy = 10 + ODO
def fatigue_limit(attrs: list[int]) -> int:
    return 10 + bonus(attrs[2])


def fatigue_state(points: int, attrs: list[int]) -> tuple[str, int]:
    lim = fatigue_limit(attrs)
    if points > 2 * lim:
        return "Zcela vyčerpaný", -6
    if points > lim:
        return "Unavený", -3
    return "Svěží", 0


# Pohyblivost dle rasy (+ OBR); naložení ji snižuje o čtvrtinu za každý násobek nosnosti
RACE_MOVE = {"Barbar": 30, "Trpaslík": 20, "Člověk": 30, "Půlčík": 20, "Elf": 30, "Gnóm": 20, "Obr": 40}
RACE_SIZE = {"Člověk": "B", "Trpaslík": "A", "Elf": "B", "Barbar": "B", "Obr": "C", "Gnóm": "A", "Půlčík": "A"}


def movement(race: str, attrs: list[int], load_ratio: float = 0) -> int:
    import math
    base = RACE_MOVE.get(race, 30) + bonus(attrs[1])
    over = max(0, math.ceil(load_ratio) - 1) if load_ratio > 1 else 0
    return max(0, math.ceil(base * max(0.0, 1 - 0.25 * over)))


# --- Společníci (DH: zvířecí přítel hraničáře s. 60–61, přítel kouzelníka s. 104–105) --------------------------
# Hodnoty: obtížnost ochočení / vyvolání, životy, velikost, pohyblivost, ÚČ, základní obrana, OČ, postřeh.
# U přítele kouzelníka „L“ v životech, maně a kouzlech = úroveň kouzelníka (vzorec z tabulky).
ANIMAL_FRIENDS = {
    "Pes": {"diff": 5, "hp": 13, "size": "A", "move": 45, "uc": "(1+4/+1) = 5/+1 zuby", "zo": "(1+1) = 2 srst",
            "oc": "(1+1+3) = 5", "perc": 5, "note": "Stopař a hlídač: Výhoda +5 ke stopování; varuje na 40 sáhů."},
    "Vlk": {"diff": 9, "hp": 15, "size": "A", "move": 45, "uc": "(2+4/+1) = 6/+1 zuby", "zo": "(2+1) = 3 srst",
            "oc": "(2+1+3) = 6", "perc": 3, "note": "Lovec a bojovník: Výhoda +5 k lovu; těžko se ochočuje."},
    "Sokol": {"diff": 7, "hp": 10, "size": "A1", "move": 70, "uc": "(0+3/+2) = 3/+2 spáry", "zo": "(4+0) = 4 peří",
              "oc": "(4+0+3) = 7", "perc": 8, "note": "Orientace: Výhoda +5; předsunutá hlídka, vidí z výšky."},
}
WIZARD_FRIENDS = {
    "Krysa": {"diff": 10, "hp": (5, 2), "size": "A0", "move": 30, "mana": (5, 1), "spells": (2, 1),
              "uc": "(−3+3/+1) = 0/+1 zuby", "zo": "(5+0) = 5 srst", "oc": "(5+0+3) = 8", "perc": 3,
              "note": "Malá a rychlá, pronikne kamkoli, skvěle plave; o jídlo se postará sama."},
    "Kočka": {"diff": 11, "hp": (9, 2), "size": "A1", "move": 30, "mana": (4, 1), "spells": (2, 1),
              "uc": "(−1+3/+0) = 2/+0 zuby", "zo": "(4+0) = 4 srst", "oc": "(4+0+3) = 7", "perc": 5,
              "note": "Vidí ve tmě; samotu snáší lépe – bez pána vydrží dvakrát déle."},
    "Sova": {"diff": 12, "hp": (7, 2), "size": "A1", "move": 60, "mana": (6, 1), "spells": (3, 1),
             "uc": "(−2+3/+2) = 1/+2 spáry", "zo": "(3+0) = 3 peří", "oc": "(3+0+3) = 6", "perc": 7,
             "note": "Skvělý zrak a sluch, nejvíc many a kouzel; přes den spí."},
}
COMPANION_PAGE = {"zvíře": "DH s. 60–61", "přítel": "DH s. 104–105"}
COMPANION_NOTE = {
    "zvíře": ("Zvířecího přítele získá hraničář volitelnou schopností Ochočování. Může to být jakékoli zvíře – pes, vlk "
              "a sokol jsou nejčastější, jiné si zapiš sám. S každou úrovní, kterou postava se zvířetem získá, +3 k "
              "maximu životů; každá třetí taková úroveň dá 1 bod na ÚČ nebo základní obranu (a s ní OČ) a +1 postřeh."),
    "přítel": ("Přítele povolá kouzelník rituálem Vyvolání přítele. Životy, mana a počet kouzel rostou s úrovní "
               "kouzelníka (+2 životy, +1 mana a jedno kouzlo za každou úroveň spolu). Kouzlí myšlenkou, sdílí kouzla, "
               "která kouzelník umí. Když zahyne, kouzelník už tvora stejného druhu nepovolá."),
}


def companion_kind(cls: str) -> str | None:
    return {"Hraničář": "zvíře", "Kouzelník": "přítel"}.get(cls)


def companion_template(kind: str, name: str, level: int) -> dict:
    """Výchozí hodnoty společníka podle tabulky (u přítele kouzelníka dopočítané pro úroveň)."""
    if kind == "přítel":
        t = WIZARD_FRIENDS[name]
        return {"hp": t["hp"][0] + t["hp"][1] * level, "mana": t["mana"][0] + t["mana"][1] * level,
                "spells": t["spells"][0] + t["spells"][1] * level, "size": t["size"], "move": t["move"],
                "uc": t["uc"], "zo": t["zo"], "oc": t["oc"], "perc": t["perc"], "diff": t["diff"], "note": t["note"]}
    t = ANIMAL_FRIENDS.get(name)
    if not t:
        return {"hp": 10, "size": "A", "move": 30, "uc": "", "zo": "", "oc": "", "perc": 3, "diff": 7, "note": ""}
    return {k: t[k] for k in ("hp", "size", "move", "uc", "zo", "oc", "perc", "diff", "note")}


def companion_growth(kind: str, since: int, level: int) -> dict:
    """Co přibylo od chvíle, kdy je společník s postavou (pro zobrazení)."""
    n = max(0, int(level) - int(since))
    if kind == "přítel":
        return {"hp": 2 * n, "mana": n, "spells": n}
    return {"hp": 3 * n, "points": n // 3, "perc": n // 3}
