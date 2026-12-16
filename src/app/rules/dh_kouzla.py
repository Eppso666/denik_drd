"""Kouzla a prosby Dračí hlídky – jen čísla a jednořádková připomínka účinku s odkazem na stranu.

kouzlo: dict(name, cls, school, mana, range, area, dur, cast, diff, page, note, dmg?)
Sesílání: 1k10 + oprava (INT u kouzelníka a hraničáře, CHAR u klerika) + stupeň dovednosti > obtížnost.
Vyrušení +5 k obtížnosti; bez řeči nebo bez gest Nevýhoda −5, bez obojího −10; střední a těžká zbroj postih
podle kvality (DH s. 93–94).
"""
from __future__ import annotations

S: list[dict] = []


def sp(name, cls, school, mana, rng, area, dur, cast, diff, page, note, dmg=None):
    S.append({"name": name, "cls": cls, "school": school, "mana": mana, "range": rng, "area": area, "dur": dur,
              "cast": cast, "diff": diff, "page": page, "note": note, "dmg": dmg})


K = "Kouzelník"
OB = "Obecná magie"
sp("Bertoldův zámek", K, OB, "1+X", "dotek", "jeden objekt", "4 směny", "2 kola", 6, 96,
   "Zamkne dveře, okno či truhlu; otevřít jen Atletika (SIL) vs. síla dveří + X.")
sp("Blesk", K, OB, "3 (+2 další)", "20 sáhů", "jeden cíl", "ihned", "½ kola", "6 (+2 za další)", 96,
   "Útočné: 1k6 životů za každý blesk.", dmg="1k6")
sp("Kukátko", K, OB, 2, "dotek", "stěna 1×1×1 sáh", "10 kol", "1 kolo", 6, 96,
   "Stěna (i dřevo, ne kov) je pro kouzelníka průhledná.")
sp("Levitace", K, OB, "4+X", "dotek", "tvor / předmět", "1 směna", "1 kolo", 6, 96,
   "Vznáší se 30 coulů nad zemí, 100 liber (+20 za mana navíc).")
sp("Magická střela", K, OB, "8 (+7 další)", "100 sáhů", "koule 5 sáhů", "ihned", "1 kolo", "8 (+2 za další)", 97,
   "Výbuch: magičtí a nadpozemští tvorové 2k6 životů; víc střel = větší koule, zranění se sčítají.", dmg="2k6")
sp("Magický štít", K, OB, "2 (+1/kolo)", "dotek", "1 tvor", "dle many", "½ kola", 6, 97, "+5 k základní obraně.")
sp("Najdi předmět", K, OB, 4, "50 sáhů", "jeden předmět", "1 směna", "5 kol", "6 (5 bez znalosti +5)", 97,
   "Vycítí polohu známého předmětu; neviděný předmět Nevýhoda.")
sp("Neviditelnost", K, OB, 6, "50 sáhů", "tvor/předmět do vel. C", "1 směna", "1 kolo", 6, 97,
   "Neviditelný i s nesenými věcmi; přeruší řeč, útok, kouzlo či složitější akce.")
sp("Očaruj zbraň", K, OB, 4, "dotek", "jedna zbraň", "1 směna", "2 kola", 6, 98,
   "Zbraň je magická (zraní tvory odolné běžným zbraním).")
sp("Oheň", K, OB, 2, "10 sáhů", "oheň velikosti dlaně", "1 směna", "1 kolo", 6, 98, "Ohýnek; živý tvor 1k6/2 (1–3).",
   dmg="1k6/2")
sp("Rychlost", K, OB, "2 (+1/kolo)", "10 sáhů", "1 tvor", "dle many", "1 kolo", 6, 98,
   "Dvojnásobná rychlost, útok i obrana navíc, +2 obrana, iniciativa a OBR.")
sp("Světlo", K, OB, "1 za 2 sáhy", "30 sáhů", "koule dle many", "4 směny", "1 kolo", 6, 98,
   "Světlo jako za dne v kouli o poloměru podle many.")
sp("Teleport", K, OB, 4, "dotek", "1 tvor", "ihned", "1 kolo", 6, 98,
   "Přesun do 60 sáhů na známé místo; do překážky 1k6 životů a nepovede se.")
DI, PR, ME, OC, VI, VY = "Divoká magie", "Magie proměn", "Mentální magie", "Ochranná magie", "Vitální magie", "Vysoká magie"
sp("Antimagická bariéra", K, OC, "3+X", "–", "kouzelník", "2 hodiny", "½ kola", 10, 107,
   "Aura pohltí cizí kouzlo na kouzelníka, pokud má dost many (plošné za ¼ ceny); mezitím nekouzlí.")
sp("Beranidlo", K, DI, "dle překážky", "10 sáhů", "1 překážka", "ihned", "2 kola", 8, 107,
   "Rozrazí dveře či zeď; mana podle materiálu a tloušťky (dřevo 3–12, kov 6–27, kámen 8–35, zámek +2 až +20).")
sp("Břichomluvectví", K, ME, "3 za 10 sáhů", "dle many", "koule dle many", "1 směna", "1 kolo", 6, 108,
   "Hlas z vybraného místa; ověření Vůle vs. Vůle.")
sp("Cizí jazyk", K, VY, 9, "–", "kouzelník", "1 směna", "2 kola", 8, 108, "Rozumí a mluví řečí inteligentních tvorů.")
sp("Dlouhá ruka", K, PR, 2, "–", "kouzelník", "15 kol", "3 kola", 8, 108,
   "Ruka se natáhne až na 10 sáhů (1 sáh za kolo), může brát předměty, ne útočit.")
sp("Dotek upíra", K, VI, 5, "–", "kouzelník", "5 kol", "1 kolo", 10, 108,
   "Zásah dotykem nebo zbraní vysaje 1k6 životů, polovinu získá kouzelník.", dmg="1k6")
sp("Dvojník", K, ME, "3 za směnu", "100 sáhů", "kruh 10 sáhů", "1 směna", "1 kolo", 8, 108,
   "Mentální iluze tvora; ověření Vůle vs. Vůle.")
sp("Let", K, VY, "1 za 2 kola", "dotek", "1 tvor", "dle many", "2 kola", 8, 109, "Volný let asi 30 sáhů za kolo, soustředění.")
sp("Magická zbroj", K, OC, "3+X", "dotek", "1 tvor", "1 směna", "½ kola", 8, 109,
   "Ochranná aura jako zbroj: +1 k základní obraně za každé 4 many navíc.")
sp("Metamorfóza", K, PR, 6, "40 sáhů", "kouzelník", "1 směna", "2 kola", 10, 109,
   "Proměna ve viděného tvora (±1 třída velikosti): tělo a fyzické schopnosti, ne magické.")
sp("Mlha", K, PR, "1 za 10 sáhů", "30 sáhů", "kruh dle many", "1 směna", "2 kola", 8, 109,
   "Hustá mlha, viditelnost 2 sáhy.")
sp("Mrazivá střela", K, DI, "7 (+6 další)", "120 sáhů", "koule 5 sáhů", "ihned", "1 kolo", "8 (+2 za další)", 110,
   "Ledová koule: každý v oblasti 2k10 životů; víc střel se spojí.", dmg="2k10")
sp("Najdi kouzla", K, VY, 3, "–", "okruh 30 sáhů", "1 minuta", "3 kola", 8, 111,
   "Zviditelní stopy sesílaných kouzel (6 směn za každou manu); známé kouzlo pozná.")
sp("Naruš pozornost", K, OC, "4+X", "40 sáhů", "1 tvor", "1 kolo", "½ kola", 8, 111,
   "Bolest hlavy: obtížnost kouzel, proseb a soustředění +5 (+1 za manu navíc).")
sp("Noční můra", K, ME, 4, "30 sáhů", "1 tvor", "1 hodina", "5 kol", 10, 111,
   "Spící obět se zotaví jen o 1 život, je unavená a nemeditujе; za každou další 2 životy a 5 únavy. Vůle vs. Vůle.")
sp("Ohnivá čepel", K, DI, 5, "dotek", "1 zbraň", "1 minuta", "1 kolo", 8, 111, "Zbraň plane: zranění +1k6/2 (1–3), zapaluje.")
sp("Ohnivá koule", K, DI, "5 za kouli", "60 sáhů", "koule 5 sáhů", "ihned", "1 kolo", "10 (+2 za další)", 112,
   "Výbuch: všichni v oblasti 2k6 životů, zapaluje; víc koulí se spojí.", dmg="2k6")
sp("Ochrana před střelami", K, OC, "3+X", "dotek", "koule 2 sáhy", "2 hodiny", "½ kola", 8, 112,
   "Kupole zastaví projektily: kámen 1, dýka 2, šíp 3, oštěp 5, balvan 5 za 20 lb (z many X).")
sp("Ochromení", K, ME, "3× úroveň cíle", "30 sáhů", "1 tvor", "1 směna", "1 kolo", 12, 112,
   "Cíl strnulý, nemluví; Vůle vs. Vůle; soustředění po celou dobu.")
sp("Oko zření", K, VY, 8, "–", "kouzelník", "1 směna", "2 kola", 10, 113, "Vidí neviditelné předměty i bytosti (slabá aura).")
sp("Plamenné ruce", K, DI, 4, "2 sáhy", "kouzelník", "3 kola", "1 kolo", 8, 113,
   "Plameny z rukou: zasažený 1k6 životů, zapaluje.", dmg="1k6")
sp("Poryv větru", K, DI, 2, "50 sáhů", "pás 1×10 sáhů", "1 kolo", "1 kolo", 8, 113,
   "Náhlý poryv: sfoukne svíčku, převrhne lehké věci do 5 liber.")
sp("Posílení smyslů", K, VI, 2, "dotek", "1 tvor", "1 směna", "1 kolo", 8, 113, "Výhoda +5 k hodům s vybraným smyslem.")
sp("Pouto života", K, VI, "3 za kolo", "20 sáhů", "1 tvor", "dle many", "½ kola", 12, 113,
   "Zranění cíle se dělí rovným dílem mezi něj a kouzelníka; soustředění.")
sp("Protoplazma", K, PR, 4, "15 sáhů", "1 tvor", "4 kola", "1 kolo", 10, 114,
   "Lepkavý sliz (Sesílání vs. Reflex): poloviční pohyb, Nevýhoda −5 k obratnosti, útoku, obraně a iniciativě; do vel. C.")
sp("Přivolej nemrtvé", K, VI, 4, "100 sáhů", "kruh 50 sáhů", "ihned", "1 kolo", 12, 114,
   "Nemrtví v okolí se ženou k vybranému místu.")
sp("Rozptyl kouzlo", K, OC, "3+X", "10 sáhů", "1 kouzlo", "ihned", "3 kola", "dle rušeného", 114,
   "Zruší cizí kouzlo, vloží-li aspoň tolik many; Sesílání vs. obtížnost rušeného kouzla.")
sp("Schránka", K, OC, 2, "dotek", "předmět do vel. hlávky zelí", "4 směny", "1 kolo", 10, 115,
   "Černá aura chrání předmět před vším vnějším (ne na živé tvory).")
sp("Sugesce", K, ME, "3 + úroveň cíle", "30 sáhů", "1 tvor", "2 směny", "2 kola", 10, 115,
   "Vsugeruje pocit (hlad, vztek, bolest…); Vůle vs. Vůle.")
sp("Tajemné dveře", K, PR, 5, "10 sáhů", "1 dveře", "1 minuta", "1 kolo", 10, 115,
   "Dveře vypadají jako okolní stěna, nejdou otevřít.")
sp("Telekineze", K, VY, "3 za libru", "30 sáhů", "1 předmět", "6 kol", "1 kolo", 8, 115,
   "Pohyb viděným předmětem 6 sáhů za kolo.")
sp("Temnota", K, PR, "1 za 2 sáhy", "30 sáhů", "koule dle many", "1 minuta", "1 kolo", 8, 115,
   "Neprůhledná tma (ruší i infravidění); světlo uvnitř na desetinu. Dvojnásobná mana: kouzelník vidí.")
sp("Ticho", K, VY, "2 za sáh", "20 sáhů", "koule dle many", "4 směny", "1 kolo", 8, 116,
   "Naprosté ticho v oblasti; za dvojnásobek many se postavy uvnitř slyší.")
sp("Vitální transfer", K, VI, "1+X", "dotek", "1 tvor", "ihned", "2 kola", 8, 117,
   "Předá X vlastních životů cíli (nejvýš polovinu maxima, jinak bezvědomí).")
sp("Vize", K, ME, "3 za 5 minut", "100 sáhů", "1 tvor", "dle many", "2 kola", 10, 117,
   "Vsugeruje obraz neexistující věci; Vůle vs. Vůle; jen inteligentní tvorové.")
sp("Voodoo", K, VI, "5 (10)", "40 sáhů", "1 tvor", "4 kola", "2 kola (+5 minut příprava)", 12, 117,
   "Figurka s částí těla oběti: bodnutí → Nevýhoda −5 (zrak, sluch, končetina…); Vůle vs. Vůle.")

KL = "Klerik"
ZP = "Základní prosby"
sp("Léčivé ruce", KL, ZP, 3, "dotek", "1 tvor", "ihned", "1 kolo", 6, 136,
   "Vyléčí 1k6 životů a zastaví krvácení. Temná: dotyk 1k6 zranění.", dmg="1k6")
sp("Očištění", KL, ZP, 3, "dotek", "1 porce", "ihned", "1 minuta", 6, 137,
   "Očistí porci jídla či měch vody od jedů a nákazy. Temná: jen pro vybrané.")
sp("Štít víry", KL, ZP, "3 (+2/kolo)", "koule 2 sáhy", "klerik", "dle přízně", "ihned", 6, 137,
   "+5 k základní obraně proti všem útokům; soustředění.")
sp("Úder moci", KL, ZP, 5, "20 sáhů", "1 tvor", "ihned", "1 kolo", 6, 137, "Psychický úder za 1k10 životů.", dmg="1k10")
sp("Uzdrav otravu", KL, ZP, "X", "dotek", "1 tvor", "ihned", "3 kola", 6, 137,
   "Zruší otravu; přízeň = nebezpečnost jedu.")

OP = "Obecné prosby (2. úroveň)"
sp("Hlas víry", KL, OP, 2, "–", "klerik", "1 směna", "1 kolo", 8, 142,
   "Hlas 3× silnější; při zjednávání pozornosti +3 k CHAR.")
sp("Klidný spánek", KL, OP, 4, "dotek", "1 tvor", "8 hodin", "1 kolo", 8, 142,
   "Klidný spánek bez můr; ráno odpočatý a +2 životy navíc.")
sp("Kopí pravého světla", KL, OP, 3, "100 sáhů", "tvorové v cestě", "ihned", "1 kolo", 8, 142,
   "Paprsek zraní nemrtvé, neviděné, magické a nadpozemské za 1k6+2; smrtelníkům neublíží.", dmg="1k6+2")
sp("Ochrana před temnotou", KL, OP, 4, "dotek", "1 tvor", "1 minuta", "1 kolo", 8, 143,
   "Nemrtví a nadpozemští mají proti chráněnému Nevýhodu −5; chrání i před kletbou a posedlostí.")
sp("Požehnání zdaru", KL, OP, 3, "dotek", "1 tvor", "1 kolo", "2 kola", 8, 143,
   "Výhoda +5 k příštímu hodu (do 24 h). Temná: Nevýhoda −5.")
sp("Vnuknutí", KL, OP, "5 / –", "kdekoliv", "1 tvor", "ihned", "ihned", 8, 143,
   "Krátké poselství obrazem či ve snu; při umírání i bez přízně.")
NA = "Nauka Žehnání aurami"
sp("Aura ocelové pěsti", KL, NA, "6 + 2/kolo", "koule 5 sáhů", "všichni v dosahu", "3 kola", "1 kolo", 8, 144,
   "Spojenci +2 k útoku. Temná: nepřátelé −2.")
sp("Aura proti temnotě", KL, NA, "6 + 2/kolo", "koule 5 sáhů", "všichni v dosahu", "3 kola", "1 kolo", 8, 144,
   "Prokletí, posedlí, nemrtví a nadpozemští nevstoupí.")
sp("Aura svatého štítu", KL, NA, "6 + 2/kolo", "koule 5 sáhů", "vybraní v dosahu", "3 kola", "1 kolo", 8, 144,
   "Vybraní +2 k obraně.")
sp("Léčivá aura", KL, NA, 10, "koule 5 sáhů", "všichni v dosahu", "ihned", "1 kolo", 8, 145,
   "Zvolení vyléčí 1k10 životů. Temná: všem v dosahu 1k10 zranění (Vůle vs. Vůle).", dmg="1k10")
SP_ = "Nauka Svaté pravdy"
sp("Doznání", KL, SP_, 3, "dotek", "1 tvor", "1 směna", "1 kolo", 12, 145,
   "Bolest zlomí vůli: Vůle vs. Výdrž; cíl na směnu ODO a CHAR −1 a rozmluví.")
sp("Falešné přátelství", KL, SP_, "3 + úroveň cíle", "10 sáhů", "1 tvor", "1 hodina", "2 kola", 12, 145,
   "Vůle vs. Vůle: cíl tě považuje za přítele, dokud mu neublížíš.")
DM = "Nauka Démonologie"
sp("Najdi temnotu", KL, DM, 3, "koule 5 sáhů", "temní tvorové", "1 minuta", "3 kola", 8, 145,
   "Vidí temné tvory (modrá záře) a nadpozemské (zlatá aura), i prokleté předměty.")
MI = "Nauka Milosrdenství"
sp("Napravení těla", KL, MI, 10, "dotek", "1 tvor", "ihned", "2 kola", 12, 146,
   "Vyléčí zlomeniny, svaly, šlachy (ne vrozené vady, ztracené údy) a 2k6 životů. Temná: ochromí smysl na 8 kol.",
   dmg="2k6")
sp("Odstraň kletbu", KL, DM, 13, "dotek", "předmět, místo či tvor", "ihned", "1 minuta", 12, 146,
   "Vůle vs. síla kletby (X) sejme prokletí. Temná: kletba +3 bez hodu.")
sp("Odstraň paralýzu", KL, MI, 5, "dotek", "1 tvor", "ihned", "3 kola", 12, 146,
   "Zruší ochromení nefyzického původu (strach, kouzla, jedy, kletby). Temná: paralýza na 4 kola (Vůle vs. Vůle).")
sp("Odvrácení temnoty", KL, DM, 3, "koule 5 sáhů", "temní tvorové v dosahu", "ihned", "2 kola", 10, 146,
   "Vůle vs. vyšší moc: nemrtví a nadpozemští prchají na 24 h.")
sp("Ošálení temnoty", KL, DM, 4, "–", "1 tvor", "1 směna", "1 kolo", 8, 147,
   "Klerik je pro nemrtvé a nadpozemské neviditelný; útok či kouzlo ho prozradí.")
BP = "Nauka Božích patronů"
sp("Posel bojovník", KL, BP, "2 + X (X ≤ úroveň)", "20 sáhů", "–", "3 kola", "1 kolo", 10, 147,
   "Posel: vyšší moc 15, 30 životů, ÚČ a OČ 1 + rozdělené X; útoky nehmotné, brání se jen OBR.")
sp("Posel rovnováhy", KL, BP, 12, "30 sáhů", "–", "6 kol", "2 kola", 10, 147,
   "„Kladivo na čarodějnice“: kouzelníkovi vysává 1k10 many za kolo (Vůle vs. 14). Vyšší moc 14, 24 životů.")
sp("Posel stezky", KL, BP, 5, "10 sáhů", "–", "1 hodina", "5 kol", 8, 148,
   "Ukáže cestu k místu, na které klerik myslí. Vyšší moc 11, 6 životů.")
sp("Posel umlčení", KL, BP, 12, "30 sáhů", "–", "6 kol", "2 kola", 12, 148,
   "Ruší cizí prosby: jejich obtížnost +1k10. Vyšší moc 13, 18 životů.")
BV = "Nauka Bojovníků víry"
sp("Svatá zbroj", KL, BV, 3, "–", "klerik", "ihned", "ihned", 8, 148, "Pohltí veškerá zranění jednoho útoku.")
sp("Udržení života", KL, MI, 3, "10 sáhů", "1 tvor", "1 minuta", "1 kolo", 8, 148,
   "Vážně zraněnému (pod 0) na 10 kol zastaví krvácení, jedy i kletby. Temná: umírajícího dorazí (Prosby vs. Vůle).")
sp("Útok štěstěny", KL, BV, 2, "–", "klerik", "1 kolo", "ihned", 8, 148, "Na útok hází dvakrát a vezme lepší.")
sp("Uzdrav nemocného", KL, MI, 5, "dotek", "1 tvor", "ihned", "3 kola", 10, 149,
   "Vyléčí běžné nemoci (vzácné do 2. dne); vážné a magické jen potlačí na 24 h. Temná: přivolá nemoc.")
sp("Vidění pravdy", KL, SP_, 3, "–", "klerik", "3 kola", "1 kolo", 11, 149,
   "Vůle vs. Vůle: pozná, zda mluvčí lže (uhne pohledem).")
sp("Vrácení úderu", KL, BV, 4, "–", "klerik", "1 kolo", "ihned", 10, 149,
   "Kdo klerika zraní, utrpí polovinu způsobených zranění.")
sp("Zapomnění", KL, SP_, 8, "dotek", "1 tvor", "ihned", "3 kola", 10, 149,
   "Vůle vs. Vůle: cíl zapomene poslední hodinu.")
sp("Zesil zranění", KL, BV, 2, "–", "klerik", "1 kolo", "ihned", 10, 149, "Zranění, která klerik v kole způsobí, jsou dvojnásobná.")

H = "Hraničář"
ZH = "Základní kouzla"
sp("Najdi úkryt", H, ZH, 3, "kruh 1 míle", "hraničář", "1 kolo", "1 kolo", 8, 53, "Směr k nejbližšímu přírodnímu úkrytu.")
sp("Najdi vodu", H, ZH, 3, "kruh 1 míle", "hraničář", "1 kolo", "1 kolo", 6, 53, "Směr a vzdálenost k přírodnímu zdroji pitné vody.")
sp("Rozdělej oheň", H, ZH, 2, "půl sáhu", "–", "ihned", "1 minuta", 6, 53, "Zapálí i mokré dřevo; ne pod vodou, ne živé tvory.")
sp("Znamení", H, ZH, 1, "dotek", "max. 10 značek", "1 den", "1 kolo", 6, 53, "Přírodní značka viditelná všem nebo jen hraničáři.")
MP, MR, MZ = "Magie pocestných", "Magie přírody", "Magie zvířat"
sp("Bdělý spánek", H, MP, "1 za 2 hodiny", "–", "30 sáhů", "dle many", "6 kol", 10, 58,
   "Ve spánku vycítí cizí v okolí a probudí se; spánek neobnoví duševní sílu.")
sp("Najdi zvíře", H, MZ, 3, "kruh 1 míle", "1 tvor", "1 směna", "2 kola", 6, 58, "Najde nejbližší zvíře daného druhu i konkrétní zvíře.")
sp("Neutralizuj jed", H, MR, 3, "dotek", "1 tvor", "ihned", "1 kolo", 8, 59, "Zneškodní nemagické jedy v těle.")
sp("Ochrana před bouří", H, MP, 3, "–", "kruh 2 sáhy", "8 hodin", "3 kola", 6, 59, "Aura proti dešti, sněhu, větru i nemagickému blesku.")
sp("Přivolej zvíře", H, MZ, 3, "kruh 1 míle", "1 tvor", "ihned", "4 kola", 8, 59, "Přivolá zvíře daného druhu nebo konkrétní jedince.")
sp("Rychlost chodce", H, MP, 3, "dotek", "1 tvor", "1 hodina", "3 kola", 8, 59, "Chůze o polovinu rychlejší bez únavy.")
sp("Uzdrav lehká zranění", H, MR, 3, "dotek", "1 živý tvor", "ihned", "1 kolo", 6, 59, "Vyléčí 1k6 + 2 životy.", dmg="1k6+2")
sp("Úder varování", H, MR, 4, "10 sáhů", "1 tvor", "ihned", "½ kola", 8, 59, "Mentální útok za 1k10 životů.", dmg="1k10")
sp("Zvířecí smysly", H, MZ, 4, "–", "hraničář", "1 hodina", "3 kola", 10, 60, "Vypůjčí si smysly známého zvířete.")


def for_class(cls: str) -> list[dict]:
    return [s for s in S if s["cls"] == cls]


def schools(cls: str) -> list[str]:
    out = []
    for s in for_class(cls):
        if s["school"] not in out:
            out.append(s["school"])
    return out


def get(name: str) -> dict | None:
    return next((s for s in S if s["name"] == name), None)


def mana_number(mana) -> int | None:
    """První číslo v ceně many (pro odečtení); None, když cena závisí na volbě (X)."""
    if isinstance(mana, int):
        return mana
    import re
    m = re.match(r"\s*(\d+)", str(mana))
    return int(m.group(1)) if m else None


def diff_number(diff) -> int:
    import re
    if isinstance(diff, int):
        return diff
    m = re.match(r"\s*(\d+)", str(diff))
    return int(m.group(1)) if m else 6
