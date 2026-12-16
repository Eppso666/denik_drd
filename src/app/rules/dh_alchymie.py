"""Alchymie Dračí hlídky (DH s. 64–89): mana a suroviny, destilace, recepty.

Jen čísla a krátká připomínka účinku vlastními slovy s odkazem na stranu.
recept: (název, mana, suroviny, základ, trvání, výroba, obtížnost, obor, strana, účinek)
"""
from __future__ import annotations

# Mana a suroviny na začátku hry podle OBR (s. 64)
START = {4: (20, 90), 5: (30, 110), 6: (40, 125), 7: (50, 140), 8: (60, 155), 9: (70, 165), 10: (75, 175),
         11: (80, 180), 12: (90, 185), 13: (95, 190), 14: (100, 200), 15: (110, 210), 16: (120, 220), 17: (130, 230),
         18: (145, 240), 19: (160, 250), 20: (180, 260), 21: (200, 270)}
CONTAINERS = [("Běžný flakón", 40, None), ("Křišťálový flakón", 100, None), ("Váček many", 150, None),
              ("Základní truhla (30×20×20)", 200, 500), ("Větší truhla (30×35×35)", 400, 1200),
              ("Cestovní truhla (40×60×60)", 600, 3000)]
# Vidění many: úspěch hodu → nejmenší množství, které alchymista postřehne (s. 65)
SEEING = [(26, 1, "nepatrné (jednotky)"), (24, 3, "nepatrné (jednotky)"), (22, 5, "nepatrné (jednotky)"),
          (20, 10, "malé (desítky)"), (18, 25, "malé (desítky)"), (16, 50, "malé (desítky)"),
          (14, 100, "střední (stovky)"), (12, 250, "střední (stovky)"), (10, 500, "velké (nad pět set)"),
          (8, 750, "velké (nad pět set)"), (6, 1000, "obrovské (tisíce)"), (4, 5000, "nezměrné (nad pět tisíc)")]
DISTIL_SOURCES = [("Bábelský narcis", 60, 2), ("Čarobýlí", 1, 1), ("Hlava medúzy", 400, 40), ("Křídla netopýra", 1, 20),
                  ("Roh jednorožce", 300, 30), ("Šupina baziliška", 10, 2), ("Zlaté kapradí", 40, 10),
                  ("Žalud posvátného dubu", 5, 3)]
DISTIL_NOTE = ("Efektivita destilace za hodinu = 1k10 + OBR + Destilace many; nejvýš 16 h, předmět se pak znehodnotí. "
               "Proměna na suroviny: až 100 za směnu. (DH s. 64–66)")


def start_stock(obr: int) -> tuple[int, int]:
    obr = max(4, min(21, int(obr)))
    return START[obr]


def seeing_threshold(total: int) -> tuple[int, str] | None:
    """Z výsledku hodu na Vidění many: (nejmenší postřehnutelné množství, popis), nebo None."""
    for need, amount, label in SEEING:
        if total >= need:
            return amount, label
    return None


def distil(roll_total: int, hours: int, available: int) -> int:
    return max(0, min(int(available), int(roll_total) * max(0, min(16, int(hours)))))


R: list[tuple] = [
    ("Bomba", 0, 35, "železná koule, zápalná šňůra", "ihned", "10 minut", 8, "základní", 69,
     "Výbuch v okruhu 5 sáhů: 2k6+4 životů; šňůra 10 coulů = 1 kolo."),
    ("Dýmovnice", 0, 25, "listí (zápalná šňůra)", "5 minut", "10 minut", 6, "základní", 69,
     "Hustý dým v kruhu 10 sáhů, viditelnost 1 sáh, kašel."),
    ("Kouzelný inkoust", 4, 6, "olej", "–", "5 minut", 6, "základní", 69,
     "Voděodolný inkoust na 5 stran; varianty neviditelný, světélkující, mizející."),
    ("Lakmusový papírek (10 ks)", 1, 5, "pergamen", "ihned", "10 minut", 6, "základní", 70,
     "Určí jed, kyselinu nebo lektvar (zezelená); i otravu z krve."),
    ("Lektvar Medvědí síly", 30, 35, "zvířecí krev šelmy", "2 směny", "10 minut", 6, "základní", 70,
     "+3 k opravě za SIL; po vyprchání 5 bodů únavy. Četnost 24 h."),
    ("Lektvar Mucholapka", 15, 10, "pivo, pryskyřice", "1 směna", "5 minut", 8, "základní", 70,
     "Lezení po zdech a stropě; A 2, B 4, C 6 sáhů za kolo. Četnost 12 h."),
    ("Lektvar Neutralizace", 5, 10, "3 dcl lihu", "ihned", "5 kol", 8, "základní", 70,
     "Zruší účinky všech působících lektvarů a vynuluje četnost (ne jedy)."),
    ("Lektvar Ranhojič", 5, 15, "víno", "ihned", "5 minut", 6, "základní", 71,
     "Vyléčí 1k6+2 životů, nebo zastaví krvácení kritického zranění. Četnost 12 h."),
    ("Lektvar Rychlost", 12, 20, "voda, ještěrčí ocásky", "1 minuta", "2 minuty", 8, "základní", 71,
     "Dvojnásobná rychlost, útok i obrana navíc, +2 obrana, iniciativa a hody na OBR. Četnost 24 h."),
    ("Lektvar Změny velikosti", 25, 30, "koňská / oslí moč", "2 směny", "10 minut", 8, "základní", 71,
     "Zvětší (koňská) nebo zmenší (oslí) o jednu třídu velikosti. Četnost 24 h."),
    ("Univerzální protijed", 5, 10, "voda, uhlí", "ihned", "1 minuta", 6, "základní", 71,
     "Zneškodní jed s nebezpečností pod 7, silnější sníží na polovinu. Četnost 2 h."),
    ("Zápalná šňůra", 0, 5, "lano, šňůra, liána", "1 kolo / 10 coulů", "5 minut", 6, "základní", 72,
     "Stabilně hořící šňůra k odpalu výbušnin."),
    ("Zředěný líh", 0, 10, "alkohol", "–", "2 směny", 6, "základní", 72,
     "Čištění a dezinfekce (10 použití); hořlavý."),
]
R += [
    ("Boty vodoměrky", 85, 200, "boty + 10 vodoměrek", "–", "2 dny", 10, "od 2. úrovně", 77,
     "Chůze po vodě, sněhu, bahně a tekutém písku, rychlost poloviční."),
    ("Čarovný štít", 80, 45, "štít", "–", "2 dny", 8, "od 2. úrovně", 77, "Kvalita štítu o 1 vyšší."),
    ("Chodecký plášť", 40, 50, "plášť", "–", "24 hodin", 8, "od 2. úrovně", 77,
     "Nepromokavý, v zimě hřeje, v létě chladí."),
    ("Jed Dorfův spánek", "5+X", 30, "voda, makovice", "4 hodiny", "20 minut", 8, "od 2. úrovně", 77,
     "Pozření; past ODO vs. 1 (+1 za každých 5 many): hluboký spánek po 15 minutách."),
    ("Jed Vosí žihadlo", 0, 40, "voda, jedovaté byliny", "do prvního zásahu", "20 minut", 8, "od 2. úrovně", 78,
     "Na zbraň (5 šípů / 1 čepel); past ODO vs. 6: šíp −2 životy, čepel −10; pozřený −5 každou směnu."),
    ("Kouzelný luk", 40, 100, "luk, koňské žíně, olej", "–", "2 dny", 8, "od 2. úrovně", 78,
     "Útočnost a zranění +1, dostřel +30 sáhů."),
    ("Krvavé ostří", 30, 30, "dýka", "–", "3 hodiny", 8, "od 2. úrovně", 78, "Útočnost a zranění dýky +1, stále ostrá."),
    ("Lektvar Améba", 30, 20, "vaječný bílek, mléko", "2 směny", "10 minut", 12, "od 2. úrovně", 79,
     "Promění v průhledný sliz s výbavou: projde škvírou, leze po zdech; obyčejné zbraně ¼, oheň 2×. Četnost 24 h."),
    ("Lektvar Mrazužár", 35, 60, "líh/olej + květ divizny nebo heřmánku", "1 směna", "5 minut", 8, "od 2. úrovně", 79,
     "Ochrana proti chladu nebo žáru; ohnivá a ledová kouzla poloviční. Četnost 12 h."),
    ("Lektvar Životabudič", 40, 15, "rum, býčí žlázy", "2 hodiny", "5 minut", 8, "od 2. úrovně", 79,
     "2 hodiny bez únavy, potom dvojnásobné vyčerpání. Četnost 5 dnů."),
    ("Prsten varování", 40, 35, "prsten, sklíčko, fetiš", "–", "24 hodin", 8, "od 2. úrovně", 80,
     "Zahřeje se a svítí, je-li tvor (z fetiše) blíž než 100 sáhů."),
    ("Sliz", 5, 10, "pryskyřice", "–", "2 minuty", 8, "od 2. úrovně", 80,
     "Na 5 kol slepí cokoli; rozpojit SIL vs. 20."),
]
R += [
    ("Amulet many", "140+20", 148, "přívěsek a ametyst", "–", "2 dny", 12, "Krystaly a energie", 81,
     "Zásobník many pro kouzelníka: za každý přídavný bod 1 mana, 1 za kolo."),
    ("Caldorova maska", "90+30", 60, "libovolná maska", "1 směna", "2 dny", 14, "Magické předměty", 81,
     "Změní vzhled obličeje na někoho viděného; 2 přídavné many za směnu."),
    ("Čelenka porozumění", 50, 100, "čelenka", "–", "24 hodin", 10, "Hvězdné sestavy", 82,
     "Rozumí cizí řeči a písmu (sám v nich nekomunikuje); vyrábět v poledne."),
    ("Černé světlo", 15, 20, "fosfor, skleněná koule", "ihned", "2 hodiny", 10, "Nestabilní substance", 82,
     "Vrh; za 3 kola záblesk: nemrtví a nevidění do 15 sáhů ztratí 3k10 životů."),
    ("Čočky nočního vidění", "60+5", 30, "oči nočního tvora", "–", "3 hodiny", 10, "Alchymistická anatomie", 82,
     "Vidění ve tmě v odstínech šedi asi 6 hodin, pak hodina odpočinku v roztoku many."),
    ("Elixír Metamorfózy", 70, 12, "0,1 l lihu, vzorek cíle", "6 hodin", "2 minuty", 12, "Lektvary a elixíry", 82,
     "Proměna v tvora ze vzorku (velikost ±1 třída): tělo, atributy, životy a fyzické schopnosti. Četnost 24 h."),
]
R += [
    ("Elixír Proti lykantropii", 40, 35, "0,1 l lihu, vlčí mor", "ihned / 24 h", "2 směny", 14, "Lektvary a elixíry", 83,
     "Vyléčí lykantropii, podaný před prvním úplňkem; později jen tlumí projevy na 24 h. Četnost 24 h."),
    ("Elixír Sedmibýlí", 18, 22, "0,1 l lihu, byliny", "ihned", "20 minut", 10, "Lektvary a elixíry", 83,
     "Vyléčí 3k6 + 6 životů, zastaví otravu krve. Četnost 24 h."),
    ("Elixír Zapomnění", 35, 10, "0,1 l lihu, makovice", "1 směna", "5 kol", 8, "Lektvary a elixíry", 83,
     "Pijící 1 směnu nevnímá okolí a pak si nic z toho nepamatuje."),
    ("Gaistova lampa", "60+100", 60, "broušená čočka a lucerna", "1 kolo", "2 hodiny", 10, "Magické předměty", 83,
     "Kužel zeleného světla na 5 sáhů prosvítí dřevo i kámen (ne kov); 5 přídavné many za kolo."),
    ("Kovožrout", 45, 40, "kyselina", "2 směny", "2 směny", 8, "Nestabilní substance", 84,
     "Při styku s kovem ho rozežere (meč za minutu, řetěz za 5 minut)."),
    ("Kvantogen", "40+90", 60, "drahokam", "–", "24 hodin", 12, "Krystaly a energie", 84,
     "Krystal taví materiál: 3 přídavné many za kolo, 1 coul hloubky a 10 coulů délky."),
    ("Létající koště", 315, 15, "koště", "–", "24 hodin", 14, "Hvězdné sestavy", 84,
     "Let asi 60 sáhů za kolo, unese 130 liber; vyrábět o slunovratu."),
    ("Meč Požírač duší", 110, 80, "meč", "dle krmení démona", "24 hodin", 12, "Hvězdné sestavy", 84,
     "Démon v meči vysaje zraněnému 3 životy navíc; musí být nakrmen každých 24 h, jinak slábne a praskne."),
]
R += [
    ("Naslouchátko", 112, 60, "ucho, kovový trychtýřek", "–", "2 dny", 8, "Alchymistická anatomie", 85,
     "Tichý hovor až na 50 sáhů i přes dveře; jinak Výhoda +5 k postřehu."),
    ("Nekrozor", "50+60", 90, "čočky, krystal, dva tubusy", "1 kolo", "2 dny", 10, "Magické předměty", 85,
     "Dalekohled 3×; aktivovaný ukáže auru tvorů do 100 sáhů (nemrtví modře); 3 přídavné many za kolo."),
    ("Plamenný meč", 130, 70, "meč", "–", "24 hodin", 12, "Nestabilní substance", 86,
     "Škrtnutím vzplane (svítí 2 sáhy asi den); zranění +1k6/2 (1–3)."),
    ("Plášť Chameleon", "30+120", 100, "plášť s kapucí", "1 minuta", "2 dny", 12, "Magické předměty", 86,
     "Maskování – v klidu prakticky neviditelný; 2 přídavné many za minutu."),
]
R += [
    ("Prsten blesku", "100+40", 120, "prsten, krystal", "ihned", "2 dny", 10, "Krystaly a energie", 87,
     "Sevřením pěsti blesk do 20 sáhů za 2k6 životů; 5 přídavné many, nejvýš jeden blesk za kolo."),
    ("Respirátor", 40, 185, "plíce, kožená torna", "1 směna", "24 hodin", 8, "Alchymistická anatomie", 87,
     "Zásoba vzduchu na 1 směnu (pod vodou, v plynu); naplní se za kolo."),
    ("Sibériův posilující lektvar", "18–590", 65, "alkohol, vnitřní orgán", "2 hodiny", "1 směna za stupeň", 10,
     "Alchymistická anatomie", 87, "Oprava atributu +1 až +6 na 2 h (srdce SIL, játra ODO, šlachy OBR, mozek INT, "
     "oči CHAR); mana 18/45/110/230/400/590. Četnost 1 týden."),
    ("Světloprach", 5, 20, "drcený drahokam", "2 hodiny", "10 minut", 6, "Krystaly a energie", 88,
     "Na vzduchu po 5 kolech svítí jako pochodeň, slábne 2 hodiny; bez tepla."),
    ("Vak beztíže", 45, 90, "pytel / vak", "–", "24 hodin", 14, "Hvězdné sestavy", 88,
     "Věci ve vaku nic neváží (jen velikostí vaku); ne magické předměty. Vyrábět za úplňku."),
    ("Výbušná hlína", 12, 15, "hlína", "ihned", "10 minut", 10, "Nestabilní substance", 89,
     "Vrh nebo do zámku; vybuchne ohněm nebo nárazem: 2k6 životů v kruhu 3 sáhů. Vydrží asi měsíc."),
]
SIBERIUS = {1: 18, 2: 45, 3: 110, 4: 230, 5: 400, 6: 590}


def recipes(known_schools: list[str], level: int) -> list[dict]:
    """Recepty, které alchymista umí: základní vždy, „od 2. úrovně“ od 2. úrovně, oborové podle oborů."""
    out = []
    for r in R:
        name, mana, raw, base, dur, make, diff, school, page, note = r
        if school == "základní" or (school == "od 2. úrovně" and level >= 2) or ("Obor " + school) in known_schools:
            out.append({"name": name, "mana": mana, "raw": raw, "base": base, "dur": dur, "make": make, "diff": diff,
                        "school": school, "page": page, "note": note})
    return out


def mana_cost(mana) -> int:
    """Základní mana receptu jako číslo („140+20“ → 140, „5+X“ → 5, „18–590“ → 18)."""
    import re
    m = re.match(r"\d+", str(mana))
    return int(m.group(0)) if m else 0
