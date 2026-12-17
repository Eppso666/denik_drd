"""Povolání Dračí hlídky: zvláštní schopnosti, volitelné schopnosti, bojové triky, specializace.

Jen čísla a krátké připomínky vlastními slovy s odkazem na stranu pravidel DH – ne texty pravidel.
kind: „základní“ (od 1. úrovně), „volitelná“ (výběr při postupu), „trik“ (bojový trik válečníka),
„specializace“ (od 6. úrovně). cost = adrenalin / mana / přízeň; use = kdy se používá.
mod = úprava hodu v Kostkách → Souboj: {"uc": útok, "oc": obrana, "dmg": zranění, "ini": iniciativa}.
"""
from __future__ import annotations

A: dict[str, list[dict]] = {}


def ab(cls: str, name: str, kind: str, page: int, note: str, cost=None, use: str = "", level: int = 1,
       req: str = "", mod: dict | None = None, school: str = "") -> None:
    A.setdefault(cls, []).append({"name": name, "kind": kind, "page": page, "note": note, "cost": cost, "use": use,
                                  "level": level, "req": req, "mod": mod or {}, "school": school})


# ============================================================================================== Válečník
W = "Válečník"
ab(W, "Adrenalin", "základní", 38, "Na konci každého kola aktivní účasti v boji +1 adrenalin; po boji ubývá 1 za kolo. "
   "Zapisuje se do políčka Mana.")
ab(W, "Léčba vlastních zranění", "základní", 38, "Po boji 1 adrenalin = 2 životy za kolo; jen čerstvá zranění z "
   "posledního boje, i kritická (jedno za kolo).", cost="1 / kolo", use="po boji")
ab(W, "Bojové triky", "základní", 38, "Na začátku 2 triky, s každou úrovní 1 další. Trik ohlas předem; na jednu akci "
   "nejvýš jeden trik, adrenalin se platí i při neúspěchu.")
ab(W, "Bojová připravenost", "trik", 39, "+2 k první bojové akci v kole na začátku boje (ne při přepadení).",
   cost=0, use="začátek boje", mod={"uc": 2, "oc": 2})
ab(W, "Zuřivý útok", "trik", 39, "+3 k útoku.", cost=2, use="do útoku", mod={"uc": 3})
ab(W, "Postup na úroveň", "základní", 40, "Každá úroveň: nová schopnost nebo bojová škola, nový trik, dovednostní "
   "body 3× úroveň, +1k6 + ODO životů; každá 3. úroveň +2 charakterové body.")
_WV = [("Mistrovství ve zbrani", "+2 k ÚČ a OČ pro zvolený typ zbraně.", {"uc": 2, "oc": 2}),
       ("Rozvážnost", "Styl boje: ofenzivní (+3 ÚČ, −3 OČ) nebo defenzivní (−3 ÚČ, +3 OČ).", {}),
       ("Skvělá kondice", "+3 životy za každou úroveň válečníka.", {}),
       ("Urputnost", "Neplatí pro něj mez vyřazení (neupadá do bezvědomí).", {}),
       ("Velení", "Rozkazy družině: útočný (+1 ÚČ všem) nebo obranný (+1 OČ všem).", {}),
       ("Vícenásobný útok", "Může útočit 3× za 2 kola.", {})]
for _n, _t, _m in _WV:
    ab(W, _n, "volitelná", 40, _t, mod=_m)
_SCHOOLS = [("Škola boje drtičů kostí", "+1 ÚČ a OČ při boji beze zbraně.", "Trpasličí políbek, Stržení na zem, Nordický klíč"),
            ("Škola boje s bodnou zbraní", "+1 ÚČ a OČ s bodnými zbraněmi.", "Úskok, Útok z obrany, Výpad"),
            ("Škola boje s jednoruční zbraní", "+1 ÚČ a OČ s jednoručními zbraněmi.", "Tvrdý kryt, Úder hlavicí, Úhyb a sek"),
            ("Škola boje s obouruční zbraní", "+1 ÚČ a OČ s obouručními zbraněmi.", "Bezhlavý útok, Drtivý útok, Kružný sek"),
            ("Škola boje se dvěma zbraněmi", "Sčítá útočnost, zranění a obranu obou zbraní.", "Útok a vrh, Dvojitá obrana, Vířivý útok"),
            ("Škola boje se štítem", "+1 ÚČ a OČ při boji se štítem.", "Sražení štítem, Útok zpoza štítu, Zámek")]
for _n, _t, _tr in _SCHOOLS:
    ab(W, _n, "volitelná", 40, _t + " Triky školy: " + _tr + ".", mod={"uc": 1, "oc": 1} if "+1" in _t else {})
SCHOOL_TRICKS = {n: [x.strip() for x in tr.split(",")] for n, _t, tr in _SCHOOLS}
_T = [("Bezhlavý útok", 1, "do útoku", "Škola boje s obouruční zbraní", "Výhoda +5 k jednomu útoku; celé kolo bez obrany "
       "zbraní (jen základní obrana).", {"uc": 5}),
      ("Drtivý útok", 2, "do útoku", "Škola boje s obouruční zbraní", "Při zásahu +5 životů zranění navíc.", {"dmg": 5}),
      ("Dvojitá obrana", 2, "do obrany", "Škola boje se dvěma zbraněmi", "Jedna obranná akce navíc v kole.", {}),
      ("Kružný sek", 3, "do útoku", "Škola boje s obouruční zbraní", "Zasáhne všechny v kruhu kolem sebe; první cíl plnou "
       "silou, každý další o 2 méně (pozor na spolubojovníky).", {}),
      ("Nordický klíč", 3, "do obrany", "Škola boje drtičů kostí", "Ověření SIL vs. OBR: ubrání se a pohmoždí ruku – "
       "soupeř Nevýhoda −5 s tou rukou do ošetření. Neúspěch: jen základní obrana.", {}),
      ("Odražení projektilu", 1, "do obrany", "", "Proti jednomu letícímu projektilu se počítá obrana zbraní a Výhoda +5.",
       {"oc": 5})]
for _n, _c, _u, _r, _t, _m in _T:
    ab(W, _n, "trik", 43 if _n in ("Bezhlavý útok", "Drtivý útok") else 44, _t, cost=_c, use=_u, req=_r, mod=_m)
_T = [("Rychlý přesun", 1, "kdykoliv", "", "Vzdálenost krátkého pohybu v kole se zdvojnásobí.", {}),
      ("Rychlý úder", 1, "celé kolo", "", "Výhoda +5 k iniciativě v následujícím kole.", {"ini": 5}),
      ("Sražení štítem", 2, "do útoku", "Škola boje se štítem", "Ověření SIL vs. OBR: soupeř na zemi, 1k6 životů, do "
       "konce kola bez akce; musí vstát.", {}),
      ("Stržení na zem", 2, "do útoku", "Škola boje drtičů kostí", "Místo útoku, SIL vs. OBR: soupeř na zemi a znehybněn, "
       "dokud neuspěje v hodu proti pasti (každé kolo); oba bez jiných akcí.", {}),
      ("Trpasličí políbek", 1, "do útoku", "Škola boje drtičů kostí", "Dodatečná akce k útoku, SIL vs. OBR: zranění navíc "
       "= tvoje oprava za SIL (aspoň 1).", {}),
      ("Tvrdý kryt", 1, "do obrany", "Škola boje s jednoruční zbraní", "+2 k obraně (i se štítem).", {"oc": 2}),
      ("Úder hlavicí", 2, "do útoku", "Škola boje s jednoruční zbraní", "Po úspěšném běžném útoku ještě 1k6+2 zranění navíc.", {})]
for _n, _c, _u, _r, _t, _m in _T:
    ab(W, _n, "trik", 45, _t, cost=_c, use=_u, req=_r, mod=_m)
_T = [("Úhyb a sek", 3, "do obrany", "Škola boje s jednoruční zbraní", "Hod na obranu před útokem; když se ubrání, "
       "hned klasický útok, při kterém soupeř má jen základní obranu.", {}),
      ("Úskok", 1, "do obrany", "Škola boje s bodnou zbraní", "+2 k obraně proti všem útokům v daném kole.", {"oc": 2}),
      ("Útok a vrh", 1, "do útoku", "Škola boje se dvěma zbraněmi", "V témž kole navíc vrh sekundární zbraní (nůž, dýka) "
       "na cíl v zorném poli.", {}),
      ("Útok z obrany", 2, "do obrany", "Škola boje s bodnou zbraní", "Hod na obranu před útokem; ubrání-li se, zraní "
       "útočníka o rozdíl výsledků (obrana − útok).", {}),
      ("Útok zpoza štítu", 1, "do útoku", "Škola boje se štítem", "+2 k útoku.", {"uc": 2}),
      ("Vířivý útok", 3, "do útoku", "Škola boje se dvěma zbraněmi", "Výhoda +5 k jednomu útoku.", {"uc": 5})]
for _n, _c, _u, _r, _t, _m in _T:
    ab(W, _n, "trik", 46, _t, cost=_c, use=_u, req=_r, mod=_m)
ab(W, "Výpad", "trik", 47, "Při zásahu navíc krvácivé zranění: zraněný každé kolo (i to současné) hodí 1k6 a tolik "
   "životů ztratí, dokud není ošetřen.", cost=3, use="do útoku", req="Škola boje s bodnou zbraní", mod={"bleed": "1k6"})
ab(W, "Zámek", "trik", 47, "OBR vs. SIL: soupeřova zbraň je zamčená, nemůže s ní útočit ani bránit, dokud neuspěje v "
   "hodu proti pasti (OBR vs. SIL, každé kolo). Druhá ruka volná, štít se ale do obrany nepočítá.", cost=3,
   use="do obrany", req="Škola boje se štítem")
SPEC_PAGE = {W: 47}
# specializace: název → (povolání, požadavky, krátký popis, strana)
SPECS: dict[str, tuple[str, list[str], str, int]] = {
    "Berserker": (W, ["Škola boje s obouruční zbraní", "Škola boje drtičů kostí", "Urputnost"],
                  "Zuřivost bez štítu a zbroje, obouruční zbraně, drtivá zranění a útoky na víc protivníků.", 48),
    "Šermíř": (W, ["Škola boje s bodnou zbraní", "Škola boje se dvěma zbraněmi", "Rozvážnost"],
               "Rychlý, přesný, chladnokrevný; bodné zbraně, útok z obrany, mířené rány.", 48),
    "Rytíř": (W, ["Škola boje se štítem", "Škola boje s jednoruční zbraní", "Velení"],
              "Velitel s kodexem, štít a zbroj, srážení a odzbrojování, boj na jezdeckém zvířeti.", 48),
}

# Profesní dovednosti (od 1. úrovně na 3. stupni) – přidají se postavě do Dovedností jako „Profesní“
PROF_SKILLS: dict[str, list[tuple[str, str]]] = {
    "Hraničář": [("Lov", "OBR"), ("Orientace", "INT"), ("Předpovídání počasí", "INT"), ("Stopování", "INT"),
                 ("Pouto s přírodou", "INT")],
}
# dovednost, kterou se ověřuje sesílání (1k10 + oprava + stupeň vs. obtížnost kouzla)
CAST_SKILL = {"Hraničář": "Pouto s přírodou"}

# ============================================================================================== Hraničář
R = "Hraničář"
ab(R, "Duševní síla", "základní", 50, "Mana hraničáře podle úrovně a inteligence; obnoví se až po nerušeném spánku "
   "(aspoň 8 h).")
ab(R, "Hraničářské umění", "základní", 50, "Profesní dovednosti na 3. stupni: Lov (OBR), Orientace, Předpovídání "
   "počasí, Stopování (INT). Lov jen na bezbrannou zvěř. Počasí na 24 h obtížnost 7, každý další den +3.")
ab(R, "Hraničářská magie", "základní", 51, "Pouto s přírodou (INT, 3. stupeň): sesílání = 1k10 + oprava INT + "
   "stupeň proti obtížnosti kouzla; odečti duševní sílu (nesmí pod 0). Na 1. úrovni 4 základní kouzla.")
ab(R, "Postup na úroveň", "základní", 54, "Každá úroveň: nová schopnost nebo směr magie, dovednostní body 5× úroveň, "
   "+1k6 + ODO životů, vyšší duševní síla; každá 3. úroveň +2 charakterové body.")
_RV = [("Boj se zvířaty", "S", "+2 ÚČ a OČ při boji se zvířaty (inteligence aspoň 1).", {"uc": 2, "oc": 2}),
       ("Bojová hůl", "S", "+2 ÚČ a OČ při boji s holí.", {"uc": 2, "oc": 2}),
       ("Léčitelství", "D", "Profesní dovednost (OBR): 1 směna, vyléčí tolik životů, kolik je stupeň; jen jednou na tatáž "
        "zranění, potřebuje obvazy.", {}),
       ("Obratné ostří", "S", "Při boji s mečem se k ÚČ počítá OBR místo SIL.", {}),
       ("Ochočování zvířat", "D", "Profesní dovednost (CHAR) vs. obtížnost ochočení; 1k6 směn; získáš zvířecího přítele "
        "(karta postavy → Společník). Jen jedno zvíře naráz.", {}),
       ("Průzkumnictví", "D", "Tři dovednosti: Kamufláž, Zahlazování stop, Líčení pastí.", {}),
       ("Přesná střelba", "S", "Střílí co dvě kola a k útoku má +8.", {"uc": 8}),
       ("Rychlá střelba", "S", "Vystřelí z luku 3× za dvě kola.", {}),
       ("Zocelení", "S", "Trvale +2 k odolnosti (a tím i životům).", {}),
       ("Magie pocestných", "S", "Kouzla Bdělý spánek, Ochrana před bouří, Rychlost chodce.", {}),
       ("Magie přírody", "S", "Kouzla Neutralizuj jed, Úder varování, Uzdrav lehká zranění.", {}),
       ("Magie zvířat", "S", "Kouzla Najdi zvíře, Přivolej zvíře, Zvířecí smysly.", {})]
for _n, _k, _t, _m in _RV:
    ab(R, _n, "volitelná", 55, _t + (" (dovednost)" if _k == "D" else ""), mod=_m)
PROF_SKILLS["Léčitelství"] = [("Léčitelství", "OBR")]
PROF_SKILLS["Ochočování zvířat"] = [("Ochočování zvířat", "CHAR")]
PROF_SKILLS["Průzkumnictví"] = [("Kamufláž", "OBR"), ("Zahlazování stop", "OBR"), ("Líčení pastí", "INT")]
MAGIC_SCHOOLS = {"Magie pocestných": ["Bdělý spánek", "Ochrana před bouří", "Rychlost chodce"],
                 "Magie přírody": ["Neutralizuj jed", "Úder varování", "Uzdrav lehká zranění"],
                 "Magie zvířat": ["Najdi zvíře", "Přivolej zvíře", "Zvířecí smysly"]}
SPECS.update({
    "Chodec": (R, ["Průzkumnictví", "Magie pocestných", "Obratné ostří"],
               "Zvěd a průvodce, maskování, rychlé přesuny, technika boje s mečem.", 62),
    "Druid": (R, ["Léčitelství", "Magie přírody", "Bojová hůl"],
              "Ochránce lesů bez kovu, léčivé masti, lesní kouzla, druidská hůl.", 62),
    "Pán zvířat": (R, ["Ochočování zvířat", "Magie zvířat", "Boj se zvířaty"],
                   "Pouto se zvířaty, komunikace myšlenkami, boj ve dvojici se zvířetem.", 62),
})

# ============================================================================================== Alchymista
AL = "Alchymista"
PROF_SKILLS[AL] = [("Vidění many", "INT"), ("Destilace many", "OBR"), ("Lučba", "OBR")]
ab(AL, "Vidění many", "základní", 65, "Profesní dovednost (INT, 3. stupeň): 1 minuta soustředění; výsledek hodu určí, "
   "jak malé množství many v předmětu postřehne (Alchymie → Vidění many).")
ab(AL, "Destilace many", "základní", 66, "Profesní dovednost (OBR): za hodinu 1k10 + OBR + stupeň many, nejvýš 16 h; "
   "předmět se pak znehodnotí.")
ab(AL, "Lučba", "základní", 66, "Profesní dovednost (OBR): výroba = 1k10 + OBR + Lučba > obtížnost receptu; mana, "
   "základ i suroviny se spotřebují i při neúspěchu. Od 1. úrovně umí všechny základní recepty.")
ab(AL, "Postup na úroveň", "základní", 73, "Každá úroveň: schopnost nebo obor, dovednostní body 4× úroveň, +1k6 + ODO "
   "životů; každá 3. úroveň +2 charakterové body.")
_AV = [("Efektivní výroba", "Výroba potřebuje o ¼ méně many a surovin, trvá o ¼ déle."),
       ("Odolnost vůči jedům", "Bez omezení četnosti lektvarů; nebezpečnost jedů proti němu o ½ nižší."),
       ("Pokročilá identifikace", "Dovednost: určí neznámý kouzelný předmět a jeho vlastnosti."),
       ("Precizní výroba", "Výroba trvá 2× déle, šance +5."),
       ("Substituce", "Stejný předmět i z jiného základu."),
       ("Výroba svitků", "Dovednost: s kouzelníkem vyrábí svitky s kouzly."),
       ("Obor Alchymistická anatomie", "Recepty: Čočky nočního vidění, Naslouchátko, Respirátor, Sibériovy posilující lektvary."),
       ("Obor Hvězdné sestavy", "Recepty: Čelenka porozumění, Létající koště, Meč Požírač duší, Vak beztíže."),
       ("Obor Krystaly a energie", "Recepty: Amulet many, Kvantogen, Prsten blesku, Světloprach."),
       ("Obor Lektvary a elixíry", "Recepty: Elixír Metamorfózy, Elixír Proti lykantropii, Elixír Sedmibýlí, Elixír Zapomnění."),
       ("Obor Magické předměty", "Recepty: Caldorova maska, Gaistova lampa, Nekrozor, Plášť Chameleon."),
       ("Obor Nestabilní substance", "Recepty: Černé světlo, Kovožrout, Plamenný meč, Výbušná hlína.")]
for _n, _t in _AV:
    ab(AL, _n, "volitelná", 73, _t)
PROF_SKILLS["Pokročilá identifikace"] = [("Pokročilá identifikace", "INT")]
PROF_SKILLS["Výroba svitků"] = [("Výroba svitků", "OBR")]
SPECS.update({
    "Medicus": (AL, ["Obor Lektvary a elixíry", "Obor Alchymistická anatomie", "Substituce"],
                "Léčivé lektvary a elixíry, orgány a anatomie; vrací zrak a sluch.", 90),
    "Pyromant": (AL, ["Obor Nestabilní substance", "Obor Magické předměty", "Výroba svitků"],
                 "Výbušniny, rachejtle, zápalné bomby, netradiční zbraně a stroje.", 90),
    "Theurg": (AL, ["Obor Hvězdné sestavy", "Obor Krystaly a energie", "Precizní výroba"],
               "Krystaly, démoni a elementy z jiných sfér; předměty bez potřeby další many.", 90),
})

# ============================================================================================== Kouzelník
KZ = "Kouzelník"
PROF_SKILLS[KZ] = [("Sesílání kouzel", "INT")]
CAST_SKILL[KZ] = "Sesílání kouzel"
ab(KZ, "Mana kouzelníka", "základní", 92, "Maximum podle INT a úrovně. Meditace (1 směna po 8 h spánku, nerušená) "
   "doplní do maxima; nasátí many (1 minuta) +1k6, pokusů denně = úroveň.")
ab(KZ, "Kouzelnické triky", "základní", 93, "Drobné iluze za 1 manu, 1 kolo, bez ověření; dosah 5 sáhů + 1 sáh za "
   "úroveň.", cost="1 mana")
ab(KZ, "Obecná magie", "základní", 93, "Sesílání kouzel (INT, 3. stupeň): 1k10 + INT + stupeň > obtížnost; mana se "
   "odečte předem. Na 1. úrovni 3 kouzla obecné magie, každou úroveň 2 další.")
ab(KZ, "Postup na úroveň", "základní", 99, "Každá úroveň: schopnost nebo obor, 2 kouzla, dovednostní body 3× úroveň, "
   "+1k6 + ODO životů, vyšší mana; každá 3. úroveň +2 charakterové body.")
_KV = [("Koncentrace many", "Za každou úroveň 2 many navíc."),
       ("Kouzlení z knih", "Sesílá i kouzla, která neumí, z kouzelnické knihy (2× déle, obtížnost +3)."),
       ("Paměť na kouzla", "Za každou úroveň jedno kouzlo navíc."),
       ("Rituál krve", "Obětováním 2 životů získá v jednom kole 1 manu navíc."),
       ("Rychlé kouzlení", "Doba vyvolání kouzla se zkrátí o ½."),
       ("Vyvolání přítele", "Přivolá magickou bytost – společník (karta postavy → Společník)."),
       ("Obor Divoká magie", "Kouzla: Beranidlo, Mrazivá střela, Ohnivá čepel, Ohnivá koule, Plamenné ruce, Poryv větru."),
       ("Obor Magie proměn", "Kouzla: Dlouhá ruka, Metamorfóza, Mlha, Protoplazma, Tajemné dveře, Temnota."),
       ("Obor Mentální magie", "Kouzla: Břichomluvectví, Dvojník, Noční můra, Ochromení, Sugesce, Vize."),
       ("Obor Ochranná magie", "Kouzla: Antimagická bariéra, Magická zbroj, Naruš pozornost, Ochrana před střelami, "
        "Rozptyl kouzlo, Schránka."),
       ("Obor Vitální magie", "Kouzla: Dotek upíra, Posílení smyslů, Pouto života, Přivolej nemrtvé, Vitální transfer, "
        "Voodoo."),
       ("Obor Vysoká magie", "Kouzla: Cizí jazyk, Let, Najdi kouzla, Oko zření, Telekineze, Ticho.")]
for _n, _t in _KV:
    ab(KZ, _n, "volitelná", 99, _t)
MAGIC_SCHOOLS.update({
    "Obor Divoká magie": ["Beranidlo", "Mrazivá střela", "Ohnivá čepel", "Ohnivá koule", "Plamenné ruce", "Poryv větru"],
    "Obor Magie proměn": ["Dlouhá ruka", "Metamorfóza", "Mlha", "Protoplazma", "Tajemné dveře", "Temnota"],
    "Obor Mentální magie": ["Břichomluvectví", "Dvojník", "Noční můra", "Ochromení", "Sugesce", "Vize"],
    "Obor Ochranná magie": ["Antimagická bariéra", "Magická zbroj", "Naruš pozornost", "Ochrana před střelami",
                            "Rozptyl kouzlo", "Schránka"],
    "Obor Vitální magie": ["Dotek upíra", "Posílení smyslů", "Pouto života", "Přivolej nemrtvé", "Vitální transfer",
                           "Voodoo"],
    "Obor Vysoká magie": ["Cizí jazyk", "Let", "Najdi kouzla", "Oko zření", "Telekineze", "Ticho"],
})
SPECS.update({
    "Bojový mág": (KZ, ["Obor Divoká magie", "Obor Ochranná magie", "Rychlé kouzlení"],
                   "Rychlá útočná a ochranná kouzla, magická zbraň a štít, soustředění v boji.", 118),
    "Čaroděj": (KZ, ["Obor Vysoká magie", "Obor Mentální magie", "Kouzlení z knih"],
                "Časoprostor a psychika, magické knihy; kouzla složitější a pomalejší.", 118),
    "Nekromant": (KZ, ["Obor Vitální magie", "Obor Magie proměn", "Rituál krve"],
                  "Mana z vlastní krve, oživování nemrtvých, vysávání životní energie.", 118),
})

# ============================================================================================== Zloděj
Z = "Zloděj"
PROF_SKILLS[Z] = [("Hazardní hry", "OBR"), ("Odhad ceny", "INT"), ("Přesvědčování", "CHAR"), ("Vybírání kapes", "OBR")]
ab(Z, "Boj beze zbraně", "základní", 120, "Beze zbraně (ani štít) +3 k útoku i obraně tváří v tvář.",
   mod={"uc": 3, "oc": 3})
ab(Z, "Základy zlodějského umění", "základní", 121, "Profesní dovednosti na 3. stupni: Hazardní hry (OBR vs. Postřeh), "
   "Odhad ceny (INT vs. X), Přesvědčování (CHAR vs. Vůle, jednou na věc), Vybírání kapes (OBR vs. Postřeh, 1 kolo).")
ab(Z, "Postup na úroveň", "základní", 122, "Každá úroveň: schopnost nebo umění, dovednostní body 8× úroveň, +1k6 + ODO "
   "životů; každá 3. úroveň +2 charakterové body.")
_ZV = [("Improvizace", "Odhalen při zlodějské činnosti: 1 kolo navíc (ne v boji).", {}),
       ("Odezírání ze rtů", "Porozumí hovoru, který neslyší.", {}),
       ("Vražedné ostří", "+2 ÚČ a OČ s krátkou bodnou zbraní.", {"uc": 2, "oc": 2}),
       ("Vrhání dýk", "Útočí vrhacími zbraněmi 3× za 2 kola.", {}),
       ("Zákeřná kuše", "+2 ÚČ s kuší nebo improvizovaným mechanismem.", {"uc": 2}),
       ("Zlodějská hantýrka", "Přístup k tajným informacím z podsvětí.", {}),
       ("Umění kočičího pohybu", "Dovednosti: Lezení, Ohebnost, Pád z výšky.", {}),
       ("Umění proměn", "Dovednosti: Imitace, Mimika, Převleky.", {}),
       ("Umění rváčů", "Dovednosti: Falešný útok, Oko střelce, Omráčení.", {}),
       ("Umění skrývání", "Dovednosti: Schování ve stínu, Splynutí s davem, Tichý pohyb.", {}),
       ("Umění šarmu", "Dovednosti: Odhad lidí, Odvedení pozornosti, Získání důvěry.", {}),
       ("Umění železného klíče", "Dovednosti: Odstranění pastí, Otevírání zámků, Padělání.", {})]
for _n, _t, _m in _ZV:
    ab(Z, _n, "volitelná", 122, _t, mod=_m)
PROF_SKILLS.update({"Umění kočičího pohybu": [("Lezení", "OBR"), ("Ohebnost", "OBR"), ("Pád z výšky", "OBR")],
                    "Umění proměn": [("Imitace", "CHAR"), ("Mimika", "CHAR"), ("Převleky", "CHAR")],
                    "Umění rváčů": [("Falešný útok", "OBR"), ("Oko střelce", "OBR"), ("Omráčení", "OBR")],
                    "Umění skrývání": [("Schování ve stínu", "OBR"), ("Splynutí s davem", "OBR"),
                                       ("Tichý pohyb", "OBR")],
                    "Umění šarmu": [("Odhad lidí", "CHAR"), ("Odvedení pozornosti", "CHAR"), ("Získání důvěry", "CHAR")],
                    "Umění železného klíče": [("Odstranění pastí", "OBR"), ("Otevírání zámků", "OBR"),
                                              ("Padělání", "OBR")]})
SPECS.update({
    "Assassin": (Z, ["Umění rváčů", "Umění skrývání", "Vrhání dýk"],
                 "Nájemný zabiják: útoky ze stínu, skryté zbraně, kuše a jedy.", 130),
    "Lupič": (Z, ["Umění železného klíče", "Umění kočičího pohybu", "Improvizace"],
              "Pokladnice a trezory, pasti, zámky, padělané doklady, nezanechá stopy.", 130),
    "Sicco": (Z, ["Umění proměn", "Umění šarmu", "Zlodějská hantýrka"],
              "Šedá eminence podsvětí: informace, převleky, šarm, kontakty.", 130),
})

# ============================================================================================== Klerik
KL = "Klerik"
PROF_SKILLS[KL] = [("Prosby", "CHAR")]
CAST_SKILL[KL] = "Prosby"
ab(KL, "Přízeň", "základní", 132, "Maximum podle CHAR a úrovně (políčko Mana). Modlitba 3× denně (1 směna) zvýší "
   "přízeň o ⅓ maxima, nahoru; vynechávání modliteb bůh trestá.")
ab(KL, "Výběr boha", "základní", 133, "Boha vybere hráč s PJ; zapiš ho k povolání (např. Klerik boha Freyi).")
ab(KL, "Spojení s bohem", "základní", 133, "Prosby (CHAR, 3. stupeň): 1k10 + CHAR + stupeň > obtížnost; přízeň se "
   "odečte předem; za kolo jedna prosba. Na souvěrce o 1 přízeň levněji (aspoň 1). Na 1. úrovni 5 základních proseb.")
ab(KL, "Zvolání", "základní", 135, "V nejvyšší nouzi okamžitá prosba i bez přízně; jednou za úroveň.")
ab(KL, "Svěcení", "základní", 133, "1 přízeň: posvětí 1 l tekutiny (5 flakónů svěcené vody) nebo předmět; zbraň "
   "zraňuje magické, nemrtvé a nadpozemské tvory dvojnásob, svěcená voda 2k6.", cost="1 přízeň")
ab(KL, "Postup na úroveň", "základní", 138, "Každá úroveň: schopnost nebo teologická nauka, dovednostní body 3× úroveň, "
   "+1k6 + ODO životů, vyšší přízeň; každá 3. úroveň +2 charakterové body.")
_KLV = [("Boží bojovník", "Trvale +2 ÚČ a OČ v boji.", {"uc": 2, "oc": 2}),
        ("Dar slitování", "Hrozí-li smrt, hod na past či dovednost hází dvakrát (vybere lepší).", {}),
        ("Osvícení", "Za každou úroveň 2 přízně navíc.", {}),
        ("Posvátný symbol", "+2 k úspěchu proseb (symbol v ruce).", {}),
        ("Požehnané zdraví", "Za každou úroveň 1 život navíc; odolný nemocem.", {}),
        ("Rituály a obřady", "Křest (+1k6 přízně), pohřební rituál (+1k6 přízně), další obřady.", {}),
        ("Nauka Bojovníků víry", "Prosby: Svatá zbroj, Útok šťěstěny, Vrácení úderu, Zesil zranění.", {}),
        ("Nauka Božích patronů", "Prosby: Posel bojovník, Posel rovnováhy, Posel stezky, Posel umlčení.", {}),
        ("Nauka Démonologie", "Prosby: Najdi temnotu, Odstraň kletbu, Odvrácení temnoty, Ošálení temnoty.", {}),
        ("Nauka Milosrdenství", "Prosby: Napravení těla, Odstraň paralýzu, Udržení života, Uzdrav nemocného.", {}),
        ("Nauka Svaté pravdy", "Prosby: Doznání, Falešné přátelství, Vidění pravdy, Zapomnění.", {}),
        ("Nauka Žehnání aurami", "Prosby: Aura ocelové pěsti, Aura proti temnotě, Aura svatého štítu, Léčivá aura.", {})]
for _n, _t, _m in _KLV:
    ab(KL, _n, "volitelná", 138, _t.replace("šťěstěny", "štěstěny"), mod=_m)
MAGIC_SCHOOLS.update({
    "Nauka Bojovníků víry": ["Svatá zbroj", "Útok štěstěny", "Vrácení úderu", "Zesil zranění"],
    "Nauka Božích patronů": ["Posel bojovník", "Posel rovnováhy", "Posel stezky", "Posel umlčení"],
    "Nauka Démonologie": ["Najdi temnotu", "Odstraň kletbu", "Odvrácení temnoty", "Ošálení temnoty"],
    "Nauka Milosrdenství": ["Napravení těla", "Odstraň paralýzu", "Udržení života", "Uzdrav nemocného"],
    "Nauka Svaté pravdy": ["Doznání", "Falešné přátelství", "Vidění pravdy", "Zapomnění"],
    "Nauka Žehnání aurami": ["Aura ocelové pěsti", "Aura proti temnotě", "Aura svatého štítu", "Léčivá aura"],
})
SPECS.update({
    "Bojový mnich": (KL, ["Nauka Bojovníků víry", "Nauka Svaté pravdy", "Boží bojovník"],
                     "Ocelová pěst boha: odhaluje kacíře, exceluje v boji.", 150),
    "Exorcista": (KL, ["Nauka Božích patronů", "Nauka Démonologie", "Osvícení"],
                  "Vidí, odvrací a vymítá bytosti vyšších sfér, přivolává božské posly.", 150),
    "Kněz": (KL, ["Nauka Milosrdenství", "Nauka Žehnání aurami", "Požehnané zdraví"],
             "Léčitel a ochránce; zázraky, aury, návrat mrtvých.", 150),
})


# ============================================================================================== pomocné funkce
SPEC_LEVEL = 6
START_TRICKS = 2


def get(cls: str, name: str) -> dict | None:
    return next((a for a in A.get(cls, []) if a["name"] == name), None)


def base(cls: str) -> list[dict]:
    return [a for a in A.get(cls, []) if a["kind"] == "základní"]


def optional(cls: str) -> list[dict]:
    return [a for a in A.get(cls, []) if a["kind"] == "volitelná"]


def tricks(cls: str) -> list[dict]:
    return [a for a in A.get(cls, []) if a["kind"] == "trik"]


def picks_allowed(level: int) -> int:
    """Na každé úrovni od druhé jedna nová zvláštní schopnost (obor, nauka, škola…)."""
    return max(0, int(level) - 1)


def trick_limit(level: int) -> int:
    """Válečník: na začátku 2 triky, s každou úrovní 1 další."""
    return START_TRICKS + max(0, int(level) - 1)


def trick_available(t: dict, chosen: list[str]) -> bool:
    return not t["req"] or t["req"] in chosen


def specs_for(cls: str, chosen: list[str]) -> list[dict]:
    out = []
    for name, (c, reqs, desc, page) in SPECS.items():
        if c == cls:
            out.append({"name": name, "reqs": reqs, "have": [r in chosen for r in reqs],
                        "ok": all(r in chosen for r in reqs), "desc": desc, "page": page})
    return out


def prof_skills_for(cls: str, chosen: list[str]) -> list[tuple[str, str]]:
    out = list(PROF_SKILLS.get(cls, []))
    for n in chosen:
        out += [s for s in PROF_SKILLS.get(n, []) if s not in out]
    return out


def mods(cls: str, chosen: list[str]) -> dict:
    """Trvalé úpravy ze zvolených schopností (jen připomínka – podmínky hlídá hráč)."""
    return {a["name"]: a["mod"] for a in A.get(cls, []) if a["name"] in chosen and a["mod"]}


# ============================================================================================== bojové školy v souboji
# DH s. 40–41: bonus školy jen se zbraní, která k ní patří; bonusy různých škol se nikdy nesčítají
SCHOOL_KIND = {"Škola boje drtičů kostí": "beze", "Škola boje s bodnou zbraní": "bodná",
               "Škola boje s jednoruční zbraní": "jednoruční", "Škola boje s obouruční zbraní": "obouruční",
               "Škola boje se štítem": "štít"}
TWO_WEAPONS = "Škola boje se dvěma zbraněmi"


def weapon_tags(w: dict, has_shield: bool = False) -> set[str]:
    """Druh zbraně pro bojové školy a schopnosti: beze / jednoruční / obouruční / bodná / kuše / štít / střelná."""
    from . import dh_vybava
    tags: set[str] = set()
    if has_shield:
        tags.add("štít")
    if w.get("unarmed") or w.get("name") in ("Beze zbraně", "Pěst", "Okované rukavice"):
        return tags | {"beze"}
    ref = next((i for i in dh_vybava.catalog() if i["name"] == w.get("name")), {})
    info = str(w.get("info") or ref.get("info") or "")
    hands = int(w.get("hands") or ref.get("hands") or 1)
    if "kuše" in str(w.get("name", "")).lower():
        tags.add("kuše")
    if w.get("ranged") or ref.get("ranged"):
        return tags | {"střelná"}
    tags.add("obouruční" if hands >= 2 else "jednoruční")
    if "bodná" in info:
        tags.add("bodná")
    return tags


def school_bonus(chosen: list[str], w: dict, has_shield: bool = False) -> tuple[str, int, int] | None:
    """Jediná použitelná bojová škola (+1 ÚČ a OČ) pro danou zbraň, nebo None."""
    tags = weapon_tags(w, has_shield)
    for name, kind in SCHOOL_KIND.items():
        if name in chosen and kind in tags:
            return name, 1, 1
    return None


def class_combat_bonus(cls: str, chosen: list[str], w: dict, has_shield: bool = False) -> list[tuple[str, int, int]]:
    """Trvalé bonusy jiných povolání, které platí jen s určitou zbraní (zloděj, klerik)."""
    tags = weapon_tags(w, has_shield)
    out = []
    if cls == "Zloděj" and "beze" in tags and "štít" not in tags:
        out.append(("Boj beze zbraně", 3, 3))
    if "Vražedné ostří" in chosen and "bodná" in tags and "jednoruční" in tags:
        out.append(("Vražedné ostří", 2, 2))
    if "Zákeřná kuše" in chosen and "kuše" in tags:
        out.append(("Zákeřná kuše", 2, 0))
    if "Boží bojovník" in chosen:
        out.append(("Boží bojovník", 2, 2))
    return out


def school_tricks_allowed(c: dict, school: str) -> int | None:
    """Kolik triků dané školy smí válečník znát: nejvýš jeden za úroveň od zvládnutí školy (None = nevíme kdy)."""
    lvl = (c.get("dh_ability_lvl") or {}).get(school)
    if lvl is None:
        return None
    return max(0, int(c["level"]) - int(lvl) + 1)
