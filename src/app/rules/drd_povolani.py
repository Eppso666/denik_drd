"""Podklady PJ k povoláním DrD 1.6 (PPZ PJ s. 102–107, PPP PJ s. 113–122).

Jen čísla a krátké připomínky vlastními slovy s odkazem na stranu – žádné texty pravidel.
"""
from __future__ import annotations

import math

# =============================================================================================== Válečník
# Odhad soupeře (PPZ PJ s. 102; od 6. úrovně PPP PJ s. 113)
ESTIMATE_TIMES = ["1 kolo", "3 kola", "10 kol", "30 kol", "1 směna"]
ESTIMATE_WATCH = [15, 20, 25, 30, 35]   # pozorování (a do 5. úrovně i přímý boj)
ESTIMATE_DIRECT = [20, 30, 40, 50, 55]  # přímý boj od 6. úrovně
ESTIMATE_SAME = {1: 0, 2: 3, 3: 5, 4: 10}  # bonus za boj se stejným typem nestvůry (5. a další +15)
ESTIMATE_PAGE = "PPZ PJ s. 102, PPP PJ s. 113"


def estimate_chance(level: int, time_idx: int, fight_no: int = 1, direct: bool = True, untrained: bool = False,
                    two_params: bool = False, fencer_humanoid: bool = False) -> int:
    """Šance válečníka odhadnout parametr soupeře v %."""
    level = max(1, int(level))
    advanced = level >= 6
    table = ESTIMATE_DIRECT if (advanced and direct) else ESTIMATE_WATCH
    pct = level + table[max(0, min(len(table) - 1, time_idx))]
    pct += ESTIMATE_SAME.get(fight_no, 15 if fight_no >= 5 else 0)
    if untrained:
        pct -= 5 if (fencer_humanoid and level >= 10) else 10
    if two_params and advanced:
        pct -= 5
    if fencer_humanoid and advanced:
        pct += 8 if level >= 10 else 5
    return max(0, pct)


def estimate_result(roll: int, chance: int) -> tuple[str, int | None]:
    """Výsledek odhadu: („přesně“ | „výš“ | „níž“ | „neví“, odchylka v %).

    Úspěch → skutečná hodnota. Neúspěch: liché číslo → oznam vyšší, sudé → nižší, zhruba o tolik %,
    o kolik hod přesáhl šanci. Šance 0 a méně → válečník nemá představu.
    """
    if chance <= 0:
        return "neví", None
    if roll <= chance:
        return "přesně", 0
    return ("výš" if roll % 2 else "níž"), roll - chance


# =============================================================================================== Hraničář
FLAMMABILITY = [("papír, suchý pergamen", 95), ("suché dřevo", 85), ("mokré dřevo", 60), ("textil", 55),
                ("kůže", 35), ("kov (jen magicky)", 1), ("kámen (jen magicky)", 1)]
FLAMMABILITY_PAGE = "PPZ PJ s. 103"
TELEPATHY_NOTE = ("Slyší myšlenky živých tvorů, ne magických (ani kouzelníkových přátel); hraničář i kouzelník při "
                  "kouzlení, meditaci a zaostřování vůle mají mysl uzavřenou (PPZ PJ s. 103, 106).")

# Druid – nepřirozené chování zvířat (PPP PJ s. 114)
ANIMALS = [("přímý boj", 40, "1 kolo"), ("pozorování při boji", 30, "3 kola"), ("pozorování v klidu", 20, "1 směna")]
ANIMALS_PAGE = "PPP PJ s. 114"


def animal_chance(level: int, mode: int, intervals: int = 0) -> int:
    """+2 % za každou úroveň nad 6., +3 % za každý uplynulý interval pozorování."""
    return ANIMALS[mode][1] + 2 * max(0, int(level) - 6) + 3 * max(0, int(intervals))


# Druid – kontakt s hvozdem (PPP PJ s. 114–115)
CONTACT_LOSS = {"kovová zbraň": 1, "štít": 2, "zbroj": 3}  # % za každý den nošení
CONTACT_GAIN_DAY = 1  # % za den v hvozdu bez železa
CONTACT_HELPERS = {"přání": 3, "prosba": 6, "stesk": 12, "nářek": 18}
CONTACT_PAGE = "PPP PJ s. 114–115"


def contact_after(contact: int, days: int, worn: list[str] | tuple = (), in_forest: bool = False,
                  helper: str | None = None) -> int:
    loss = sum(CONTACT_LOSS.get(w, 0) for w in worn)
    gain = CONTACT_GAIN_DAY if (in_forest and not worn) else 0
    v = contact + days * (gain - loss) + (CONTACT_HELPERS.get(helper or "", 0) if helper else 0)
    return max(0, min(100, v))


# Chodcův meč (PPP PJ s. 115)
SWORD_NOTE = ("Základ SZ 5/0, pro chodce 7/0; démon z vyšší sféry ho může zdvojnásobit (chodec nejvýš 14/0, ostatní 10/0). "
              "Nový meč chodec ovládne za 1k6+5 dní; s démonem se ujasní příkazy v mysli. (PPP PJ s. 115)")

# =============================================================================================== Alchymista
MAGENERGY_ITEMS = [("žalud posvátného dubu", "1–5"), ("zlaté kapradí", "5–10"), ("kořen mandragory", "15–45"),
                   ("ostny dikobraza", "1–6"), ("křídla netopýra obecného", "1–2"), ("křídla netopýra obřího", "5–10"),
                   ("játra huňáče modrého", "10–20"), ("roh nosorožce", "16–25"), ("ostny z ocasu gorgony", "33–99"),
                   ("vejce gryfa", "55–100"), ("dračí vejce", "100–300")]
MAGENERGY_PAGE = "PPZ PJ s. 103–104"
MAGENERGY_PRICE = "Koupit jde jen výjimečně, obvykle 10–30 zl za mag."
SEEING_NOTE = ("Vidí jen aktivní magenergii (kouzlo, které právě působí). Prohledat 1 místo trvá 1 směnu. "
               "Najde-li neviděného, nemá proti němu postih −4, dokud mu nezmizí z očí. (PPZ PJ s. 103)")


def distil_chance(base: int, lab: str = "dílna", bad_conditions: int = 0, mags: int = 0, material_quarters: int = 0) -> int:
    """Šance destilace (PPP PJ s. 116): laboratoř +5 (vlastní +8), horší podmínky až −15,
    −1 % za každých započatých 10 magů nad 500, asi −5 % za čtvrtku objemu suroviny nad 10. Nejvýš 99 %."""
    pct = int(base) + {"laboratoř": 5, "vlastní laboratoř": 8}.get(lab, 0) - min(15, max(0, int(bad_conditions)))
    if mags > 500:
        pct -= math.ceil((mags - 500) / 10)
    pct -= 5 * max(0, int(material_quarters))
    return max(0, min(99, pct))


def staff_damage_chance(mags_last_24h: int, mags_in_staff: int) -> int:
    """Elementální hůl: šance poškození = (odebraná za 24 h + v holi) ÷ 10, nahoru (PPP PJ s. 116)."""
    return math.ceil((max(0, mags_last_24h) + max(0, mags_in_staff)) / 10)


def bomb_estimate_chance(base: int, level: int, days_before: int = 0, hours_before: int = 24) -> int:
    """Odhad životnosti bomby, ohnivé hlíny a rachejtle (PPP PJ s. 117): základ lučby + úroveň,
    −5 % za každý další den před výbuchem, +5 % za každé 2 hodiny pod 24 hodin."""
    pct = int(base) + int(level) - 5 * max(0, int(days_before))
    if days_before <= 0 and hours_before < 24:
        pct += 5 * ((24 - max(0, hours_before)) // 2)
    return max(0, pct)


# Lektvary – předávkování, návyk, dozvuk (PPZ PJ s. 104)
OVERDOSE_FROM = 4          # 4. lektvar za den
OVERDOSE_DANGER = 5        # past na odolnost, nebezpečnost 5, každá další dávka +2
OVERDOSE_EFFECT = "1–6 směn jako při kritické dávce, 1 směnu vyřazen, ztráta 3–8 životů"
POTION_PAGE = "PPZ PJ s. 104"


def overdose_danger(doses_today: int) -> int | None:
    """Nebezpečnost pasti na odolnost za n-tou dávku za den (od 4.), jinak None."""
    if doses_today < OVERDOSE_FROM:
        return None
    return OVERDOSE_DANGER + 2 * (doses_today - OVERDOSE_FROM)


def addiction_penalty(days_using: int, days_without: int) -> int:
    """Návyk: po 7 dnech denního pití; každý den bez lektvaru postih −1 navíc od 8. dne (orientačně)."""
    if days_using < 7:
        return 0
    return -max(0, int(days_without))


ADDICTION_NOTE = ("Po 7 dnech denního pití: další den bez lektvaru postih −1 (útok, obrana, iniciativa) a každý den "
                  "o 1 víc (od −2 ztrácí iniciativu). Lektvar postihy smaže do dalšího dne; vyléčení 1–10 směn. Den bez "
                  "lektvaru sníží závislost o 1, po −3 touží po čemkoliv magickém. (PPZ PJ s. 104)")
AFTERTASTE_NOTE = "Dozvuk: 3 lektvary téhož druhu za 3 dny → za 1–6 h po třetím nějaký dozvuk podle PJ. (PPZ PJ s. 104)"


# Jedy – rozložení ztráty životů v čase (PPP PJ s. 117–118)
def poison_schedule(total_hp: int, duration_units: int, start_after: int = 0) -> list[tuple[int, int]]:
    """[(jednotka od otravy, ztráta v ní)] – celkem rozloženo rovnoměrně, zaokrouhleno nahoru kumulativně."""
    out = []
    per = total_hp / max(1, duration_units)
    done = 0
    for i in range(1, duration_units + 1):
        cum = min(total_hp, math.ceil(per * i - 1e-9))
        out.append((start_after + i, cum - done))
        done = cum
    return out


# =============================================================================================== Kouzelník
FAMILIAR_CHANCE = {"Havran": 90, "Kočka": 85, "Ďáblík": 80}
FAMILIAR_NOTE = "Nepodaří-li se, zkouší znovu na každé další úrovni. (PPZ PJ s. 105)"
INVIS_NOTICE = "Neviditelná postava jako objekt pro postřeh: nápadnost −30 až −40 % (bez rasového bonusu). (PPZ PJ s. 105)"
HYPNOSIS_NOTE = ("Jen jeden jednoduchý, jednoznačný příkaz na jedno seslání; složitý nebo vágní příkaz se splní "
                 "po svém. (PPZ PJ s. 105)")
SPELL_NOTES = [
    ("Poslání", "Úkol přes 3 dny: 15 % za den, že ho postava plní dobrovolně (ověř ve 4. den). Neposlechnutí: "
                "snížení vlastnosti nebo horní hranice životů. (PPP PJ s. 118)"),
    ("Fata morgána", "Odhalit iluzi: past, nebezpečnost −1 za každou směnu přesvědčování. (PPP PJ s. 118)"),
    ("Dveřník", "Zůstane-li v něm víc než polovina těla, tvor je mrtev; menší část = procentuální ztráta životů. "
                "Nejde seslat, kde je ukryt cizorodý předmět. (PPP PJ s. 118)"),
    ("Rozptyl kouzla", "Nestačí-li magenergie na všechno, ruší se nejdřív kouzla s nejmenší sesílací hodnotou; "
                       "plošná před kouzly na tvory. (PPP PJ s. 118)"),
    ("Dubl", "Zranitelnost A, B, C, D, G, I, J, K, L, N, P; životy podle úrovně kouzelníka. (PPP PJ s. 118)"),
    ("Podrobování", "Oběti musí vzít poslední skutečný život. Zvykání na fyzické schopnosti rasy 3–8 dní (známá rasa "
                    "2–7 hodin). Stupně vnímání: minimální / nízký / střední. (PPP PJ s. 118–119)"),
]


# =============================================================================================== Magie
def indefinite_spell(base_per_round: int, declared_max: int, wanted_rounds: int) -> tuple[bool, int]:
    """Kouzlo s neurčitou magenergií (PPZ PJ s. 106): (povedlo se v plné síle?, skutečný počet kol).
    Základ za kolo > ohlášené maximum → nepovede se (0 kol)."""
    if base_per_round <= 0 or base_per_round > declared_max:
        return False, 0
    rounds = declared_max // base_per_round
    return rounds >= wanted_rounds, min(rounds, wanted_rounds)


SCROLL_DANGER = 6           # čtení svitku: past Žvt + Int ~ 6 (poučený o svitcích 1)
SCROLL_DANGER_TRAINED = 1
SCROLL_KNOW_DANGER = 16     # poznat svitek: past Int ~ 16, −1 za každou příležitost ho prohlédnout
SCROLL_EXPLOSION = "Zničený svitek vybuchne: 1–3 životy za každých započatých 10 magů. (PPZ PJ s. 107)"
SCROLL_PAGE = "PPZ PJ s. 107"


def scroll_danger(trained: bool) -> int:
    return SCROLL_DANGER_TRAINED if trained else SCROLL_DANGER


# Iniciativa při kouzlení (PPP PJ s. 121)
def casting_ini_bonus(cls: str, level: int, branch: str | None = None) -> int:
    level = int(level)
    if cls == "Kouzelník":
        return 4 if level >= 16 else 3 if level >= 11 else 2 if level >= 6 else 1
    if cls == "Hraničář":
        if branch == "Druid":
            return 3 if level >= 13 else 2 if level >= 7 else 1
        if branch == "Chodec":
            return 2 if level >= 16 else 1
        return 1
    return 1


CASTING_INI_NOTE = ("Bonus k iniciativě má kdokoli při kouzlení; svitek: v 1. kole nic (lámání pečeti), u vícekolového "
                    "svitku od 2. kola +1. Rychlost +6 × počet jednokolových kouzel, protoplazma −3. (PPP PJ s. 121)")
MEDITATION_NOTE = ("Meditace a zaostření vůle jen po skutečném, nerušeném spánku. Vyrušený kouzelník ztrácí životy, "
                   "hraničář jen magenergii a nic nezíská. (PPZ PJ s. 105–106)")
METAMORPH_NOTE = ("Metamorfóza mění postavu se vším, co má (i tvory do velikosti A0). Odložená věc se vrátí do původní "
                  "podoby až s postavou. (PPZ PJ s. 107)")

# =============================================================================================== Zloděj
def lock_key_penalty(mags: int) -> int:
    """Lupičův klíč: −10 % úspěšnosti zaklep za každý mag nad 6 (PPP PJ s. 120)."""
    return -10 * max(0, int(mags) - 6)


def treasure_estimate(price: float, roll: int, chance: int) -> tuple[str, int, int]:
    """Odhad ceny šperku lupičem (PPP PJ s. 120): (směr, násobek, oznámená cena zaokrouhlená na desítky zl).
    Neúspěch: liché → výš, sudé → níž; násobek = (hod − šance) ÷ 10 + 1, zaokrouhleno na celé číslo."""
    if roll <= chance:
        return "přesně", 1, int(round(price, -1)) or int(price)
    factor = int(math.floor((roll - chance) / 10 + 1 + 0.5))
    told = price * factor if roll % 2 else price / factor
    return ("výš" if roll % 2 else "níž"), factor, int(round(told, -1)) or int(round(told))


JEWEL_NOTE = ("Cena šperku ≈ váha kovu (zpracování asi polovina ceny kovu) + kameny (Pravidla pro začátečníky). "
              "Magický šperk +10 až 30 zl za každý mag potřebný k výrobě; historická cena podle oblasti. (PPP PJ s. 120)")
CITY_LEVELS = [("1–1 000 obyvatel", "1–3"), ("1 001–10 000", "4–6"), ("10 001–100 000", "7–10"),
               ("100 001–1 000 000", "11–14")]
CITY_PAGE = "PPP PJ s. 121"
