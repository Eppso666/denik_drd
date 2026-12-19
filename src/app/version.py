"""Číslo verze a novinky, které se po aktualizaci ukážou na úvodní obrazovce."""
from __future__ import annotations

VERSION = "0.25.3"

CHANGES: dict[str, list[str]] = {
    "0.25.3": [
        "Dračí doupě 1.6 – opravy podle pravidel: alchymista při postupu dostane magenergii od učitele a ta se "
        "přičte k té, co mu zbyla (magenergie alchymisty nemá maximum).",
        "Zloděj: k Objevení mechanismu a Objevení objektu se přičítá postřeh.",
        "Naslouchání: šance = nápadnost zvuku + inteligence.",
        "Široký meč a dýka má útočnost −1.",
        "Souboj: oprava za velikost cíle (Tabulka rozdílu velikostí), u střelby za dostřel (malý +1, velký −1) "
        "a přepínač „Bráním se střelbě / vrhu“, kdy se obrana zbraně nepočítá.",
    ],
    "0.25.2": [
        "Dračí hlídka: bojové školy se v Kostkách → Souboj přičítají samy podle zbraně (vždy jen jedna, +1 ÚČ a OČ); "
        "škola se dvěma zbraněmi sčítá obě zbraně; triky školy nejvýš jeden za úroveň od jejího zvládnutí.",
        "Dračí hlídka: Boj beze zbraně (zloděj), Vražedné ostří, Zákeřná kuše a Boží bojovník se v souboji "
        "přičítají samy.",
    ],
    "0.25.1": [
        "Dračí hlídka: adrenalin válečníka nemá maximum (roste o 1 za každé kolo boje, DH s. 38).",
        "Dračí hlídka: z tvorby postavy odebrána drsnější varianta hodu vlastností.",
    ],
    "0.25.0": [
        "Dračí hlídka: schopnosti povolání všech šesti povolání, bojové triky válečníka s adrenalinem, specializace "
        "od 6. úrovně a víra klerika (Postava → Schopnosti povolání).",
        "Dračí hlídka: kniha kouzel a proseb se sesíláním, alchymistická laboratoř (recepty, výroba, vidění a "
        "destilace many), společníci hraničáře a kouzelníka.",
        "Dračí hlídka: situace v boji, kritický útok, krvácení a první pomoc; Kostky → Nehody a únava (pád, tonutí, "
        "únava); Stůl PJ → Dračí hlídka (pasti, vichry many, cestování, průzkum podzemí).",
        "Dračí hlídka – tvorba postavy podle pravidel: hod 6× k6 s prohozením čísel, vlastní hod "
        "i 20 bodů; doporučené vybavení a peníze dle povolání (nebo 1k10 + 30 zl a nákup); rodové schopnosti "
        "(Hroší kůže +2 ZO, Všestrannost +2 body i při postupu, Houževnatost +2 při léčení…).",
        "Dračí hlídka: nová postava má pevné dovednosti (3), další si hráč vybírá za dovednostní body. "
        "DrD: pochodně se kupují po kusech.",
    ],
    "0.24.0": [
        "Nástroje PJ: Čas a směny – herní hodiny (kolo, směna, hodina, den) a běžící kouzla a lektvary, "
        "které aplikace sama ukončí.",
        "Pasti: generátor pasti (12 druhů, nebezpečnost podle obtížnosti) a skrytý hod na past za každého hráče.",
        "Poklady: generátor obyčejného pokladu (mince, šperky, drahokamy z tabulek, prokletí kouzelného předmětu) "
        "a předání do batohu hráče i s penězi.",
        "Zkušenosti s vodítkem z příručky; PJ může hráči upravit i vlastnosti (kletba, lektvar, odměna).",
    ],
    "0.23.0": [
        "Stůl PJ → Nástroje → Experti (DrD, Pravidla pro experty – příručka PJ): vývoj postav po 16. úrovni, odhad "
        "soupeře s prohlížením a postihy za více údajů, šermíř a bojovník proti velkým nestvůrám.",
        "Druid: bonus k pohybu v lese, hvozd – stupně probuzenosti, samovolné sesílání a blokování kouzel, nenávist "
        "lesa, vadnutí, probouzecí magenergie. Chodec: meze chodcova meče, okruh slyšitelnosti.",
        "Alchymista: tabulka požáru s hodem, chryzopras, jedy a séra, theurg. Kouzelník: čarodějova hůl, vymýšlení "
        "kouzel (tabulka rozdílu), rozpoznávání kouzel. Sicco: úroveň měst a oprava podle spokojenosti.",
        "Tabulka převodů (mag, život, zl, čet) jako kalkulačka.",
    ],
    "0.22.0": [
        "Stůl PJ → Nástroje → Povolání (DrD): podklady PJ z příruček s výpočty a skrytými hody.",
        "Válečník: odhad soupeře (čas, kolikátý boj, výcvik, pozorování od 6. úrovně, šermíř) se skrytým hodem.",
        "Hraničář: zápalnost látek, telepatie; druid – poznání zvířat a kontakt s hvozdem; chodcův meč.",
        "Alchymista: magenergie surovin, destilace, elementální hůl, předávkování a návyk lektvarů, jed v čase, bomby.",
        "Kouzelník a magie: objevení přítele, působení kouzel, kouzlo s neurčitou magenergií, iniciativa při kouzlení, "
        "svitky. Zloděj: lupičův klíč, odhad ceny šperku, úroveň měst.",
    ],
    "0.21.0": [
        "Souboj PJ (DrD): iniciativa každý zvlášť nebo po stranách, stejné nestvůry hází jednou, shoda podle "
        "obratnosti a dalších vlastností, vícenásobné útoky +6 k iniciativě za každý útok navíc.",
        "Překvapení: zvolená strana v 1. kole nejedná (tah se jí přeskočí).",
        "Nestvůra útočí postupně všemi útoky z bestiáře (např. drak 2× pařáty a tlama), u každého své ÚČ a útočnost; "
        "u nestvůry je vidět velikost a kolik hexů zabírá.",
        "Podmínky boje: rvačka (stínová zranění), boj ve vodě podle hloubky, světla, noci a bouře.",
        "Útěk (nutný náskok podle prostředí) a tahák Pravidla souboje (střelba, kouzlení, postavení, zabití postavy).",
    ],
    "0.20.0": [
        "Bestiář PJ (DrD): filtry podle příručky (PPZ, PPP, PPE, Moje) a velikosti, hledání i podle skupiny a poznámky, "
        "řazení podle abecedy, počet nalezených.",
        "Karta nestvůry: všechny údaje z příručky (zranitelnost s vysvětlením typu, pohyb, poklady, ochočení, váha a jídlo "
        "u lovné zvěře…), poznámka a strana; tlačítka Do souboje a Upravit kopii.",
        "Do souboje se z bestiáře převede útočné číslo, útočnost, OČ, zkušenost a velikost; životy se hodí podle "
        "životaschopnosti; u více útoků je připomínka.",
        "Nestvůry z příruček PJ jsou v soukromém balíčku PJ (soubor .json), ne v aplikaci.",
    ],
    "0.19.2": [
        "Katalog DrD, Jídlo a služby: jídlo na den místo na týden (skromné 3 st 3 md / 21 mn, "
        "dobré 7 st 9 md / 29 mn – přepočteno z týdenních cen PPZ s. 101).",
    ],
    "0.19.1": [
        "Na PC a ve webu na PC má aplikace poměr stran telefonu (9 : 20) a přizpůsobí se výšce okna.",
        "Opravy rozložení na telefonu: nadpis Životy se nezalamuje (vyřazení je pod ukazatelem), "
        "celé popisky tlačítek (Odpočinek, Z bestiáře), záložky v Kostkách, nadpis s ikonami, směna mincí.",
    ],
    "0.19.0": [
        "Karta postavy DrD: zvláštní schopnost rasy (hobit čich, trpaslík infravidění, kroll ultrasluch) "
        "a přesvědčení.",
        "Kostky → Postřeh: hledání objektů a mechanismů, naslouchání a vyražení dveří (i zbraní) podle pravidel.",
        "Ztráta úrovně (např. dotyk nemrtvého): v Postupu na vyšší úroveň, nebo ji pošle PJ.",
        "Pán jeskyně: tahák Postřeh a dveře v Nástrojích, nejpomalejší postava družiny na Stole, "
        "přesvědčení, pohyblivost a rasová schopnost v deníku hráče.",
    ],
    "0.18.0": [
        "Katalog DrD: celý Ceník z Příručky PJ (s. 101) – výstroj s cenami a váhami, nové skupiny "
        "Jídlo a služby a Oblečení a zvířata (hostinec, živobytí, šaty, kůň, mezek, povozy…).",
        "Koupit: cena za kus jde upravit (u rozpětí se předvyplní dolní mez), ukáže se celkem a kolik zbyde; "
        "nákup se potvrzuje druhým klepnutím.",
        "Batoh DrD: rozměnit zlaťák/stříbrňák, sloučit drobné a součet peněz (1 zl = 10 st = 100 md).",
        "Nová postava DrD začíná s 85 zl (PPZ s. 101).",
    ],
    "0.17.1": [
        "Kostky → Souboj (DrD): přepínač „Už jsem se v kole bránil / nebráním se“ – místo obrany zbraně −3.",
        "Štít dává v Dračím doupěti vždy +1 k obraně (podle pravidel), i když má předmět zapsanou jinou hodnotu.",
    ],
    "0.17.0": [
        "Poznámky a mapy Pána jeskyně jsou v zařízení i v záloze zašifrované heslem kampaně "
        "(obrázky map zůstávají nešifrované).",
        "Záloha je i v Doupěti pána jeskyně.",
        "Co v Kostkách → Souboj vyřadíš z obrany, zůstane uložené u postavy.",
        "Staré poznámky se štítkem „Postava“ mají štítek „Osoba“.",
        "Úklid: odstraněny obrazovky hráče, kam už nic nevedlo (Souboj se soupeřem, Bestiář).",
    ],
    "0.16.3": [
        "Pán jeskyně vidí v deníku hráče i opravy vlastností.",
        "Webová verze a telefon mají písma Cinzel a Alegreya jako na PC.",
        "Kouzlo nejde seslat pod minimem magenergie (např. Modré blesky pod 3 magy) – magy zůstanou.",
    ],
    "0.16.2": [
        "Smazání kampaně v Doupěti pána jeskyně (podržením karty i ze Stolu PJ) ji ukončí i hráčům – "
        "při další synchronizaci se jim odpojí a postavy jim zůstanou.",
        "Bez spojení se serverem se kampaň nesmaže, aby hráčům nezůstala přístupná.",
    ],
    "0.16.1": [
        "Úpravy od PJ (životy, zkušenosti, předměty, zásah v souboji, zkušenosti za boj) a tajné zprávy "
        "se opravdu dostanou k hráči: zapíší se do jeho deníku při další synchronizaci a hráč uvidí upozornění.",
        "PJ vidí upravené životy hned; dokud úpravu hráč nepřevezme, je u něj „úprava čeká na hráče“.",
        "Na serveru je potřeba jednou spustit skript supabase/upravy_pj.sql.",
    ],
    "0.16.0": [
        "Kampaň z Doupěte pána jeskyně se zakládá na serveru družiny: PJ dostane kód a pošle ho hráčům.",
        "Hráči se připojí kódem u své postavy v Družině → Připojit se; PJ na Stole PJ vidí hráče, jejich "
        "životy, deníky a hody, sdílí mapy a mění sezení.",
        "V Družině u postavy už nejde zakládat kampaň – zakládá ji jen Pán jeskyně v Doupěti.",
    ],
    "0.15.0": [
        "Úvod: Hráč (moje postavy) nebo Pán jeskyně (Doupě pána jeskyně – moje příběhy).",
        "Pán jeskyně zakládá kampaň s názvem a heslem; Stůl PJ se bez hesla neotevře. Hráči se připojí jen kódem "
        "kampaně (propojení s hráči připravujeme).",
        "Postava: úroveň v kroužku u portrétu, schopnosti jen do aktuální úrovně, „+“ pro vlastní dovednost, "
        "Společník u hraničáře a kouzelníka; klepnutí na zbraň otevře Kostky → Souboj.",
        "Kostky → Souboj: útok vybranou zbraní a obrana složená z vybavených předmětů.",
        "Postup na úroveň: Hod na životy a magenergii s dotazem na zálohu a tlačítkem Zpět.",
        "Deník → Postava: přesvědčení a příběh postavy.",
        "Seslání kouzla: okno výsledku (padlo vs. potřeba), hod na zranění, zásah nebo léčení podle pravidel, "
        "past pro terč; při zadávání magenergie přepočet (např. 7 magů = 3 blesky). Stejné okno u výroby alchymisty.",
        "Bestiář je jen u Pána jeskyně – hráč ho ve spodní liště nemá.",
    ],
    "0.14.0": [
        "Nová úvodní obrazovka a obrazovka Nová postava podle grafického návrhu.",
        "Stůl PJ a propojení u stolu jsou zatím odložené (vrátí se před zveřejněním aplikace); "
        "Družina funguje jako ve verzi 0.12 – připojení kódem kampaně.",
    ],
    "0.13.1": [
        "Dračí doupě: přesvědčení pod jménem postavy – výběr z pěti, nebo hod k10 podle rasy.",
        "Předměty mají vlastní popis; ukáže se v batohu i v detailu předmětu (klepnutím).",
        "Kostky ve tvaru skutečných kostek (k4 až k20, k6+, k%), hozené číslo uvnitř kostky.",
        "Vybraná schopnost výrazně svítí a úpravu od PJ jde napsat ručně (−100 až +100 %).",
    ],
    "0.13.0": [
        "Oddělený Stůl PJ: Pán jeskyně vede kampaň bez postavy – Kampaň, Souboj, Bestiář PJ, Nástroje a Poznámky.",
        "PJ přijímá hráče, zamyká kampaň a smí hráčům měnit životy a zkušenosti, poslat předmět nebo tajnou zprávu; "
        "hráč to uvidí v Družině a změna se propíše do jeho deníku.",
        "Propojení: U stolu (telefon PJ je stůl, stejná Wi-Fi, bez internetu – jen v aplikaci) nebo Vlastní server "
        "PJ s průvodcem ve 4 krocích a pozvánkou přes QR nebo odkaz.",
        "Souboj PJ s jednou iniciativou pro hráče i nestvůry, zkušenosti za boj k rozdělení družině.",
    ],
    "0.12.0": [
        "Družina je propojená přes internet: PJ založí kampaň a pošle kód, hráči se připojí svou postavou.",
        "Členové s životy a stavem online, živé hody družiny (skryté hody PJ), mapy od PJ se uloží do Deníku, "
        "PJ vidí deníky hráčů. Bez internetu se hraje dál a vše se odešle po připojení.",
    ],
    "0.11.0": [
        "Družina: na kartě postavy se připojíš ke kampani kódem od PJ, nebo ji jako PJ založíš. "
        "Propojení s ostatními hráči se zapne, až bude nastavený server.",
    ],
    "0.10.0": [
        "Nový vzhled podle grafického návrhu: Dračí doupě ve stylu Fire Fantasy (tmavý kámen, bronz, zlato, "
        "rudá záře, pergamen), Dračí Hlídka ve stylu Ice Fantasy (temně modrá, stříbro, ledová záře).",
        "Kovové rámečky, ilustrace v záhlaví postavy, nová horní lišta a spodní navigace, písmo Cinzel.",
    ],
    "0.9.0": [
        "Záloha a obnova všech postav do souboru (úvodní obrazovka) a zmenšování obrázků.",
        "Souboj podle pravidel: rasová zbraň +1, beze zbraně OZ −3, velikost, mez vyřazení, postihy za zranění, "
        "naložení a únavu (DH), dostřely střelných zbraní.",
        "Postup na úroveň podle tabulek zkušeností a životů, DH dovednostní a charakterové body, tabulky many.",
        "Hraničář: kouzla, kouzla druida a chodce a mimosmyslové schopnosti. Alchymista: výroba předmětů.",
        "Aktivní kouzla s odpočtem trvání, hledání v katalogu a kouzlech, omezení zbraní a zbrojí povolání.",
        "Pohyb a pozornost na kartě, tabulka zkušeností (klepni na Zkušenosti) a tisk listu postavy.",
    ],
}


def news_since(seen: str | None) -> list[tuple[str, list[str]]]:
    """Novinky verzí novějších než naposledy viděná (None = nový uživatel → nic)."""
    if not seen:
        return []

    def key(v: str) -> tuple[int, ...]:
        return tuple(int(x) for x in v.split(".") if x.isdigit())
    return [(v, CHANGES[v]) for v in sorted(CHANGES, key=key, reverse=True) if key(v) > key(seen)]
