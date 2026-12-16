"""Dračí hlídka – doplňkové mechaniky: pád, tonutí, kritická zranění, netradiční bojové situace,
cestování, únava, průzkum podzemí, pasti pro PJ a vichry many.

Jen čísla a krátké připomínky vlastními slovy s odkazem na stranu pravidel DH.
"""
from __future__ import annotations

import random

from .common import d

# ------------------------------------------------------------------------------- pád z výšky (s. 35)
FALL_PAGE = "DH s. 35"
FALL_TABLE = [("2,1–4", 1), ("4,1–6", 3), ("6,1–8", 6), ("8,1–10", 10), ("10,1–12", 15), ("12,1–14", 21),
              ("14,1–16", 28)]


def fall_dice(height: float, planned: bool = False) -> int:
    """Počet k6 za pád: do 2 sáhů nic, pak za každé započaté 2 sáhy kumulativně 1k6, 2k6, 3k6… (1, 3, 6, 10…).
    Plánovaný skok se počítá jako pád o 2 sáhy nižší."""
    h = float(height) - (2 if planned else 0)
    if h <= 2:
        return 0
    import math
    n = math.ceil((h - 2) / 2 - 1e-9)
    return n * (n + 1) // 2


def roll_k6(n: int, rng: random.Random | None = None) -> list[int]:
    r = rng or random
    return [r.randint(1, 6) for _ in range(max(0, n))]


# ------------------------------------------------------------------------------- tonutí a dušení (s. 35)
DROWN_PAGE = "DH s. 35"
DROWN_NOTE = ("Připravená postava vydrží bez dechu 1k10 + ODO + Výdrž kol (nejméně 1); nepřipravená začne ztrácet "
              "životy hned další kolo. Pak ztrácí 1k6, 2k6, 3k6… životů za kolo. V bezvědomí jí do 5 minut musí "
              "někdo poskytnout První pomoc (OBR vs. X, obvykle 8), jinak umírá.")


def breath_rounds(odo_bonus: int, vydrz: int, rng: random.Random | None = None) -> tuple[int, int]:
    k = (rng or random).randint(1, 10)
    return k, max(1, k + odo_bonus + vydrz)


# ------------------------------------------------------------------------------- kritický útok, krvácení (s. 175–178)
CRIT_PAGE = "DH s. 175–177"
CRIT_NOTE = ("Kritický útok: padnou-li při útoku aspoň 2 šestky a cíl je zraněn, za každou šestku kromě první se hází "
             "1k6 – tolik životů cíl ztrácí každé další kolo (krvácení), dokud není ošetřen (První pomoc OBR vs. 14, "
             "léčivé kouzlo, prosba či lektvar) nebo nezemře. Platí, jen když útočník má aspoň o 2 šestky víc než "
             "obránce. Kritická obrana: 2 šestky při aktivní obraně tváří v tvář – útočník utrpí vážné zranění. "
             "Na tvory, kteří nekrvácejí, nepůsobí.")
FIRST_AID_DIFF = 14
UNCONSCIOUS_BLEED_CAP = 2  # v bezvědomí ztrácí krvácením nejvýš 2 životy za kolo (s. 177)
HEAL_NOTE = ("Mez vyřazení 0 životů: bezvědomí, žádná akce. Na 0 leží 1k10 směn, pak má 1 život; pod 0 se uzdravuje "
             "2 životy za 8 hodin. Spánek (8 h) +2 životy a −10 bodů únavy; odpočinek jednou denně +1 život. "
             "Pod hranicí smrti postava umírá (DH s. 177–178).")


def crit_dice(sixes: int, defender_sixes: int = 0) -> int:
    """Kolik k6 krvácení přidá kritický útok (0 = žádný)."""
    if sixes < 2 or sixes - defender_sixes < 2:
        return 0
    return sixes - 1


def bleed_tick(hp: int, bleed: int) -> int:
    """Ztráta životů za kolo krvácení (v bezvědomí nejvýš 2)."""
    if bleed <= 0:
        return 0
    return min(bleed, UNCONSCIOUS_BLEED_CAP) if hp <= 0 else bleed


# ------------------------------------------------------------------------------- netradiční bojové situace (s. 173–176)
SIT_PAGE = "DH s. 173–176"
# id, název, úprava útoku, úprava obrany, připomínka
SITUATIONS = [
    ("zaloha", "Útok ze zálohy", 5, 0, "Výhoda +5; překvapený cíl se brání jen Základní obranou."),
    ("lezici", "Útok na ležícího", 5, 0, "Výhoda +5 k útoku; jak se ležící brání, určí PJ."),
    ("neviditelny", "Neviditelný protivník", -5, -5, "On má Výhodu +5 k útoku i obraně (tady jako −5 tobě)."),
    ("strelba_blizko", "Střelba na blízko (< 2 sáhy)", -5, 0, "Střelný či vrhací útok na protivníka blíž než 2 sáhy."),
    ("kryt_pul", "Poloviční kryt", 0, 3, "Kryješ se aspoň částečně (bedna, cimbuří) – proti střelbě +3."),
    ("kryt_34", "Třičtvrteční kryt", 0, 5, "Kryje tě větší část těla (pavéza, střílna) – +5."),
    ("vyhoda", "Výhoda", 5, 0, "Příznivá okolnost +5 (PJ)."),
    ("nevyhoda", "Nevýhoda", -5, -5, "Nepříznivá okolnost −5 (PJ)."),
]
OUTNUMBERED_MAX = 3  # přesila: −1 k obraně za každého útočníka navíc, nejvýš −3; obklíčit lze nejvýš třemi
SIT_NOTES = [
    "Obrana proti střelbě: ZO + štít + k6 (zbraň nepomůže); nemůžeš-li se bránit, jen ZO.",
    "Kouzlení a vzývání proseb: postava se nebrání aktivně – jen Základní obrana.",
    "Boj na plocho: k zranění se nepřičítá zranění zbraně, bez kritických zranění; pod mezí vyřazení omdlí (0 životů).",
    "Beze zbraně: útočnost i obrana rukou 0 (zloděj má schopnost Boj beze zbraně).",
    "Dvě zbraně: útočíš jednou, druhou se bráníš – atributy zbraní se nesčítají (kromě válečnické školy).",
    "Útok na bezbranného: obrana 0, automaticky kritické zranění ¼ maxima životů za kolo; jen zblízka, ne na vel. D+.",
    "Útěk: odpoutání OBR vs. OBR ostatních; pronásledování 1k10 + Pohyblivost + Atletika (sáhy za kolo); "
    "sprint vydrží 1k10 + ODO + Výdrž kol.",
]


def situation_mods(active: set[str], outnumbered: int = 0) -> tuple[int, int, list[str]]:
    uc = oc = 0
    names = []
    for sid, name, du, do, _n in SITUATIONS:
        if sid in active:
            uc += du
            oc += do
            names.append(name)
    if outnumbered:
        n = max(0, min(OUTNUMBERED_MAX, int(outnumbered)))
        oc -= n
        names.append(f"přesila −{n}")
    return uc, oc, names


# ------------------------------------------------------------------------------- cestování a únava (s. 185–188)
TRAVEL_PAGE = "DH s. 186"
TERRAINS = ["Cesta", "Pláně", "Lesy", "Hory", "Bažiny"]
TRAVEL = [("Pěšky – průzkum", [1, 1, 0.5, 0.5, 0.5]), ("Pěšky – běžně", [5, 4, 2, 2, 1.5]),
          ("Pěšky – spěch", [9, 8, 5, 5, 3]), ("Na koni – krok", [8, 6, 5, 4, 3]),
          ("Na koni – klus", [16, 12, 10, 8, None]), ("Na koni – cval", [32, 24, 20, None, None]),
          ("Na koni – trysk", [64, 48, None, None, None]), ("Povoz – běžně", [6, 5, 1, 1, 1]),
          ("Povoz – spěch", [12, 10, 4, 3, 2])]
TRAVEL_NOTE = ("Míle za hodinu. Průzkum v lese, horách a bažinách 0–1 míle. Naložení nad nosnost i únava (unavený "
               "½, vyčerpaný ¼) rychlost snižují.")


def travel_speed(mode: str, terrain: str) -> float | None:
    row = dict(TRAVEL).get(mode)
    if not row or terrain not in TERRAINS:
        return None
    return row[TERRAINS.index(terrain)]


FATIGUE_PAGE = "DH s. 188"
# činnost, body únavy, fyzická (* – naložení a zbroj bez síly přidávají)
FATIGUE_ACTIONS = [("Boj (3 kola)", 2, True), ("Chůze (1 hodina)", 1, True), ("Jízda (1 hodina)", 1, True),
                   ("Plavání (1 směna)", 2, True), ("Šplh (1 směna)", 1, True), ("Kouzlení (¼ many)", 2, False),
                   ("Praktická činnost (1 hodina)", 2, False)]
FATIGUE_NOTE = ("Hladová postava (půl dne bez jídla) platí za každou činnost dvojnásobek. Zbroj bez potřebné síly +3 "
                "a naložení +1 za každý násobek nosnosti u činností označených *. Odpočinek −1 bod za hodinu, "
                "spánek (8 h) −10 bodů.")


def fatigue_cost(base: int, physical: bool, hungry: bool = False, heavy_armor: bool = False,
                 load_multiple: int = 0) -> int:
    pts = base
    if physical:
        pts += (3 if heavy_armor else 0) + max(0, int(load_multiple))
    return pts * (2 if hungry else 1)


# ------------------------------------------------------------------------------- průzkum podzemí (s. 189–192)
EXPLORE_PAGE = "DH s. 189–192"
EXPLORE = [
    ("Světlo", "Pochodeň svítí asi 2 směny, lucerna s olejem asi 4 hodiny; jasně 5 sáhů a dalších 5 matně. "
               "Kdo nese světlo, je vidět; ostatní mají Nevýhodu −5 na Postřeh zrakem mimo světlo."),
    ("Rychlost průzkumu", "Opatrný průzkum ve tmě asi 30 sáhů za směnu, za denního světla až desetkrát víc."),
    ("Naslouchání", "Zastav se a poslouchej (aspoň 3 kola), pak hod INT + Postřeh; PJ řekne, co slyšíš."),
    ("Hledání", "Prohledání místa 3 × 3 sáhy zabere asi směnu; INT + Postřeh. Čím přesněji popíšeš, kde hledáš, "
                "tím lepší šance."),
    ("Vyrážení dveří", "SIL + Atletika vs. obtížnost; na sáh překážky nejvýš 2 postavy, pomocník přičte SIL + "
                       "Atletiku (aspoň 1). Každý další pokus +1 k obtížnosti, po směně odpočinku se vrací."),
    ("Stopování", "Hraničářova dovednost (INT): hod jednou za hodinu nebo při změně terénu; kdo ji nemá, přičte "
                  "jen INT a postupuje poloviční rychlostí."),
    ("Hlídky", "Hlídky se střídají po několika hodinách podle počtu členů; kouzelník by měl spát celou noc, aby ráno "
               "mohl meditovat."),
    ("Jídlo a voda", "Železná zásoba: 3 porce denně (21 na týden); vody asi litr a půl denně, obři dvojnásobek."),
]


# ------------------------------------------------------------------------------- pasti pro PJ (s. 33–34)
TRAP_PAGE = "DH s. 33–34"
TRAP_NOTE = ("Past: 1k10 + oprava atributu (+ dovednost, pokud pomůže) musí být VYŠŠÍ než nebezpečnost. "
             "Výhoda +5 / Nevýhoda −5 podle okolností.")
DH_TRAPS = [("Padající kámen", "OBR", 8, "1k6 zranění"), ("Jáma s bodci", "OBR", 10, "pád 2–4 sáhy, 1k6 + 2"),
            ("Šipka z otvoru", "OBR", 9, "1k6, možná jed"), ("Otrávená jehla v zámku", "ODO", 10, "jed podle PJ"),
            ("Sklapávací podlaha", "OBR", 11, "pád do nižšího patra"), ("Plynová past", "ODO", 9, "Nevýhoda −5 na 1 hodinu"),
            ("Kyvadlo s ostřím", "OBR", 12, "2k6 zranění"), ("Runa omámení", "INT", 10, "bezvědomí 1k6 kol"),
            ("Zavalení chodby", "SIL", 12, "1k6 + uvěznění"), ("Iluze bezpečné cesty", "INT", 11, "chodba do slepé uličky")]
DANGER_LEVELS = [("snadná", 5, 7), ("střední", 8, 10), ("obtížná", 11, 13), ("smrtící", 14, 17)]


def trap_generate(level: str | None = None, rng: random.Random | None = None) -> dict:
    r = rng or random
    name, attr, base, effect = r.choice(DH_TRAPS)
    lvl = next((x for x in DANGER_LEVELS if x[0] == level), None)
    danger = r.randint(lvl[1], lvl[2]) if lvl else base
    return {"name": name, "attr": attr, "danger": danger, "effect": effect,
            "level": lvl[0] if lvl else "podle pasti"}


def trap_roll(attr_bonus: int, danger: int, skill: int = 0, rng: random.Random | None = None):
    k = (rng or random).randint(1, 10)
    total = k + attr_bonus + skill
    return k, total, total > danger


# ------------------------------------------------------------------------------- vichry many (s. 193) – pomůcka PJ
STORM_PAGE = "DH s. 193"
STORM_NOTE = ("Pravidla DH popisují vichry many jen slovně: mana proudí, jinde je slabá, jinde ve vírech. Kouzelník "
              "je dokáže vycítit a nasát z nich část energie. Čísla níže jsou NÁVRH PRO PJ (domácí pravidlo), "
              "ne text pravidel.")
# síla, popis, nasátí many (navíc k běžnému +1k6), vliv na kouzla
STORMS = [("Bezvětří", "mana je tu řídká", "nasátí jen 1k6/2", "obtížnost kouzel +2"),
          ("Vánek", "běžné proudění", "běžně 1k6", "bez vlivu"),
          ("Vichr", "silný proud many", "+1k6 navíc", "kouzla o 1 kolo delší, obtížnost +1"),
          ("Vír", "mohutný vír, jiskří vzduch", "+2k6 navíc", "Divoká magie: při neúspěchu 1k6 zranění sesilateli"),
          ("Bouře many", "magická bouře, vlasy se ježí", "+3k6 navíc", "kouzla nepředvídatelná – PJ hází 1k10: 1–3 selže")]


def storm_generate(rng: random.Random | None = None) -> dict:
    r = rng or random
    k = r.randint(1, 10)
    idx = 0 if k <= 2 else 1 if k <= 6 else 2 if k <= 8 else 3 if k == 9 else 4
    name, desc, absorb, eff = STORMS[idx]
    return {"roll": k, "name": name, "desc": desc, "absorb": absorb, "effect": eff,
            "duration": f"{d(6)} směn" if idx >= 2 else "trvale (místo)"}


# ------------------------------------------------------------------------------- víra (s. 183–184)
FAITH_PAGE = "DH s. 133, 183–184"
FAITH_NOTE = ("Boha (s doménou) vybírá hráč s PJ – z Příručky PJ nebo vlastního. Bohové světla i temnoty umějí "
              "ochranné aury, léčení a pomoc; doména mění hlavně průvodní jevy proseb. Na první úrovni jsou prosby "
              "všech kleriků podobné.")
SIDES = ["Světlo", "Temnota"]
