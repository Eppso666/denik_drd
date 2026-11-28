"""Stůl PJ → Nástroje → Povolání: podklady PJ k povoláním DrD (fáze 5 plánu, PPZ PJ 102–107, PPP PJ 113–122)."""
from __future__ import annotations

import random

import flet as ft

from ..rules import drd_povolani as pv
from .kit import column

TABS = ["Válečník", "Hraničář", "Alchymista", "Kouzelník", "Magie", "Zloděj"]


def pj_povolani(app):
    from ..core import Screen

    k = app.kit
    tab = app.ui.get("pv_tab", "Válečník")
    controls: list[ft.Control] = [
        k.pills(TABS, tab, lambda v: app.go("pj_povolani", pv_tab=v), wrap=True),
    ]
    controls += {"Válečník": _warrior, "Hraničář": _ranger, "Alchymista": _alchemist, "Kouzelník": _wizard,
                 "Magie": _magic, "Zloděj": _thief}[tab](app)
    controls.append(ft.Container(height=40))
    return Screen("Povolání (PJ)", [column(controls)])


# --- pomůcky --------------------------------------------------------------------------------------
def _num(app, key: str, default: int, label: str, sub: str | None = None, step: int = 1, lo: int = 0, hi: int = 9999):
    k = app.kit
    v = int(app.ui.get(key, default))
    return k.stepper(v, lambda e: app.go(app.screen, **{key: max(lo, v - step)}),
                     lambda e: app.go(app.screen, **{key: min(hi, v + step)}), label=label, sub=sub)


def _sw(app, key: str, label: str):
    return app.kit.switch_row(label, bool(app.ui.get(key, False)),
                              lambda e: app.go(app.screen, **{key: bool(e.control.value)}))


def _card(app, title: str, rows: list[ft.Control], page: str | None = None) -> ft.Control:
    k = app.kit
    head = [k.text(title, size=17, weight=ft.FontWeight.BOLD, head=True)]
    if page:
        head.append(k.muted(page, size=11))
    return k.framed(ft.Column(head + rows, spacing=8))


def _result(app, key: str) -> list[ft.Control]:
    r = app.ui.get(key)
    if not r:
        return []
    l = app.look
    return [app.kit.text(r["text"], size=16, weight=ft.FontWeight.BOLD, color=l.ok if r.get("ok") else l.bad),
            *([app.kit.muted(r["sub"], size=12)] if r.get("sub") else [])]


def _table(app, rows: list[tuple]) -> list[ft.Control]:
    k = app.kit
    return [ft.Row([k.muted(str(a), size=13, expand=True), k.text(str(b), size=14, weight=ft.FontWeight.W_600)])
            for a, b in rows]


# --- Válečník -------------------------------------------------------------------------------------
def _warrior(app) -> list[ft.Control]:
    k = app.kit
    lvl = int(app.ui.get("pv_lvl", 5))
    t = int(app.ui.get("pv_time", 0))
    fight = int(app.ui.get("pv_fight", 1))
    direct = not app.ui.get("pv_watch", False)
    chance = pv.estimate_chance(lvl, t, fight, direct=direct, untrained=bool(app.ui.get("pv_untr")),
                                two_params=bool(app.ui.get("pv_two")), fencer_humanoid=bool(app.ui.get("pv_fencer")))

    def roll(e):
        r = random.randint(1, 100)
        how, dev = pv.estimate_result(r, chance)
        if how == "neví":
            res = {"text": "Válečník nemá představu", "ok": False}
        elif how == "přesně":
            res = {"text": f"Padlo {r} ≤ {chance} %: oznam skutečnou hodnotu", "ok": True,
                   "sub": "Hod dělitelný 10 = válečník si je jistý." if r % 10 == 0 else None}
        else:
            res = {"text": f"Padlo {r}: oznam o asi {dev} % {how}", "ok": False,
                   "sub": "Fatální neúspěch – hodnota naprosto mimo." if r % 10 == 0 else
                   "Hráči neříkej, že to není přesně."}
        app.go(app.screen, pv_est=res)

    return [_card(app, "Odhad soupeře", [
        _num(app, "pv_lvl", 5, "Úroveň válečníka", lo=1, hi=36),
        k.pills(pv.ESTIMATE_TIMES, pv.ESTIMATE_TIMES[t], lambda v: app.go(app.screen, pv_time=pv.ESTIMATE_TIMES.index(v)),
                wrap=True),
        _num(app, "pv_fight", 1, "Kolikátý boj s tímto druhem", sub="2. +3 %, 3. +5 %, 4. +10 %, 5.+ +15 %", lo=1, hi=9),
        _sw(app, "pv_watch", "Jen pozoruje cizí boj (od 6. úrovně)"),
        _sw(app, "pv_untr", "Nepřirozený výcvik (−10 %)"),
        _sw(app, "pv_two", "Dva údaje současně (od 6. úrovně −5 %)"),
        _sw(app, "pv_fencer", "Šermíř proti humanoidovi"),
        k.button(f"Hodit k% skrytě · šance {chance} %", roll, icon=ft.Icons.VISIBILITY_OFF_OUTLINED, height=48),
        *_result(app, "pv_est"),
        k.muted("Po prvním odhadu už nehážeš znovu – s časem jen zpřesňuj podle rostoucí šance. "
                "Zvláštní útoky nestvůry neodhadne, dokud je nepoužije.", size=12),
    ], pv.ESTIMATE_PAGE)]


# --- Hraničář -------------------------------------------------------------------------------------
def _ranger(app) -> list[ft.Control]:
    k = app.kit
    mat = app.ui.get("pv_mat", pv.FLAMMABILITY[1][0])
    pct = dict(pv.FLAMMABILITY)[mat]

    def fire(e):
        r = random.randint(1, 100)
        app.go(app.screen, pv_fire={"text": f"Padlo {r}: " + ("vzplálo" if r <= pct else "nechytlo"), "ok": r <= pct})

    lvl = int(app.ui.get("pv_dlvl", 6))
    mode = int(app.ui.get("pv_amode", 0))
    iv = int(app.ui.get("pv_aiv", 0))
    ach = pv.animal_chance(lvl, mode, iv)
    contact = int(app.ui.get("pv_contact", 100))
    days = int(app.ui.get("pv_days", 1))
    worn = [w for w in pv.CONTACT_LOSS if app.ui.get("pv_w_" + w)]
    after = pv.contact_after(contact, days, worn, in_forest=bool(app.ui.get("pv_forest")))
    return [
        _card(app, "Pyrokineze a zapalování ohně", [
            k.pills([m for m, _ in pv.FLAMMABILITY], mat, lambda v: app.go(app.screen, pv_mat=v), wrap=True),
            k.button(f"Vzplane? k% · {pct} %", fire, primary=False, icon=ft.Icons.LOCAL_FIRE_DEPARTMENT, height=44),
            *_result(app, "pv_fire"),
            k.muted("Více zdrojů tepla na tutéž látku v jednom kole: hoď za každý zvlášť.", size=12),
        ], pv.FLAMMABILITY_PAGE),
        _card(app, "Telepatie", [k.muted(pv.TELEPATHY_NOTE, size=13)]),
        _card(app, "Druid: nepřirozené chování zvířat", [
            _num(app, "pv_dlvl", 6, "Úroveň druida", lo=6, hi=36),
            k.pills([a for a, _, _ in pv.ANIMALS], pv.ANIMALS[mode][0],
                    lambda v: app.go(app.screen, pv_amode=[a for a, _, _ in pv.ANIMALS].index(v)), wrap=True),
            _num(app, "pv_aiv", 0, f"Uplynulé intervaly ({pv.ANIMALS[mode][2]})", sub="+3 % za každý", hi=20),
            k.text(f"Šance {ach} %", size=16, weight=ft.FontWeight.BOLD),
            k.muted("Hází se jen jednou, pak jen zpřesňuj. Neúspěch: druid nepozná; fatální: myslí si opak.", size=12),
        ], pv.ANIMALS_PAGE),
        _card(app, "Druid: kontakt s hvozdem", [
            _num(app, "pv_contact", 100, "Kontakt nyní (%)", step=1, hi=100),
            _num(app, "pv_days", 1, "Počet dní", lo=1, hi=60),
            *[_sw(app, "pv_w_" + w, f"Nosí {w} (−{p} % za den)") for w, p in pv.CONTACT_LOSS.items()],
            _sw(app, "pv_forest", "Ve hvozdu bez železa (+1 % za den)"),
            k.text(f"Kontakt potom: {after} %", size=16, weight=ft.FontWeight.BOLD),
            k.muted("Při vstupu do hvozdu k%: padne víc než kontakt → ztrácí lesní kouzla (kontakt 0). Pomocná "
                    "kouzla: přání +3, prosba +6, stesk +12, nářek +18 %.", size=12),
        ], pv.CONTACT_PAGE),
        _card(app, "Chodcův meč", [k.muted(pv.SWORD_NOTE, size=13)]),
    ]


# --- Alchymista -----------------------------------------------------------------------------------
def _alchemist(app) -> list[ft.Control]:
    k = app.kit
    base = int(app.ui.get("pv_dbase", 87))
    lab = app.ui.get("pv_lab", "dílna")
    bad = int(app.ui.get("pv_bad", 0))
    mags = int(app.ui.get("pv_dmags", 100))
    dch = pv.distil_chance(base, lab, bad, mags)
    doses = int(app.ui.get("pv_doses", 3))
    od = pv.overdose_danger(doses)
    used = int(app.ui.get("pv_used", 0))
    staff = int(app.ui.get("pv_staff", 0))
    return [
        _card(app, "Vidění a získávání magenergie", [k.muted(pv.SEEING_NOTE, size=13),
                                                       *_table(app, pv.MAGENERGY_ITEMS),
                                                       k.muted(pv.MAGENERGY_PRICE, size=12)], pv.MAGENERGY_PAGE),
        _card(app, "Destilace magenergie", [
            _num(app, "pv_dbase", 87, "Základní šance (%)", hi=99),
            k.pills(["dílna", "laboratoř", "vlastní laboratoř"], lab, lambda v: app.go(app.screen, pv_lab=v), wrap=True),
            _num(app, "pv_bad", 0, "Horší podmínky (−%)", sub="pod širým nebem, tma… až 15", step=5, hi=15),
            _num(app, "pv_dmags", 100, "Magů v destilaci", sub="nad 500: −1 % za každých 10", step=50, hi=5000),
            k.text(f"Šance {dch} %", size=16, weight=ft.FontWeight.BOLD),
            k.muted("Nejvýš 99 %, 00 je vždy fatální neúspěch (výbuch, démon, poškozená hůl). Střídají-li se "
                    "alchymisté, počítej průměr podle času. (PPP PJ s. 116)", size=12),
        ]),
        _card(app, "Elementální hůl", [
            _num(app, "pv_used", 0, "Odebráno za 24 h (magů)", step=10, hi=5000),
            _num(app, "pv_staff", 0, "Teď v holi (magů)", step=10, hi=5000),
            k.text(f"Šance poškození {pv.staff_damage_chance(used, staff)} %", size=16, weight=ft.FontWeight.BOLD),
            k.muted("Výbuch: theurg 2 životy za mag v holi, tvorové do 1 sáhu 1 život za mag, do 2 sáhů polovina. "
                    "(PPP PJ s. 116)", size=12),
        ]),
        _card(app, "Předávkování lektvary", [
            _num(app, "pv_doses", 3, "Lektvarů dnes", lo=1, hi=12),
            k.text(f"Past na odolnost, nebezpečnost {od}" if od else "Zatím bez nebezpečí (do 3 lektvarů za den)",
                   size=16, weight=ft.FontWeight.BOLD),
            k.muted(f"Neúspěch: {pv.OVERDOSE_EFFECT}. Alchymista může použít bonus proti jedům. Stejně protijedy.",
                    size=12),
            k.muted(pv.ADDICTION_NOTE, size=12), k.muted(pv.AFTERTASTE_NOTE, size=12),
        ], pv.POTION_PAGE),
        _poison(app),
        _card(app, "Bomby, ohnivá hlína, rachejtle", [k.muted(
            "Odhad životnosti: šance lučby + úroveň; −5 % za každý další den do výbuchu, při kontrole pod 24 h +5 % za "
            "každé 2 hodiny. Neúspěch liché = déle, sudé = dřív (asi o tolik %, o kolik hod přesáhl). Navádění rachejtle "
            "na nejbližší cíl, jinak náhodný směr. Suroviny: postřeh; na podzim nápadnost −20 %, v zimě −50 %. "
            "(PPP PJ s. 117)", size=13)]),
    ]


def _poison(app) -> ft.Control:
    k = app.kit
    total = int(app.ui.get("pv_ptot", 14))
    units = int(app.ui.get("pv_punits", 6))
    start = int(app.ui.get("pv_pstart", 18))
    sched = pv.poison_schedule(total, units, start)
    return _card(app, "Působení jedu v čase", [
        _num(app, "pv_ptot", 14, "Ztráta životů celkem", lo=1, hi=200),
        _num(app, "pv_punits", 6, "Doba působení (jednotek)", sub="1 hodina = 6 směn, 10 minut = 1 směna", lo=1, hi=60),
        _num(app, "pv_pstart", 18, "Začne působit po (jednotkách)", hi=200),
        k.muted(" · ".join(f"{u}.: −{d}" for u, d in sched), size=13),
        k.muted("Můžeš rozdělit i jen na pár částí (třeba 5 + 5 + 4). (PPP PJ s. 117–118)", size=12),
    ])


# --- Kouzelník ------------------------------------------------------------------------------------
def _wizard(app) -> list[ft.Control]:
    k = app.kit
    fam = app.ui.get("pv_fam", "Havran")
    pct = pv.FAMILIAR_CHANCE[fam]

    def call(e):
        r = random.randint(1, 100)
        app.go(app.screen, pv_famres={"text": f"Padlo {r}: " + ("přítel přišel" if r <= pct else "nepodařilo se"),
                                      "ok": r <= pct})

    return [
        _card(app, "Objevení přítele", [
            k.pills(list(pv.FAMILIAR_CHANCE), fam, lambda v: app.go(app.screen, pv_fam=v), equal=True),
            k.button(f"Vyvolat · k% · {pct} %", call, primary=False, icon=ft.Icons.PETS, height=44),
            *_result(app, "pv_famres"), k.muted(pv.FAMILIAR_NOTE, size=12)], "PPZ PJ s. 105"),
        _card(app, "Hypnóza a neviditelnost", [k.muted(pv.HYPNOSIS_NOTE, size=13), k.muted(pv.INVIS_NOTICE, size=13)]),
        _card(app, "Působení kouzel", [x for name, text in pv.SPELL_NOTES
                                       for x in (k.text(name, size=14, weight=ft.FontWeight.BOLD),
                                                 k.muted(text, size=12))]),
    ]


# --- Magie ----------------------------------------------------------------------------------------
def _magic(app) -> list[ft.Control]:
    k = app.kit
    base = int(app.ui.get("pv_ibase", 9))
    mx = int(app.ui.get("pv_imax", 28))
    want = int(app.ui.get("pv_iwant", 5))
    ok, rounds = pv.indefinite_spell(base, mx, want)
    res = ("Kouzlo se nepovede – základ přesahuje ohlášené maximum." if rounds == 0 else
           f"Povedlo se na {rounds} {'kolo' if rounds == 1 else 'kola' if rounds < 5 else 'kol'}"
           + ("" if ok else f" (chtěl {want}) – spotřebuje celé maximum {mx} magů"))
    cls = app.ui.get("pv_icls", "Kouzelník")
    lvl = int(app.ui.get("pv_iclvl", 6))
    br = {"Hraničář": None, "Druid": "Druid", "Chodec": "Chodec"}.get(cls)
    bonus = pv.casting_ini_bonus("Hraničář" if cls in ("Hraničář", "Druid", "Chodec") else cls, lvl, br)
    trained = bool(app.ui.get("pv_strain"))
    return [
        _card(app, "Kouzlo s neurčitou magenergií", [
            _num(app, "pv_ibase", 9, "Základní magenergie za kolo", lo=1, hi=200),
            _num(app, "pv_imax", 28, "Ohlášené maximum (magů)", lo=1, hi=500),
            _num(app, "pv_iwant", 5, "Chtěná doba (kol)", lo=1, hi=60),
            k.text(res, size=15, weight=ft.FontWeight.BOLD, color=app.look.ok if ok else app.look.bad),
            k.muted("Hráč ohlásí, kolik magů je ochoten dát nejvýš. Fatální neúspěch = přijde o celé maximum. "
                    "Při podcenění oběti (vyšší ŽS) rozhoduj skrytě. (Příklad z příručky: 9 za kolo, max 28 → 3 kola.)",
                    size=12),
        ], "PPZ PJ s. 106"),
        _card(app, "Iniciativa při kouzlení", [
            k.pills(["Kouzelník", "Hraničář", "Druid", "Chodec", "Jiný"], cls, lambda v: app.go(app.screen, pv_icls=v),
                    wrap=True),
            _num(app, "pv_iclvl", 6, "Úroveň", lo=1, hi=36),
            k.text(f"Bonus k iniciativě +{bonus}", size=16, weight=ft.FontWeight.BOLD),
            k.muted(pv.CASTING_INI_NOTE, size=12)], "PPP PJ s. 121"),
        _card(app, "Kouzelné svitky", [
            _sw(app, "pv_strain", "Postava je o svitcích poučena (kouzelník, alchymista)"),
            k.text(f"Čtení: past Žvt + Int ~ {pv.scroll_danger(trained)} ~ úspěch/neúspěch", size=15,
                   weight=ft.FontWeight.BOLD),
            k.muted("Výsledek 1 a méně = fatální neúspěch (zraní sebe nebo přátele). Kouzelník a hraničář proti pasti "
                    "nehází, alchymista ze svých svitků také ne. Poznat cizí svitek: past Int ~ 16, −1 za každou "
                    "příležitost ho prohlédnout. " + pv.SCROLL_EXPLOSION, size=12),
        ], pv.SCROLL_PAGE),
        _card(app, "Meditace a proměny", [k.muted(pv.MEDITATION_NOTE, size=13), k.muted(pv.METAMORPH_NOTE, size=13)]),
    ]


# --- Zloděj ---------------------------------------------------------------------------------------
def _thief(app) -> list[ft.Control]:
    k = app.kit
    mags = int(app.ui.get("pv_kmags", 6))
    price = int(app.ui.get("pv_price", 60))
    chance = int(app.ui.get("pv_tchance", 15))

    def est(e):
        r = random.randint(1, 100)
        how, f, told = pv.treasure_estimate(price, r, chance)
        text = f"Padlo {r}: oznam {told} zl" + ("" if how == "přesně" else f" ({how}, ×{f})")
        app.go(app.screen, pv_tres={"text": text, "ok": how == "přesně",
                                    "sub": None if how == "přesně" else "Hráči neříkej, že je odhad špatný."})

    return [
        _card(app, "Lupičův klíč", [
            _num(app, "pv_kmags", 6, "Magů vložených do zámku", lo=0, hi=60),
            k.text(f"Úspěšnost kouzla zaklep {pv.lock_key_penalty(mags)} %", size=16, weight=ft.FontWeight.BOLD),
        ], "PPP PJ s. 120"),
        _card(app, "Odhad ceny šperku", [
            _num(app, "pv_price", 60, "Skutečná cena (zl)", step=5, lo=1, hi=100000),
            _num(app, "pv_tchance", 15, "Šance lupiče (%)", lo=0, hi=99),
            k.button("Hodit k% skrytě", est, icon=ft.Icons.VISIBILITY_OFF_OUTLINED, height=44),
            *_result(app, "pv_tres"),
            k.muted(pv.JEWEL_NOTE + " Fatální neúspěch: namluv mu cokoli.", size=12),
        ], "PPP PJ s. 120"),
        _card(app, "Úroveň měst", _table(app, pv.CITY_LEVELS)
              + [k.muted("Úroveň siccovy sítě nemůže být vyšší než úroveň nejvýznamnější osoby ve městě.", size=12)],
              pv.CITY_PAGE),
    ]
