"""Pravidla pro experty – příručka PJ (PPE PJ s. 111–130), DrD 1.6.

Jen čísla a krátké připomínky vlastními slovy s odkazem na stranu. Hráčská část PPE (tabulky úrovní,
zkušeností a kouzel oborů nad 15. úroveň) v podkladech chybí – tady je jen to, co dává příručka PJ.
"""
from __future__ import annotations

import math

# =============================================================================================== Vývoj postav
STAGES = [("16.–22.", "40–50 let", "První setkání s mocnými",
           "Družina slouží mocným (iluminátům), získává tituly, léno, hrad; úkoly se zdají nevinné."),
          ("23.–30.", "50–60 let", "Hrdinové našich dní",
           "Vrchol slávy: vlastní hrady, sítě, nová kouzla; legendy, poslové králů, obří intriky."),
          ("31.–36.", "60 a více let", "Hledání moudrosti",
           "Zákonitosti světa, filozofie, cesty mezi dimenzemi; družina se často rozpadá na mocné samotáře.")]
STAGES_PAGE = "PPE PJ s. 111–113"
DEATH_NOTE = ("Postavy stárnou bez zvláštních pravidel. Hrdinská smrt patří spíš k vrcholu kariéry (25.–30. úroveň), "
              "nenápadný smířený odchod k moudrým (31.–36.). (PPE PJ s. 113)")

# =============================================================================================== Válečník
ESTIMATE_TIMES = ["1 kolo", "3 kola", "10 kol", "30 kol", "1 směna"]
ESTIMATE_LOOK = [0, 5, 10, 15, 20]     # prohlížení v klidu (nový sloupec)
ESTIMATE_WATCH = [15, 20, 25, 30, 35]
ESTIMATE_DIRECT = [20, 30, 40, 50, 55]
ESTIMATE_MODES = {"prohlížení": ESTIMATE_LOOK, "pozorování": ESTIMATE_WATCH, "přímý boj": ESTIMATE_DIRECT}
ESTIMATE_SAME = {1: 0, 2: 3, 3: 5, 4: 10}
ESTIMATE_PAGE = "PPE PJ s. 114"


def params_penalty(n: int) -> int:
    """Postih za víc údajů současně: 2 → −5, 3 → −8, víc → −10."""
    return 0 if n <= 1 else -5 if n == 2 else -8 if n == 3 else -10


def expert_estimate(level: int, mode: str, time_idx: int, fight_no: int = 1, params: int = 1,
                    untrained: bool = False, fencer: bool = False, humanoid: bool = True,
                    dumb_big: bool = False) -> int:
    """Šance odhadu soupeře od 16. úrovně (PPE PJ s. 114).

    Šermíř proti humanoidovi od 16. úrovně +10 %, od 22. bez postihu za nepřirozený výcvik.
    Bojovník proti nehumanoidní nestvůře velikosti C+ s inteligencí 0–1: od 16. +5 %, od 24. +8 %, od 30. +10 %;
    od 20. úrovně postih za nepřirozený výcvik jen −5 %.
    """
    level = int(level)
    table = ESTIMATE_MODES.get(mode, ESTIMATE_DIRECT)
    pct = level + table[max(0, min(4, time_idx))]
    pct += ESTIMATE_SAME.get(fight_no, 15 if fight_no >= 5 else 0)
    pct += params_penalty(params)
    if fencer and humanoid:
        if level >= 16:
            pct += 10
        if untrained and level < 22:
            pct -= 10
    else:
        if dumb_big and not humanoid:
            pct += 10 if level >= 30 else 8 if level >= 24 else 5 if level >= 16 else 0
        if untrained:
            pct -= 5 if level >= 20 else 10
    return max(0, pct)


REPUTATION_NOTE = ("Pověst (bojovník od 16. úrovně): působí jen na tvory s inteligencí 2–8; silní tvorové se raději "
                   "dohodnou než riskovat souboj. (PPE PJ s. 114–115)")
FEINT_NOTE = "Vymyšlené finty šermíře porovnej s existujícími – výhody vyvaž postihy. (PPE PJ s. 115)"

# =============================================================================================== Hraničář, druid, chodec
DRUID_MOVE = [(11, 15, 1), (16, 20, 2), (21, 99, 3)]
DRUID_MOVE_PAGE = "PPE PJ s. 116"


def druid_move_bonus(difficulty: int) -> int:
    """Bonus k pohyblivosti druida v lese podle náročnosti terénu."""
    return next((b for lo, hi, b in DRUID_MOVE if lo <= difficulty <= hi), 0)


RANGER_NOTES = [
    ("Rozsah kouzel", "Na nehmotné tvory působí hraničářova kouzla jen čtvrtinou; na ďábly ani démony vůbec. (s. 115)"),
    ("Neutralizuj jed", "Od 16. úrovně; u paralyzujících jedů postih za ochromení na polovinu (nahoru). (s. 115)"),
    ("Magický střeh", "Skupiny: I fyzická, II psychická, III útočná, IV ochranná; iluze a poznávací kouzla nechrání. "
                      "Odražené psychické kouzlo: kouzelník 1–6 kol dezorientován. (s. 115)"),
    ("Chodcův meč", "Zvýšení obrany: záporná OZ jen na 0, nulová na +1, kladná na dvojnásobek, nejvýš +7. "
                    "Zvýšení síly: nejvýš dvojnásobek, nejvýš 14; útočnost ne. (s. 120)"),
    ("Okruh slyšitelnosti", "Nápadnost normální chůze v přírodě asi 20 %, −1 % za každých 10 sáhů; plížení navíc "
                            "bonus obratnosti. Lov: nenápadné přiblížení sníží past o 1–3. (s. 120)"),
    ("Frekventovaná cesta", "Aspoň sáh široká, nejméně 50 osob denně – lesní kouzla tam působí jako mimo hvozd. (s. 120)"),
    ("Druidův srp", "Na 16. úrovni dostane zlatý srp; znesvěcení nebo ztráta ohrozí kariéru. (s. 115–116)"),
]

# Hvozd (s. 116–119)
FOREST_STAGES = ["III", "IV", "V"]
FOREST_REACT = {"III": 5, "IV": 25, "V": 66}  # reakce hvozdu na podnět (%)
FOREST_AWAKEN = [
    ("10 pokácených stromů", "1"), ("silné systematické kácení", "20 za den"), ("použití ohně", "1"),
    ("vypálení mýtiny", "5"), ("lesní požár", "500"), ("život pohlcený velkým zlým stromem", "2"),
    ("násilná smrt inteligentní bytosti", "1"), ("orientace / temnota / najdi bytost", "1 / 2 / 2"),
    ("láska lesa, hněv lesa, nenávist lesa", "20"), ("pouto krve / lásky / života", "100 / 200 / 500"),
    ("zabitý hraničář", "50 + jeho magenergie"), ("zabitý druid", "100 + jeho magenergie"),
    ("každých 20 magů kouzelnických kouzel ve hvozdu", "1"), ("odčaruj nemrtvé, odvrať posla živlů", "1 za 20 magů"),
    ("odraz mentální souboj – zrcadlení / převedení", "20 / 50 + co dá kouzelník"),
    ("vyvolej velký zlý strom", "50"), ("síla lesa", "⅓ sesílací magenergie")]
# Samovolné sesílání (SS) a skrze druida (SSD) podle stupně III/IV/V (None = nemožné)
FOREST_CAST = {
    "Temnota": ((None, None), (40, 50), (80, 80)), "Bludička": ((None, None), (40, 50), (80, 80)),
    "Čarovná mlha": ((None, None), (40, 50), (80, 80)), "Svolej druidy": ((None, None), (40, 50), (80, 80)),
    "Zaharaš": ((None, None), (40, 50), (80, 80)),
    "Láska lesa": ((33, 36), (66, 60), (99, 100)), "Hněv lesa": ((33, 36), (66, 60), (99, 100)),
    "Nenávist lesa": ((33, 36), (66, 60), (99, 100)),
    "Odčaruj nemrtvé": ((None, None), (33, 40), (66, 70)), "Odvrať posla živlů": ((None, None), (33, 40), (66, 70)),
    "Rozšiř hvozd": ((None, None), (33, 40), (66, 70)), "Rychlý růst": ((None, None), (33, 40), (66, 70)),
    "Vyvolej velký zlý strom": ((None, None), (33, 40), (66, 70)),
}
# Zrušení sesílání druidových kouzel hvozdem (III/IV/V); šance − úroveň druida (kromě lásky a nenávisti lesa)
_BLOCK_A = (40, 80, 120)
_BLOCK_C = (33, 66, 99)
FOREST_BLOCK = {**{n: _BLOCK_A for n in ["Orientace", "Temnota", "Najdi bytost", "Pouto krve", "Pouto lásky",
                                         "Pouto života", "Bludička", "Čarovná mlha", "Mluv se zvířaty", "Odstínění",
                                         "Oko zření", "Posílení kouzel", "Zaharaš"]},
                "Láska lesa": (100, 100, 100), "Nenávist lesa": (100, 100, 100), "Hněv lesa": (66, 99, 120),
                **{n: _BLOCK_C for n in ["Odčaruj nemrtvé", "Odraz mentální souboj", "Odvrať posla živlů",
                                         "Rozšiř hvozd", "Rychlý růst", "Rychlé vadnutí", "Síla lesa",
                                         "Vyvolej velký zlý strom"]}}
FOREST_PAGE = "PPE PJ s. 116–119"


def forest_cast(spell: str, stage: str, via_druid: bool = False, druid_level: int = 0) -> int | None:
    row = FOREST_CAST.get(spell)
    if not row:
        return None
    ss, ssd = row[FOREST_STAGES.index(stage)]
    v = ssd if via_druid else ss
    if v is None:
        return None
    return max(0, v - (int(druid_level) if via_druid else 0))


def forest_block(spell: str, stage: str, druid_level: int) -> int | None:
    row = FOREST_BLOCK.get(spell)
    if not row:
        return None
    v = row[FOREST_STAGES.index(stage)]
    if spell in ("Láska lesa", "Nenávist lesa"):
        return v
    return max(0, v - int(druid_level))


def forest_hate_danger(stage_idx: int) -> int:
    """Nenávist lesa: past Žvt + Int ~ 6 + stupeň probuzenosti (I = 1 … V = 5)."""
    return 6 + int(stage_idx)


def wither_danger(area_sahu2: int) -> int:
    """Rychlé vadnutí části hvozdu: 6 + 1 za každých započatých 100 čtverečních sáhů."""
    return 6 + math.ceil(max(0, area_sahu2) / 100)


FOREST_NOTES = ("Hvozd v mentálním souboji jako druid 36. úrovně s Int a Chr 31; každý odebraný život = 2 magy. "
                "Objekt se silou lesa má 1/100 probouzecí magenergie. Pouto života: hvozd odmítne, částečně odmítne "
                "(nenávist lesa), nebo přijme – kruh stromů 100 sáhů, druid na V. stupeň. (PPE PJ s. 117–119)")

# =============================================================================================== Alchymista
THEURG_NOTES = [
    ("Bhutové", "Zranitelní jen bílou střelou (N) a odvrať posla živlů; zasažené území – „každý třetí dům“, "
                "každý ztratí asi třetinu životů. (s. 121)"),
    ("Artefakty", "Čtvrtý artefakt potřebuje asi 160 životů; cenu ber z Tabulky převodů. (s. 121)"),
    ("Sféra Zezael", "Styk s ní končí vždy fatálním neúspěchem. (s. 122)"),
]
VENOM_NOTE = ("Preparace mrtvoly: 1 směna, 1–3 dávky jedu (pyrofor nebo hraničář od 16.), šance jako lučba. Manipulace "
              "živým tvorem: poloviční šance (nahoru), 1 směna, 1–3 dávky, znovu nejdřív za 12 h; fatální = sám otráven. "
              "Sérum: síla i nebezpečnost jedu na polovinu, podat před příznaky. (PPE PJ s. 122)")
CHRYSOPRASE = [("Převleky", 4), ("Získání důvěry", 2), ("Objevení mechanismu", 3), ("Objevení objektu", 3),
               ("Zneškodnění mechanismu", 4), ("Otevření objektu", 4), ("Šplhání po zdech", 2), ("Skok z výšky", 2),
               ("Tichý pohyb", 1), ("Schování ve stínu", 2), ("Vybírání kapes", 4), ("Nenápadnost", 5),
               ("Odhad lidí", 4), ("Imitace hlasu", 2), ("Útěk z pout", 2), ("Klamání pláštěm", 2), ("Antiplášť", 1),
               ("Odhad úrovně města", 5), ("Prchání", 4), ("Zahánění", 3), ("Vytáhnutí znalosti", 4),
               ("Přesvědčování", 3)]
CHRYSOPRASE_CHARGES = [360, 240, 120]  # dobít jde nejvýš třikrát
CHRYSOPRASE_PAGE = "PPE PJ s. 122–123"
# Tabulka požáru: materiál → (vznik puma, blesk, zia, rozšíření %, zhasne, poškození)
FIRE = [("země", 50, 10, 30, 5, "rychle", "1"), ("dřevo", 75, 80, 80, 85, "pomalu", "1"),
        ("živé dřevo", 50, 50, 60, 10, "pomalu", "1"), ("hlína", 40, 5, 40, 20, "rychle", "½"),
        ("kámen", 30, 1, 50, 15, "rychle", "⅓"), ("střecha", 85, 90, 90, 75, "pomalu", "1")]
FIRE_PAGE = "PPE PJ s. 123–124"
FIRE_NOTE = ("Obyčejné pumy: vznik jen čtvrtinový. Zia jako kulový blesk I. stupně, každý vyšší stupeň +5 %. Rychle "
             "hasnoucí oheň zhasne po 3 h, pomalu po 6 h; po hodinách se šíří na sousední hexy. Hasič s vodou a "
             "vědrem −5 % k rozšíření na 1 hex. Průchod ohněm: 2–7 životů za kolo, past Odl ~ 1 (+1 každé kolo) "
             "~ nic/ztráta orientace.")


def fire_start(material: str, source: str, zia_stage: int = 1, ordinary_bomb: bool = False) -> int:
    row = next(r for r in FIRE if r[0] == material)
    v = {"puma": row[1], "blesk": row[2], "zia": row[3]}[source]
    if source == "zia":
        v += 5 * max(0, int(zia_stage) - 1)
    if source == "puma" and ordinary_bomb:
        v = v // 4
    return min(100, v)


def fire_spread(material: str, firefighters: int = 0) -> int:
    row = next(r for r in FIRE if r[0] == material)
    return max(0, row[4] - 5 * max(0, int(firefighters)))


# =============================================================================================== Kouzelník
WIZARD_NOTES = [
    ("Dotyk upíra, duševní rozštěp", "Kletby – spravedlivá nebo nespravedlivá podle situace; může je sejmout chodec. (s. 124)"),
    ("Odzbrojení", "Nebezpečnost pasti − úroveň démona v kouzelné zbrani; u štítu − úroveň obranného démona. (s. 124)"),
    ("Povolej bytost", "Zranitelnost C, D, I, J, K, L, N 2, P; ZSM 13. (s. 124)"),
    ("Naslouchání kouzlům", "Spící kouzelník kouzla neslyší; probudí ho jen silné kouzlo (stovky magů). (s. 124)"),
    ("Mág", "Magičtí tvorové v mentálním souboji jen v obraně a nezvyšují SUM/SOM. Ovládnout lze bytosti se "
            "zranitelností M i O. Nadměrné temné schopnosti mění přesvědčení. (s. 124–125)"),
    ("Čarodějova hůl", "Odebere-li najednou víc magů, než je úroveň, 10 % prasknutí; víc než dvojnásobek 20 % atd. (s. 125)"),
]
DIFF_TABLE = [(0, 10, 2.0), (11, 20, 1.8), (21, 30, 1.6), (31, 40, 1.4), (41, 50, 1.2), (51, 60, 1.0), (61, 999, 0.8)]
RECOGNIZE = [(1, 2, 0), (3, 8, 18), (9, 14, 46), (15, 19, 79), (20, 999, 99)]
NEW_SPELL_PAGE = "PPE PJ s. 125–126"


def staff_crack_chance(level: int, mags_taken: int) -> int:
    """Čarodějova hůl: 10 % za každý násobek úrovně, o který odebraná magenergie přesáhne úroveň."""
    if level <= 0 or mags_taken <= level:
        return 0
    return 10 * math.ceil(mags_taken / level - 1)


def new_spell_mags(avg_lives: float, roll: int, chance: int) -> tuple[float, float]:
    """Vymýšlení kouzla: základ = průměr ubíraných/přidávaných životů ÷ 2 (1 mag = 2 životy),
    násobek podle rozdílu šance a hodu. Vrací (základ, výsledná magenergie)."""
    base = avg_lives / 2
    diff = max(0, int(chance) - int(roll))
    mult = next(m for lo, hi, m in DIFF_TABLE if lo <= diff <= hi)
    return base, round(base * mult, 2)


def recognize_chance(known_in_school: int, spell_known: bool = True, only_watched: bool = False) -> int:
    v = next(p for lo, hi, p in RECOGNIZE if lo <= known_in_school <= hi)
    if only_watched:
        return v // 4
    return v if spell_known else v // 2


# =============================================================================================== Zloděj – sicco
CITY_LEVELS = [("1–1 000", "1–3"), ("1 001–10 000", "4–6"), ("10 001–100 000", "7–10"),
               ("100 001–1 000 000", "11–14"), ("1 000 001–10 000 000", "15–18")]
CITY_FIX = [(-10 ** 9, -300, 0), (-299, -100, -1), (-99, 0, -2), (1, 100, -1), (101, 200, 0), (201, 300, 1),
            (301, 10 ** 9, 2)]
SICCO_PAGE = "PPE PJ s. 128–129"
SICCO_NOTES = ("Šifrování: past při luštění zašifruj má sicco o 2 nižší. Nečitelnost od 16. úrovně: nebezpečnost "
               "nepovoleného čtení a vnuknutí + bonus za úroveň. Úroveň města nikdy pod 1.")


def city_fix(satisfaction: int) -> int:
    """Oprava úrovně města podle průměrné spokojenosti obyvatel za poslední dva roky."""
    return next(f for lo, hi, f in CITY_FIX if lo <= satisfaction <= hi)


# =============================================================================================== Magie – převody
CONVERT_UNITS = ["mag", "život", "zl", "Kč (1994)", "čet"]
CONVERT = {  # kolik jednotek sloupce dostaneš za 1 jednotku řádku
    "mag": [1, 2, 8, 1000, 4], "život": [0.5, 1, 4, 500, 2], "zl": [0.125, 0.25, 1, 125, 0.5],
    "Kč (1994)": [0.001, 0.002, 0.008, 1, 0.004], "čet": [0.25, 0.5, 2, 250, 1]}
CONVERT_PAGE = "PPE PJ s. 130"
CONVERT_NOTE = ("Všechny převody jsou ztrátové (ve hře vždy v horším kurzu) a některé zakázané či nedoporučené – "
                "magie není práce, kouzlem nejde vyrobit peníze ani jídlo. Čet = člověko-týden jídla. Kč z roku 1994 "
                "jen pro odhad cen.")
MAGIC_NOTES = [
    ("Démoni", "Inteligence nad 12 se dá domluvit, skutečně mluví od 21. Sféra původu = nejnižší sféra s takovými "
               "démony (často Zezael). Démoni posedlosti: neúmyslně při neúspěchu, úmyslně je volají temní theurgové. (s. 129)"),
    ("Počítání magenergie", "Ať si hráč u každého předmětu zapisuje magy a PJ jen občas kontroluje. (s. 129)"),
    ("Poznávání svitků", "Kouzelník (čaroděj i mág) od 16. úrovně má bonus 1–8 k pasti Int ~ 16 podle situace. (s. 129)"),
    ("Nové doplňky", "Nejvýš dva nové doplňky na úroveň, tvůrčí práce aspoň měsíc. Dodatečná pravidla přizpůsob "
                     "existujícím, nevymýšlej zbytečně nová. (s. 129–130)"),
]


def convert(value: float, frm: str, to: str) -> float:
    return value * CONVERT[frm][CONVERT_UNITS.index(to)]
