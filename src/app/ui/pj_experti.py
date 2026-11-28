"""Stůl PJ → Nástroje → Experti: Pravidla pro experty – příručka PJ (fáze 7 plánu, PPE PJ s. 111–130)."""
from __future__ import annotations

import random

import flet as ft

from ..rules import drd_experti as ex
from .kit import column
from .pj_povolani import _card, _num, _result, _sw, _table

TABS = ["Vývoj", "Válečník", "Hraničář", "Hvozd", "Alchymista", "Kouzelník", "Zloděj", "Převody"]


def pj_experti(app):
    from ..core import Screen

    k = app.kit
    tab = app.ui.get("ex_tab", "Vývoj")
    controls: list[ft.Control] = [
        k.pills(TABS, tab, lambda v: app.go("pj_experti", ex_tab=v), wrap=True),
    ]
    controls += {"Vývoj": _stages, "Válečník": _warrior, "Hraničář": _ranger, "Hvozd": _forest,
                 "Alchymista": _alchemist, "Kouzelník": _wizard, "Zloděj": _thief, "Převody": _convert}[tab](app)
    controls.append(ft.Container(height=40))
    return Screen("Experti (PJ)", [column(controls)])


def _notes(app, items) -> list[ft.Control]:
    k = app.kit
    return [x for name, text in items for x in (k.text(name, size=14, weight=ft.FontWeight.BOLD), k.muted(text, size=12))]


def _stages(app) -> list[ft.Control]:
    k = app.kit
    rows = [x for lvl, age, name, text in ex.STAGES
            for x in (k.text(f"{lvl} úroveň · {name}", size=15, weight=ft.FontWeight.BOLD), k.muted(f"{age}. {text}", size=12))]
    return [_card(app, "Vývoj postav po 16. úrovni", rows + [k.muted(ex.DEATH_NOTE, size=12)], ex.STAGES_PAGE),
            k.muted("Tabulky úrovní, zkušeností a životů nad 15. úroveň a kouzla oborů jsou v hráčské části Pravidel pro "
                    "experty, která v podkladech zatím chybí.", size=12)]


def _warrior(app) -> list[ft.Control]:
    k = app.kit
    lvl = int(app.ui.get("ex_lvl", 16))
    mode = app.ui.get("ex_mode", "přímý boj")
    t = int(app.ui.get("ex_time", 0))
    fight = int(app.ui.get("ex_fight", 1))
    params = int(app.ui.get("ex_params", 1))
    humanoid = not app.ui.get("ex_nonhum", False)
    chance = ex.expert_estimate(lvl, mode, t, fight, params, untrained=bool(app.ui.get("ex_untr")),
                                fencer=bool(app.ui.get("ex_fencer")), humanoid=humanoid,
                                dumb_big=bool(app.ui.get("ex_dumb")))

    def roll(e):
        r = random.randint(1, 100)
        if chance <= 0:
            res = {"text": "Válečník nemá představu", "ok": False}
        elif r <= chance:
            res = {"text": f"Padlo {r} ≤ {chance} %: oznam skutečnost", "ok": True}
        else:
            res = {"text": f"Padlo {r}: oznam o asi {r - chance} % {'výš' if r % 2 else 'níž'}", "ok": False}
        app.go(app.screen, ex_est=res)

    return [_card(app, "Odhad soupeře od 16. úrovně", [
        _num(app, "ex_lvl", 16, "Úroveň", lo=1, hi=36),
        k.pills(list(ex.ESTIMATE_MODES), mode, lambda v: app.go(app.screen, ex_mode=v), equal=True),
        k.pills(ex.ESTIMATE_TIMES, ex.ESTIMATE_TIMES[t],
                lambda v: app.go(app.screen, ex_time=ex.ESTIMATE_TIMES.index(v)), wrap=True),
        _num(app, "ex_fight", 1, "Kolikátý boj s tímto druhem", lo=1, hi=9),
        _num(app, "ex_params", 1, "Kolik údajů současně", sub="2 −5 %, 3 −8 %, víc −10 %", lo=1, hi=6),
        _sw(app, "ex_untr", "Nepřirozený výcvik"),
        _sw(app, "ex_fencer", "Šermíř"),
        _sw(app, "ex_nonhum", "Soupeř není humanoid"),
        _sw(app, "ex_dumb", "Nestvůra velikosti C+ s inteligencí 0–1"),
        k.button(f"Hodit k% skrytě · šance {chance} %", roll, icon=ft.Icons.VISIBILITY_OFF_OUTLINED, height=48),
        *_result(app, "ex_est"),
        k.muted("Od 22. úrovně (šermíř 26.) můžeš sdělovat i absolutní životy a postihy. Prohlížením lze odhalit "
                "i přetvářku či vážnost zranění druha.", size=12),
    ], ex.ESTIMATE_PAGE), _card(app, "Pověst a finty", [k.muted(ex.REPUTATION_NOTE, size=13),
                                                         k.muted(ex.FEINT_NOTE, size=13)])]


def _ranger(app) -> list[ft.Control]:
    k = app.kit
    diff = int(app.ui.get("ex_terrain", 15))
    return [
        _card(app, "Druidův pohyb v lese", [
            _num(app, "ex_terrain", 15, "Náročnost terénu", lo=1, hi=40),
            k.text(f"Bonus k pohyblivosti +{ex.druid_move_bonus(diff)}", size=16, weight=ft.FontWeight.BOLD),
            k.muted("11–15 +1, 16–20 +2, nad 20 +3 (chůze i běh v lese).", size=12)], ex.DRUID_MOVE_PAGE),
        _card(app, "Hraničář, druid, chodec", _notes(app, ex.RANGER_NOTES), "PPE PJ s. 115–120"),
    ]


def _forest(app) -> list[ft.Control]:
    k = app.kit
    stage = app.ui.get("ex_stage", "IV")
    lvl = int(app.ui.get("ex_dlvl", 16))
    spell = app.ui.get("ex_fspell", "Láska lesa")
    ss = ex.forest_cast(spell, stage)
    ssd = ex.forest_cast(spell, stage, via_druid=True, druid_level=lvl)
    blk_spell = app.ui.get("ex_bspell", "Orientace")
    blk = ex.forest_block(blk_spell, stage, lvl)
    area = int(app.ui.get("ex_area", 100))
    pct = lambda v: "nemůže" if v is None else f"{v} %"  # noqa: E731
    return [
        _card(app, "Stupeň probuzenosti hvozdu", [
            k.pills(ex.FOREST_STAGES, stage, lambda v: app.go(app.screen, ex_stage=v), equal=True),
            k.muted(f"Hvozd reaguje na podnět asi v {ex.FOREST_REACT[stage]} % případů.", size=13),
            _num(app, "ex_dlvl", 16, "Úroveň druida", lo=1, hi=36),
        ], ex.FOREST_PAGE),
        _card(app, "Samovolné sesílání lesních kouzel", [
            k.pills(list(ex.FOREST_CAST), spell, lambda v: app.go(app.screen, ex_fspell=v), wrap=True),
            k.text(f"Samovolně {pct(ss)} · skrze druida {pct(ssd)}", size=15, weight=ft.FontWeight.BOLD),
            k.muted("Skrze druida: šance − úroveň druida; hvozd smí jedno kouzlo na jeden terč jednou mezi dvěma půlnocemi.",
                    size=12)]),
        _card(app, "Hvozd blokuje druidovo kouzlo", [
            k.pills(list(ex.FOREST_BLOCK), blk_spell, lambda v: app.go(app.screen, ex_bspell=v), wrap=True),
            k.text(f"Šance zablokování {pct(blk)}", size=15, weight=ft.FontWeight.BOLD),
            k.muted("− úroveň druida (kromě lásky a nenávisti lesa). Jeden pokus na kouzlo; magenergie propadne.",
                    size=12)]),
        _card(app, "Nenávist lesa a vadnutí", [
            k.text(f"Nenávist lesa: past Žvt + Int ~ {ex.forest_hate_danger(ex.FOREST_STAGES.index(stage) + 3)}",
                   size=15, weight=ft.FontWeight.BOLD),
            _num(app, "ex_area", 100, "Vadnutí – plocha (čtv. sáhů)", step=100, lo=0, hi=100000),
            k.text(f"Rychlé vadnutí: nebezpečnost {ex.wither_danger(area)}", size=15, weight=ft.FontWeight.BOLD)]),
        _card(app, "Probouzecí magenergie (magů)", _table(app, ex.FOREST_AWAKEN) + [k.muted(ex.FOREST_NOTES, size=12)]),
    ]


def _alchemist(app) -> list[ft.Control]:
    k = app.kit
    mat = app.ui.get("ex_mat", "dřevo")
    src = app.ui.get("ex_src", "puma")
    zia = int(app.ui.get("ex_zia", 1))
    fighters = int(app.ui.get("ex_fight2", 0))
    start = ex.fire_start(mat, src, zia, bool(app.ui.get("ex_ordbomb")))
    row = next(r for r in ex.FIRE if r[0] == mat)

    def ignite(e):
        r = random.randint(1, 100)
        app.go(app.screen, ex_fire={"text": f"Padlo {r}: " + ("hoří" if r <= start else "nechytlo"), "ok": r <= start})

    return [
        _card(app, "Požár", [
            k.pills([r[0] for r in ex.FIRE], mat, lambda v: app.go(app.screen, ex_mat=v), wrap=True),
            k.pills(["puma", "blesk", "zia"], src, lambda v: app.go(app.screen, ex_src=v), equal=True),
            *([_num(app, "ex_zia", 1, "Stupeň zasažení zia", lo=1, hi=10)] if src == "zia" else []),
            *([_sw(app, "ex_ordbomb", "Obyčejná puma (¼)")] if src == "puma" else []),
            _num(app, "ex_fight2", 0, "Hasičů s vodou", hi=20),
            k.text(f"Vznik {start} % · rozšíření {ex.fire_spread(mat, fighters)} % za hodinu · zhasne {row[5]} · "
                   f"poškození {row[6]}", size=14, weight=ft.FontWeight.BOLD),
            k.button(f"Vznikne požár? k% · {start} %", ignite, primary=False, icon=ft.Icons.LOCAL_FIRE_DEPARTMENT,
                     height=44),
            *_result(app, "ex_fire"), k.muted(ex.FIRE_NOTE, size=12)], ex.FIRE_PAGE),
        _card(app, "Chryzopras (magů za použití schopnosti)",
              _table(app, ex.CHRYSOPRASE) + [k.muted("Dobít nejvýš třikrát: 360, 240, 120 magů; pak kámen zkalí.",
                                                     size=12)], ex.CHRYSOPRASE_PAGE),
        _card(app, "Pyrofor: jedy a séra", [k.muted(ex.VENOM_NOTE, size=13)]),
        _card(app, "Theurg", _notes(app, ex.THEURG_NOTES)),
    ]


def _wizard(app) -> list[ft.Control]:
    k = app.kit
    lvl = int(app.ui.get("ex_wlvl", 16))
    taken = int(app.ui.get("ex_taken", 20))
    lives = int(app.ui.get("ex_lives", 13))
    chance = int(app.ui.get("ex_nchance", 48))
    roll = int(app.ui.get("ex_nroll", 32))
    base, mags = ex.new_spell_mags(lives / 2, roll, chance)
    known = int(app.ui.get("ex_known", 9))
    return [
        _card(app, "Čarodějova hůl", [
            _num(app, "ex_wlvl", 16, "Úroveň čaroděje", lo=1, hi=36),
            _num(app, "ex_taken", 20, "Odebráno najednou (magů)", step=5, hi=5000),
            k.text(f"Šance prasknutí {ex.staff_crack_chance(lvl, taken)} %", size=16, weight=ft.FontWeight.BOLD),
            k.muted("Prasklá hůl nevybuchne, ale zbytek magenergie neškodně vyprchá.", size=12)], "PPE PJ s. 125"),
        _card(app, "Vymýšlení nového kouzla", [
            _num(app, "ex_lives", 13, "Horní + dolní mez životů (součet)", lo=0, hi=500),
            _num(app, "ex_nchance", 48, "Šance na vymyšlení (%)", hi=99),
            _num(app, "ex_nroll", 32, "Padlo na k%", lo=1, hi=100),
            k.text(f"Základ {base:g} magu · výsledná magenergie {mags:g}", size=15, weight=ft.FontWeight.BOLD),
            k.muted("1 mag = 2 životy; čím lépe se vymýšlení povede, tím méně magů. PJ může dát bonus/postih ±50 %. "
                    "Příklad z příručky: 4–9 životů, šance 48, padlo 32 → 3,25 × 1,8.", size=12)], ex.NEW_SPELL_PAGE),
        _card(app, "Rozpoznávání kouzel", [
            _num(app, "ex_known", 9, "Zná kouzel téhož oboru", lo=0, hi=60),
            k.text(f"Pozná kouzlo: {ex.recognize_chance(known)} % · neznámé {ex.recognize_chance(known, False)} % · "
                   f"jen v křišťálové kouli {ex.recognize_chance(known, only_watched=True)} %", size=14,
                   weight=ft.FontWeight.BOLD),
            k.muted("Poznávací magii pozná vždy. Vracení toku času: vždy 10 %, že se něco pokazí.", size=12)]),
        _card(app, "Kouzelník, mág, čaroděj", _notes(app, ex.WIZARD_NOTES)),
    ]


def _thief(app) -> list[ft.Control]:
    k = app.kit
    sat = int(app.ui.get("ex_sat", 0))
    return [_card(app, "Úroveň měst a zemí", _table(app, ex.CITY_LEVELS) + [
        _num(app, "ex_sat", 0, "Průměrná spokojenost (2 roky)", step=50, lo=-1000, hi=1000),
        k.text(f"Oprava úrovně {ex.city_fix(sat):+d}", size=16, weight=ft.FontWeight.BOLD),
        k.muted(ex.SICCO_NOTES, size=12)], ex.SICCO_PAGE)]


def _convert(app) -> list[ft.Control]:
    k = app.kit
    frm = app.ui.get("ex_cfrom", "mag")
    val = int(app.ui.get("ex_cval", 10))
    rows = [(u, f"{ex.convert(val, frm, u):g}".replace(".", ",")) for u in ex.CONVERT_UNITS if u != frm]
    return [
        _card(app, "Tabulka převodů", [
            k.pills(ex.CONVERT_UNITS, frm, lambda v: app.go(app.screen, ex_cfrom=v), wrap=True),
            _num(app, "ex_cval", 10, f"Kolik ({frm})", lo=1, hi=1000000),
            *_table(app, rows), k.muted(ex.CONVERT_NOTE, size=12)], ex.CONVERT_PAGE),
        _card(app, "Magie a nové doplňky", _notes(app, ex.MAGIC_NOTES)),
    ]
