"""Kouřový test UI: sestaví každou obrazovku obou her a „klikne“ na všechna tlačítka a dialogy."""
import flet as ft
import pytest

from app import model
from app.rules import drd
from app.ui import magic, start
from conftest import Ev, drain, walk

SCREENS = ["postava", "batoh", "katalog", "kostky", "postup", "dovednosti", "denik"]


def handlers(view_list):
    for v in view_list:
        for c in walk(v):
            for attr in ("on_click", "on_change"):
                h = getattr(c, attr, None)
                if callable(h):
                    yield c, attr, h


def click_everything(app, page, rounds=2):
    """Klikne na každý ovládací prvek aktuální obrazovky a potvrdí otevřené dialogy."""
    clicked = 0
    for _ in range(rounds):
        snapshot = list(handlers(page.views))
        screen = app.screen
        for ctrl, attr, h in snapshot:
            if attr == "on_change" and isinstance(ctrl, ft.NavigationBar):
                ctrl.selected_index = 0
            h(Ev(ctrl))
            clicked += 1
            # potvrď / zavři dialogy
            while page.dialogs:
                d = page.dialogs[-1]
                acts = getattr(d, "actions", None) or []
                target = None
                for a in reversed(acts):
                    if callable(getattr(a, "on_click", None)):
                        target = a
                        break
                if target is None:
                    page.dialogs.pop()
                    continue
                n = len(page.dialogs)
                target.on_click(Ev(target))
                if len(page.dialogs) >= n:
                    page.dialogs.pop()
            drain(page)
            if app.screen != screen or app.char is None:
                if app.char is None:
                    return clicked
                app.go(screen)
    return clicked


@pytest.mark.parametrize("system,cls", [("dh", "Válečník"), ("drd", "Válečník"), ("drd", "Zloděj"),
                                        ("drd", "Hraničář"), ("drd", "Kouzelník")])
def test_all_screens_build_and_click(make_app, system, cls):
    app, page = make_app()
    race = "Trpaslík"
    attrs = [18, 9, 19, 10, 7] if system == "dh" else [16, 8, 15, 10, 5]
    c = model.create_character(system, "Test Testovič", race, cls, attrs)
    c["abilities"].append({"name": "Stopování", "pct": 60, "attr": None, "kind": "Schopnost povolání"})
    app.add_character(c)
    app.bestiary[system].append({"id": "b1", "name": "Krysa", "hp": 7, "uc": 2, "oc": 4, "dmg": 1})
    app.open_character(c["id"])
    drain(page)
    for s in SCREENS:
        app.active = c["id"]
        app.go(s)
        assert page.views, s
        n = click_everything(app, page)
        assert n > 0, s
    assert app.store.data, "nic se neuložilo"


def test_generator_both_systems_manual_and_auto(make_app):
    app, page = make_app()
    app.render()
    start.open_generator(app)
    for sys_name in ("Dračí Hlídka", "Dračí doupě 1.6"):
        for mode in ("Automaticky", "Ručně"):
            app.ui["gen_sys"] = "dh" if sys_name == "Dračí Hlídka" else "drd"
            app.ui["gen_mode"] = "auto" if mode == "Automaticky" else ("points" if sys_name == "Dračí Hlídka"
                                                                      else "manual")
            start.reset_gen(app)
            app.go("generator")
            # zvýšit první vlastnost a ubrat poslední
            if mode == "Ručně":
                start.step(app, 4, -1)
                start.step(app, 0, +1)
                start.step(app, 1, +1)  # pool je plný → nesmí přidat
                if app.ui["gen_sys"] == "dh":
                    assert sum(app.ui["gen_points"]) == 20
                    assert app.ui["gen_points"] == [5, 4, 4, 4, 3]
    # vytvoř postavu DrD přes tlačítko
    app.ui.update({"gen_sys": "drd", "gen_mode": "auto", "gen_name": "Elwin"})
    start.reset_gen(app)
    app.go("generator")
    buttons = [c for c, a, h in handlers(page.views) if getattr(c, "data", None) == "primary"]
    buttons[-1].on_click(Ev(buttons[-1]))
    drain(page)
    # po vytvoření se aplikace vrátí na seznam postav
    assert app.screen == "start"
    c = app.chars[app.order[0]]
    assert c["system"] == "drd" and c["name"] == "Elwin"


def test_avatar_pick_and_remove(make_app):
    import asyncio
    from app.ui import avatar as avatar_ui
    app, page = make_app()
    c = model.create_character("drd", "Elwin Stříbrný", "Elf", "Kouzelník", [10, 12, 10, 16, 14])
    app.add_character(c)
    app.open_character(c["id"])
    drain(page)

    async def fake_pick(**kw):
        return b"\x89PNG fake"
    app.pick_image = fake_pick
    asyncio.run(avatar_ui.pick_avatar(app, c))
    drain(page)
    assert c["avatar"] and app.images[c["avatar"]] == b"\x89PNG fake"
    app.go("postava")
    assert any(isinstance(x, ft.Image) for v in page.views for x in walk(v))
    app.go("start")
    assert any(isinstance(x, ft.Image) for v in page.views for x in walk(v))
    avatar_ui.avatar_menu(app, c)
    assert page.dialogs
    asyncio.run(avatar_ui.remove_avatar(app, c))
    drain(page)
    assert c["avatar"] is None


def test_start_empty_and_list(make_app):
    app, page = make_app()
    app.render()
    assert page.views
    c = model.create_character("dh", "A", "Elf", "Kouzelník", [10, 10, 10, 10, 10])
    app.add_character(c)
    app.render()
    drain(page)
    assert app.store.data["order"] == [c["id"]]


def test_persistence_roundtrip(make_app):
    app, page = make_app()
    c = model.create_character("drd", "B", "Hobit", "Zloděj", [5, 16, 10, 12, 14])
    app.add_character(c)
    drain(page)
    app2, page2 = make_app()
    app2.store = app.store
    import asyncio
    asyncio.run(app2.load())
    assert app2.chars[c["id"]]["name"] == "B"


def test_drd_generator_class_card_and_levels(make_app):
    app, page = make_app()
    app.render()
    start.open_generator(app)
    app.ui.update({"gen_sys": "drd", "gen_cls": "Zloděj", "gen_race": "Hobit"})
    start.reset_gen(app)
    app.go("generator")
    texts = [getattr(c, "value", "") for v in page.views for c in walk(v)]
    assert "Převleky" in texts and "ZÁKLADNÍ VLASTNOSTI POVOLÁNÍ" in texts
    pill5 = next(c for v in page.views for c in walk(v)
                 if isinstance(c, ft.Container) and getattr(getattr(c, "content", None), "value", None) == "5")
    pill5.on_click(Ev(pill5))
    drain(page)
    assert app.ui["gen_lvl"] == 5


def _drd_char(app, page, cls, level=1, branch=None, attrs=(10, 12, 12, 17, 14), race="Člověk"):
    c = model.create_character("drd", "Test", race, cls, list(attrs))
    c["level"] = level
    c["branch"] = branch
    app.add_character(c)
    app.open_character(c["id"])
    drain(page)
    return c


def test_wizard_spells_and_familiar(make_app):
    from app.rules import drd_kouzla
    from app.ui import companions, magic
    app, page = make_app()
    c = _drd_char(app, page, "Kouzelník")
    assert c["mana_max"] == 8  # INT 17, 1. úroveň
    app.go("kouzla")
    texts = [getattr(x, "value", "") for v in page.views for x in walk(v)]
    assert "Dým" in texts and "Ohnivý déšť" in texts and "Bábelská rybka" not in texts  # PPP až od 6. úr.
    # naučit se 3 kouzla (limit 1. úrovně), čtvrté už ne
    for name in ("Modré blesky", "Dým", "Hyperprostor", "Světlo"):
        names = c["spells"]
        if len(names) < 3:
            names.append(name)
    assert len(c["spells"]) == magic.spell_limit(c) == 3
    app.go("postava")
    texts = [getattr(x, "value", "") for v in page.views for x in walk(v)]
    assert any("Kouzla 3/3" in str(t) for t in texts)
    magic.spell_detail(app, c, drd_kouzla.SPELL_BY_NAME["Modré blesky"], known=True)
    assert page.dialogs
    page.dialogs.clear()
    companions.add_companion(app, c, "přítel", "Havran")
    drain(page)
    texts = [getattr(x, "value", "") for v in page.views for x in walk(v)]
    assert "Havran" in texts and "ÚČ" in texts
    # čaroděj na 11. úrovni má silnějšího havrana
    c["level"], c["branch"] = 11, "Čaroděj"
    from app.rules import drd_obory
    st = drd_obory.companion_stats(c["companions"][0], c["cls"], c["level"], c["branch"])
    assert st["Magenergie"] == "15" and st["Počet kouzel"] == "6"
    app.go("kouzla")
    texts = [getattr(x, "value", "") for v in page.views for x in walk(v)]
    assert "Bábelská rybka" in texts
    for scr in ("kouzla", "obor", "postava", "postup"):
        app.go(scr)
        assert click_everything(app, page) > 0, scr


def test_postup_to_6_requires_branch(make_app):
    from app.ui import character
    app, page = make_app()
    c = _drd_char(app, page, "Zloděj", level=5, attrs=(10, 16, 12, 10, 14))
    character.open_postup(app)
    assert app.ui["lvl"]["level"] == 6
    texts = [getattr(x, "value", "") for v in page.views for x in walk(v)]
    assert "Lupič" in texts and "Sicco" in texts
    save_btn = [x for v in page.views for x in walk(v) if getattr(x, "data", None) == "primary"][-1]
    save_btn.on_click(Ev(save_btn))
    drain(page)
    assert c["level"] == 5 and not c.get("branch")  # bez volby oboru se neuloží
    app.ui["lvl"]["branch"] = "Lupič"
    app.go("postup")
    save_btn = [x for v in page.views for x in walk(v) if getattr(x, "data", None) == "primary"][-1]
    save_btn.on_click(Ev(save_btn))
    drain(page)
    assert c["level"] == 6 and c["branch"] == "Lupič"
    texts = [getattr(x, "value", "") for v in page.views for x in walk(v)]
    assert "Nenápadnost" in texts and "Křišťálový klíč" in texts


def test_ranger_dog(make_app):
    from app.ui import companions
    app, page = make_app()
    c = _drd_char(app, page, "Hraničář", level=1)
    companions.add_companion(app, c, "pes", "Pes válečný")
    drain(page)
    texts = [getattr(x, "value", "") for v in page.views for x in walk(v)]
    assert "Pes válečný" in texts
    c["level"] = 6  # pes je u pána 5 úrovní → zesílí
    app.go("postava")
    texts = [getattr(x, "value", "") for v in page.views for x in walk(v)]
    assert "ZESÍLIL" in texts and "6" in texts


def test_catalog_add_and_buy(make_app):
    from app.ui import catalog
    app, page = make_app()
    c = _drd_char(app, page, "Válečník", attrs=(16, 12, 15, 10, 10))
    c["money"] = {"zl": 30, "st": 0, "md": 0}
    items = catalog.rules_catalog(c)
    sword = next(i for i in items if i["name"] == "Široký meč")
    assert (sword["attack"], sword["damage"], sword["defense"], sword["weight_mn"]) == (5, 0, 0, 30)
    catalog.item_dialog(app, sword)
    buy = next(a for a in page.dialogs[-1].actions if a.content == "Koupit")
    buy.on_click(Ev(buy))
    drain(page)
    assert c["money"] == {"zl": 30, "st": 0, "md": 0}  # první klepnutí jen žádá potvrzení
    assert buy.content == "Zaplatit 24 zl?"
    buy.on_click(Ev(buy))
    drain(page)
    assert c["money"] == {"zl": 6, "st": 0, "md": 0}
    assert any(i["name"] == "Široký meč" and i["equipped"] for i in c["items"])
    assert model.weapons(c)[0]["attack"] == 5
    # bez zbroje má DrD postava KZ 1; s kroužkovou 5
    assert model.armor_quality(c) == 1
    mail = next(i for i in items if i["name"] == "Kroužková zbroj")
    assert mail["weight_mn"] == 350 and mail["quality"] == 5
    assert catalog.price_md("1 zl 5 st") == 150


def test_cenik_ppz_101(make_app):
    from app.ui import catalog
    from app.rules import drd_vybava
    # převody a rozpětí cen
    assert catalog.price_md("5 zl 5 st") == 550 and catalog.price_md("1 st 5 md") == 15
    assert catalog.price_range("5 st až 3 zl") == (50, 300)
    assert catalog.price_range("1–3 zl") == (100, 300) and catalog.price_range("5–15 st") == (50, 150)
    assert catalog.price_range("?") is None and catalog.price_md("1–3 zl") is None
    assert catalog.fmt_md(1234) == "12 zl 3 st 4 md" and catalog.fmt_md(0) == "0 md"
    # směna mincí
    assert catalog.exchange({"zl": 1, "st": 0, "md": 0}, "zl") == {"zl": 0, "st": 10, "md": 0}
    assert catalog.exchange({"zl": 0, "st": 12, "md": 25}, "sloucit") == {"zl": 1, "st": 4, "md": 5}
    assert catalog.exchange({"zl": 0, "st": 0, "md": 3}, "st") is None
    # ceník: každá výstroj má cenu a odkaz na stránku
    app, page = make_app()
    c = _drd_char(app, page, "Zloděj", attrs=(12, 16, 12, 12, 12))
    assert c["money"] == {"zl": drd_vybava.START_MONEY_ZL, "st": 0, "md": 0}
    items = catalog.rules_catalog(c)
    gear = [i for i in items if i["category"] == "Ostatní"]
    assert all(i["price"] for i in gear)
    torna = next(i for i in gear if i["name"] == "Kožená torna")
    assert catalog.price_md(torna["price"]) == 550 and torna["weight_mn"] == 20 and "PPZ s. 101" in torna["info"]
    assert {"Jídlo a služby", "Oblečení a zvířata"} <= {i["group"] for i in items}
    # nákup s rozpětím: dolní mez, po úpravě ceny platí zadanou
    c["money"] = {"zl": 2, "st": 0, "md": 0}
    nocleh = next(i for i in gear if i["name"] == "Nocleh v hostinci")
    catalog.item_dialog(app, nocleh)
    dlg = page.dialogs[-1]
    fields = [x for x in walk(dlg) if getattr(x, "label", None) == "Cena za kus"]
    assert fields[0].value == "1 zl"
    fields[0].value = "2 zl"
    fields[0].on_change(Ev(fields[0]))
    buy = next(a for a in dlg.actions if str(a.content).startswith("Koupit"))
    buy.on_click(Ev(buy))
    buy.on_click(Ev(buy))
    drain(page)
    assert c["money"] == {"zl": 0, "st": 0, "md": 0}
    assert any(i["name"] == "Nocleh v hostinci" for i in c["items"])
    assert c["history"][0]["value"] == "1× Nocleh v hostinci za 2 zl"


def test_mana_gauge_for_casters(make_app):
    app, page = make_app()
    for cls, attrs, expected in (("Kouzelník", (10, 12, 10, 17, 16), 8), ("Alchymista", (10, 14, 13, 10, 10), 8),
                                 ("Hraničář", (12, 12, 12, 13, 10), 0)):
        c = model.create_character("drd", "M", "Člověk", cls, list(attrs))
        assert c["mana_max"] == expected, cls
        c["mana_max"] = c["mana"] = 0  # postava ze starší verze
        app.add_character(c)
        app.open_character(c["id"])
        drain(page)
        texts = [getattr(x, "value", "") for v in page.views for x in walk(v)]
        assert "Magenergie" in texts, cls
        assert c["mana_max"] == expected  # doplněno z tabulky
    # válečník magenergii nemá
    c = model.create_character("drd", "V", "Člověk", "Válečník", [16, 12, 15, 10, 10])
    app.add_character(c)
    app.open_character(c["id"])
    drain(page)
    texts = [getattr(x, "value", "") for v in page.views for x in walk(v)]
    assert "Magenergie" not in texts


def test_status_penalty_and_fight_mods(make_app):
    app, page = make_app()
    c = model.create_character("drd", "Kram", "Kudůk", "Zloděj", [10, 14, 13, 10, 12])
    c["hp_max"], c["hp"] = 12, 2
    app.add_character(c)
    app.open_character(c["id"])
    drain(page)
    assert model.status(c)[0] == "Vyřazena z boje"
    assert model.combat_penalty(c)[0] == -1
    texts = [str(getattr(x, "value", "")) for v in page.views for x in walk(v)]
    assert any("vyřazení při 2" in t for t in texts)
    assert click_everything(app, page) > 0


def test_dh_levelup_flow(make_app):
    from app.rules import dh
    from app.ui import character
    app, page = make_app()
    c = model.create_character("dh", "Meredil", "Elf", "Kouzelník", [6, 9, 8, 18, 15])
    assert c["mana_max"] == dh.class_mana("Kouzelník", 1, c["attrs"]) and c["xp_next"] == 550
    c["level"] = 2
    app.add_character(c)
    app.open_character(c["id"])
    character.open_postup(app)
    w = app.ui["lvl"]
    assert w["level"] == 3 and w["mana_max"] == dh.class_mana("Kouzelník", 3, c["attrs"])
    assert w["skill_points"] == c.get("skill_points", 0) + 9
    texts = [str(getattr(x, "value", "")) for v in page.views for x in walk(v)]
    assert any("charakterové body" in t.lower() for t in texts)
    assert click_everything(app, page) > 0


def test_ranger_spells_abilities_and_active(make_app):
    from app.rules import drd_hranicar
    app, page = make_app()
    c = model.create_character("drd", "Buk", "Elf", "Hraničář", [12, 13, 12, 15, 10])
    assert drd_hranicar.ranger_spells(1, None) == []
    assert len(drd_hranicar.ranger_spells(2, None)) == 9
    c.update(level=8, branch="Druid", mana=40, mana_max=40)
    names = [s["name"] for s in drd_hranicar.ranger_spells(8, "Druid")]
    assert "Cit dřeva" in names and "Úder zloby" in names and "Dvojitý sek" not in names
    assert "Dvojitý sek" in [s["name"] for s in drd_hranicar.ranger_spells(6, "Chodec")]
    assert drd_hranicar.ability_slots(3, None) == 0 and drd_hranicar.ability_slots(8, "Druid") == 2
    assert drd_hranicar.ability_grade(8, 4) == 5
    assert "750" in drd_hranicar.ability_value("Telekineze", 5)
    assert drd_hranicar.ability_roll(40) == "Telekineze" and drd_hranicar.ability_roll(76) == "Telepatie"
    c["abilities_mind"] = [{"name": "Telepatie", "since": 4}]
    app.add_character(c)
    app.open_character(c["id"])
    drain(page)
    texts = [str(getattr(x, "value", "")) for v in page.views for x in walk(v)]
    assert any("Mimosmyslové schopnosti 1/2" in t for t in texts)
    assert any(t.startswith("dosah 300 sáhů") for t in texts)
    # seslání bez hodu, odečet magenergie a sledování trvání
    s = drd_hranicar.SPELL_BY_NAME["Telepatická ochrana"]
    assert magic.parse_duration(s["duration"]) == (1, "den")
    assert magic.parse_duration("3 směny") == (3, "směna") and magic.parse_duration("ihned") == (0, "kolo")
    magic.add_active(c, "Rychlost", 2, "kolo")
    assert magic.tick(c, "kolo") == [] and magic.tick(c, "kolo") == ["Rychlost"] and c["active"] == []
    for scr in ("postava", "kouzla"):
        app.go(scr)
        assert click_everything(app, page) > 0, scr


def test_alchemist_crafting(make_app):
    from app.rules import drd_alchymie
    app, page = make_app()
    c = model.create_character("drd", "Bublina", "Trpaslík", "Alchymista", [12, 15, 14, 11, 9])
    c.update(mana=20, raw=30)
    rk = drd_alchymie.ITEM_BY_NAME["Lektvar rudého kříže"]
    assert drd_alchymie.craft_problem(c, rk) is None
    assert "suroviny" in drd_alchymie.craft_problem(c, drd_alchymie.ITEM_BY_NAME["Metamorfóza"])
    assert drd_alchymie.success_chance(15) == 74
    assert drd_alchymie.ITEM_BY_NAME["Meč noci"]["sphere"] == 4
    app.add_character(c)
    app.open_character(c["id"])
    drain(page)
    app.go("alchymie")
    texts = [str(getattr(x, "value", "")) for v in page.views for x in walk(v)]
    assert "Lektvar rudého kříže" in texts
    app.go("alchymie", alch_q="rudeho")  # hledání bez diakritiky
    texts = [str(getattr(x, "value", "")) for v in page.views for x in walk(v)]
    assert "Lektvar rudého kříže" in texts and "Rychlost" not in texts
    magic.craft_dialog(app, c, rk)
    page.dialogs[-1].actions[0].on_click(Ev(None))  # Vyrobit → formulář
    page.dialogs[-1].actions[-1].on_click(Ev(None))  # potvrdit
    drain(page)
    assert c["mana"] == 15 and c["raw"] == 20
    app.go("alchymie", alch_q="")
    assert click_everything(app, page) > 0


def test_catalog_and_spell_search(make_app):
    from app.ui.kit import matches
    assert matches("rude kriz", "Lektvar rudého kříže") and not matches("meč", "Dýka")
    app, page = make_app()
    c = model.create_character("drd", "Kram", "Člověk", "Kouzelník", [10, 12, 12, 16, 10])
    app.add_character(c)
    app.open_character(c["id"])
    drain(page)
    app.go("katalog", cat_q="sekera")
    texts = [str(getattr(x, "value", "")) for v in page.views for x in walk(v)]
    assert any("sekera" in t.lower() for t in texts)
    app.go("kouzla", spell_q="blesky")
    texts = [str(getattr(x, "value", "")) for v in page.views for x in walk(v)]
    assert "Modré blesky" in texts and "Dým" not in texts


def test_sheet_xp_and_version(make_app):
    from app import version
    from app.ui import sheet
    app, page = make_app()
    c = model.create_character("drd", "Šipka <b>", "Hobit", "Hraničář", [9, 15, 11, 13, 10])
    c.update(level=6, branch="Chodec", abilities_mind=[{"name": "Pyrokineze", "since": 4}])
    c["notes"].append({"title": "Mapa", "text": "jeskyně", "pinned": True})
    out = sheet.sheet_html(c)
    assert "Šipka &lt;b&gt;" in out and "Dvojitý sek" in out and "Pyrokineze" in out and "jeskyně" in out
    rows = sheet.xp_rows(c)
    assert rows[1] == (2, 525, 2) and len(rows) == 16
    dh_c = model.create_character("dh", "Gorm", "Trpaslík", "Válečník", [18, 9, 19, 10, 7])
    assert len(sheet.xp_rows(dh_c)) == 24 and "Dovednosti" in sheet.sheet_html(dh_c)
    assert version.news_since(None) == [] and version.news_since("0.1.0")[0][0] == version.VERSION
    assert version.news_since(version.VERSION) == []
    app.add_character(c)
    app.settings["seen_version"] = "0.1.0"
    app.go("start")
    texts = [str(getattr(x, "value", "")) for v in page.views for x in walk(v)]
    assert f"Nová verze {version.VERSION}" in texts and f"Verze {version.VERSION}" in texts
    app.open_character(c["id"])
    drain(page)
    sheet.xp_table_dialog(app, c)
    assert page.dialogs
    page.dialogs.clear()




# ------------------------------------------------------------------------- Družina, Stůl PJ, propojení

def texts_of(page):
    return [str(getattr(x, "value", "")) for v in page.views for x in walk(v)]


def click_screen(app, page, screen, rounds=1):
    """Jako click_everything, ale pro obrazovky bez postavy (Stůl PJ, propojení)."""
    clicked = 0
    for _ in range(rounds):
        for ctrl, attr, h in list(handlers(page.views)):
            h(Ev(ctrl))
            clicked += 1
            while page.dialogs:
                d = page.dialogs[-1]
                acts = [a for a in (getattr(d, "actions", None) or []) if callable(getattr(a, "on_click", None))]
                if not acts:
                    page.dialogs.pop()
                    continue
                n = len(page.dialogs)
                acts[-1].on_click(Ev(acts[-1]))
                if len(page.dialogs) >= n:
                    page.dialogs.pop()
            drain(page)
            if app.screen != screen:
                if screen.startswith("pj_") and app.camp is None:
                    return clicked
                app.go(screen)
    return clicked


# ------------------------------------------------------------------------- úpravy 22. 11.

def test_alignment_dialog_and_table(make_app):
    from app.rules import drd
    from app.ui import character
    import random
    assert drd.ALIGN_TABLE["Kroll"][5] == "ZmZ" and drd.ALIGN_TABLE["Elf"][7] == "N"
    assert all(len(v) == 10 for v in drd.ALIGN_TABLE.values())
    assert drd.roll_alignment("Kroll", random.Random(1))[1] in {a[0] for a in drd.ALIGNMENTS}
    app, page = make_app()
    c = model.create_character("drd", "Luke", "Kroll", "Válečník", [20, 8, 20, 2, 8])
    app.add_character(c)
    app.open_character(c["id"])
    drain(page)
    assert "PŘESVĚDČENÍ" not in texts_of(page)  # přesvědčení je v Deníku → Postava
    app.go("denik", journal_tab="Postava")
    assert "PŘESVĚDČENÍ" in texts_of(page) and "Nezvoleno" in texts_of(page)
    character.alignment_dialog(app, c)
    d = page.dialogs[-1]
    roll = next(x for x in walk(d) if getattr(x, "data", None) == "secondary")
    roll.on_click(Ev(roll))
    t = [str(getattr(x, "value", "")) for x in walk(d)]
    assert any(v.startswith("Padlo ") for v in t)
    d.actions[-1].on_click(Ev(d.actions[-1]))
    drain(page)
    assert c["alignment"] in drd.ALIGN_TABLE["Kroll"]
    assert drd.alignment(c["alignment"])[1] in texts_of(page)


def test_item_description_and_detail(make_app):
    from app.ui import inventory
    app, page = make_app()
    c = model.create_character("drd", "Kira", "Kudůk", "Zloděj", [5, 16, 10, 12, 14])
    app.add_character(c)
    app.open_character(c["id"])
    app.go("batoh")
    inventory.edit_item(app, None)
    d = page.dialogs[-1]
    fields = {x.label: x for x in walk(d) if isinstance(x, ft.TextField)}
    assert "Popis" in fields and "SZ" not in fields
    fields["Název"].value = "Dýka z Beliendu"
    fields["Popis"].value = "Stříbrná čepel s runou."
    dd = next(x for x in walk(d) if isinstance(x, ft.Dropdown))
    dd.value = "Zbraň"
    dd.on_select(Ev(dd))
    assert "SZ" in {x.label for x in walk(d) if isinstance(x, ft.TextField)}
    d.actions[-1].on_click(Ev(d.actions[-1]))
    drain(page)
    it = c["items"][-1]
    assert it["desc"] == "Stříbrná čepel s runou." and it["category"] == "Zbraň"
    assert "Stříbrná čepel s runou." in texts_of(page)
    inventory.item_detail(app, it)
    t = [str(getattr(x, "value", "")) for x in walk(page.dialogs[-1])]
    assert "POPIS" in t and "Stříbrná čepel s runou." in t


def test_dice_shapes_ability_and_manual_pm(make_app):
    from app.ui import dice_shapes
    app, page = make_app()
    c = model.create_character("drd", "Kira", "Kudůk", "Zloděj", [5, 16, 10, 12, 14])
    app.add_character(c)
    app.open_character(c["id"])
    assert dice_shapes.kind_of("k20") == "20" and dice_shapes.kind_of("k%") == "%" and dice_shapes.kind_of("3k6") == "6"
    assert dice_shapes.svg("12", app.look).startswith(b"<svg")
    app.go("kostky", dice_tab="Kostky")
    die = next(x for x in walk(page.views) if getattr(x, "data", None) == "die:k20")
    die.on_click(Ev(die))
    drain(page)
    assert app.ui["dice_last"]["die"] == "20" and app.ui["dice_last"]["free"]
    app.go("kostky", dice_tab="Schopnost")
    rows = [x for x in walk(page.views) if str(getattr(x, "data", "")).startswith("ability:")]
    rows[1].on_click(Ev(rows[1]))
    drain(page)
    assert any(str(getattr(x, "value", "")).startswith("VYBRÁNO") for x in walk(page.views))
    pm = next(x for x in walk(page.views) if isinstance(x, ft.TextField) and x.data == "pm")
    pm.value = "−35"
    pm.on_submit(Ev(pm))
    drain(page)
    assert app.ui["dice_pm"] == -35
    btn = [x for x in walk(page.views) if getattr(x, "data", None) == "primary"][-1]
    assert any("Hodit k%" in str(getattr(y, "value", "")) for y in walk(btn))
    btn.on_click(Ev(btn))
    drain(page)
    assert app.ui["dice_last"]["die"] == "%" and app.ui["dice_last"]["head"]


def test_druzina(make_app):
    from app import sync
    assert sync.normalize_code("k7p 42q") == "K7P-42Q" and sync.normalize_code("K0P-42Q") is None
    assert sync.normalize_code("abc") is None and len(sync.new_code()) == 7
    app, page = make_app()
    c = model.create_character("drd", "Elwin", "Elf", "Hraničář", [10, 14, 11, 13, 12])
    app.add_character(c)
    app.open_character(c["id"])
    drain(page)
    app.go("druzina")
    texts = [str(getattr(x, "value", "")) for v in page.views for x in walk(v)]
    assert "Hraj s družinou" in texts
    try:
        sync.join_campaign(c, "K7P-42Q")
        raise AssertionError("bez serveru se připojit nejde")
    except sync.NotConfigured:
        pass
    camp = sync.create_campaign(c, "Prokletí Černé věže")
    assert camp["role"] == "gm" and camp["system"] == "drd" and sync.can_join(c, "drd") and not sync.can_join(c, "dh")
    model.add_history(c, "Útok", "13")
    assert sync.rolls(c)[0]["value"] == "13" and sync.pending(c) == 1
    camp["share_hp"] = False
    assert sync.snapshot(c)["hp"] is None
    app.go("druzina")
    texts = [str(getattr(x, "value", "")) for v in page.views for x in walk(v)]
    assert "Prokletí Černé věže" in texts and camp["code"] in texts
    assert click_everything(app, page) > 0


def test_spinner_closes_even_with_notification(make_app):
    """Oznámení (SnackBar) během čekání nesmí zavřít místo kolečka."""
    app, page = make_app()
    spinner = ft.AlertDialog(modal=True, content=ft.Text("Čekej…"))
    page.show_dialog(spinner)
    app.toast("PJ tě přijal do kampaně.")
    app.close_dialog()
    assert spinner not in page.dialogs and any(isinstance(d, ft.SnackBar) for d in page.dialogs)


# ------------------------------------------------------------------------- úpravy z DRD_uprava.docx (25. 11.)

def test_uvod_hrac_and_doupe(make_app):
    from app.ui import start as st
    app, page = make_app()
    app.go("uvod")
    t = texts_of(page)
    assert "Hráč" in t and "Pán jeskyně" in t
    tiles = [x for v in page.views for x in walk(v) if str(getattr(x, "data", "")).startswith("uvod:")]
    tiles[0].on_click(Ev(tiles[0]))
    assert app.screen == "start" and "Moje postavy" in texts_of(page)
    assert "Vedu hru" not in texts_of(page)
    app.back()
    assert app.screen == "uvod"
    tiles = [x for v in page.views for x in walk(v) if str(getattr(x, "data", "")).startswith("uvod:")]
    tiles[1].on_click(Ev(tiles[1]))
    assert app.screen == "doupe" and "Moje příběhy" in texts_of(page)


def test_campaign_password_and_table(make_app):
    from app.ui import start as st
    app, page = make_app()
    app.go("doupe")
    st.new_campaign_dialog(app)
    d = page.dialogs[-1]
    fields = [x for x in walk(d) if isinstance(x, ft.TextField)]
    fields[0].value = "Prokletí Černé věže"
    fields[1].value = "drak1234"
    fields[2].value = "drak1234"
    d.actions[-1].on_click(Ev(d.actions[-1]))
    drain(page)
    camp = app.gm[app.gm_order[0]]
    assert app.screen == "pj_kampan" and camp["name"] == "Prokletí Černé věže" and camp["system"] == "drd"
    assert "drak1234" not in str(camp) and st.check_password(camp, "drak1234") and not st.check_password(camp, "x")
    t = texts_of(page)
    # v testech je server nedostupný: kampaň zůstane uložená a nabídne „Získat kód pro hráče“
    assert camp["code"] is None and "Získat kód pro hráče" in t
    assert not any("zamčena" in v.lower() for v in t) and "Žádá o vstup" not in t
    # po novém spuštění se Stůl PJ bez hesla neotevře
    app.gm_unlocked.clear()
    app.go("pj_kampan")
    assert app.screen == "doupe"
    st.open_campaign(app, camp)
    d = page.dialogs[-1]
    pw = [x for x in walk(d) if isinstance(x, ft.TextField)][0]
    pw.value = "spatne"
    d.actions[-1].on_click(Ev(d.actions[-1]))
    drain(page)
    assert app.screen == "doupe"
    st.open_campaign(app, camp)
    d = page.dialogs[-1]
    pw = [x for x in walk(d) if isinstance(x, ft.TextField)][0]
    pw.value = "drak1234"
    d.actions[-1].on_click(Ev(d.actions[-1]))
    drain(page)
    assert app.screen == "pj_kampan"
    for screen in ("pj_kampan", "pj_souboj", "pj_bestiar", "pj_nastroje", "pj_poznamky"):
        app.go(screen)
        assert click_screen(app, page, screen) > 0
    app.open_gm(camp["id"])
    app.back()
    assert app.screen == "doupe" and app.camp is None


def test_postava_levels_custom_skill_and_companion(make_app):
    from app.ui import character
    app, page = make_app()
    c = model.create_character("drd", "Arin", "Člověk", "Hraničář", [12, 15, 13, 14, 11])
    app.add_character(c)
    app.open_character(c["id"])
    drain(page)
    t = texts_of(page)
    assert "Mimosmyslové schopnosti" not in " ".join(t) and "Společník" in t
    assert "Vlastní dovednosti" not in t and "Souboj" not in t
    assert not any(v.endswith(". úroveň") and "Hraničář" in v for v in t)
    assert any(getattr(x, "data", None) == "level-badge" for v in page.views for x in walk(v))
    plus = next(x for v in page.views for x in walk(v) if getattr(x, "data", None) == "plus")
    plus.on_click(Ev(plus))
    d = page.dialogs[-1]
    f = [x for x in walk(d) if isinstance(x, ft.TextField)]
    f[0].value, f[1].value = "Plavání", "45"
    d.actions[-1].on_click(Ev(d.actions[-1]))
    drain(page)
    assert c["abilities"][-1]["name"] == "Plavání" and "Vlastní dovednost" in texts_of(page)
    w = next(x for v in page.views for x in walk(v) if getattr(x, "data", None) == "weapon:0")
    w.on_click(Ev(w))
    assert app.screen == "kostky" and app.ui["dice_tab"] == "Souboj"
    # válečník 1. úrovně nevidí schopnosti vyšších úrovní
    v = model.create_character("drd", "Luke", "Kroll", "Válečník", [20, 8, 20, 2, 8])
    app.add_character(v)
    app.open_character(v["id"])
    drain(page)
    assert "od 2. úrovně" not in texts_of(page)
    _ = character


def test_kostky_souboj_defense(make_app):
    from app.ui import dice
    app, page = make_app()
    c = model.create_character("drd", "Luke", "Kroll", "Válečník", [20, 8, 20, 2, 8])
    c["items"] = [model.item("Kroužková zbroj", "Zbroj", equipped=True, quality=4),
                  model.item("Štít", "Štít", equipped=True, defense=2),
                  model.item("Meč", "Zbraň", equipped=True, attack=5, damage=0, defense=1)]
    app.add_character(c)
    app.open_character(c["id"])
    app.go("kostky", dice_tab="Souboj")
    t = texts_of(page)
    assert "Otevřít souboj se soupeřem" not in t and "Souboj" in t and "Zbraň" not in t
    w = model.weapons(c)[0]
    parts = dice.defense_parts(c, w)
    assert dice.defense_total(c, parts, set()) == model.oc(c, w)
    box = next(x for v in page.views for x in walk(v) if str(getattr(x, "data", "")).startswith("def:stit"))
    box.on_click(Ev(box))
    assert dice.defense_total(c, parts, set(c["def_off"])) == model.oc(c, w) - 1  # štít v DrD vždy +1
    btn = next(x for v in page.views for x in walk(v) if getattr(x, "data", None) == "defend")
    btn.on_click(Ev(btn))
    assert app.ui["dice_last"]["label"] == "Obrana"
    # už se v kole bránil: místo OZ meče (+1) −3
    c["def_off"] = []
    sw = next(x for v in page.views for x in walk(v) if getattr(x, "data", None) == "def-spent")
    sw.value = True
    sw.on_change(Ev(sw))
    parts2 = dice.defense_parts(c, w, spent=True)
    assert app.ui["def_spent"] and dice.defense_total(c, parts2, set()) == model.oc(c, w) - 1 - 3


def test_drd_shield_always_plus_one():
    c = model.create_character("drd", "Kram", "Kroll", "Válečník", [18, 11, 16, 6, 7])
    c["items"] = [model.item("Šupinové brnění", "Zbroj", equipped=True, quality=4),
                  model.item("Velký štít", "Štít", equipped=True, defense=3),
                  model.item("Malý štít", "Štít", equipped=True, defense=1)]
    assert model.oc_sheet(c) == 4 and model.shield_bonus(c) == 1
    assert model.oc(c, {"name": "Meč", "defense": 0}) == 5
    assert model.oc(c, {"name": "Obouruční meč", "defense": 1, "hands": 2}) == 5  # bez štítu


def test_postup_backup_question_and_undo(make_app):
    app, page = make_app()
    c = model.create_character("drd", "Luke", "Kroll", "Válečník", [20, 8, 20, 2, 8])
    app.add_character(c)
    app.open_character(c["id"])
    from app.ui import character
    character.open_postup(app)
    hp0 = app.ui["lvl"]["hp_max"]
    btn = next(x for v in page.views for x in walk(v) if getattr(x, "data", None) == "roll-hp")
    btn.on_click(Ev(btn))
    d = page.dialogs[-1]
    d.actions[0].on_click(Ev(d.actions[0]))  # NE
    drain(page)
    assert app.ui["lvl"]["hp_max"] == hp0
    btn = next(x for v in page.views for x in walk(v) if getattr(x, "data", None) == "roll-hp")
    btn.on_click(Ev(btn))
    d = page.dialogs[-1]
    d.actions[-1].on_click(Ev(d.actions[-1]))  # ANO
    drain(page)
    assert app.ui["lvl"]["hp_max"] > hp0
    back = next(x for v in page.views for x in walk(v) if getattr(x, "data", None) == "undo-roll")
    back.on_click(Ev(back))
    assert app.ui["lvl"]["hp_max"] == hp0


def test_denik_postava_story(make_app):
    from app.ui import journal
    app, page = make_app()
    c = model.create_character("drd", "Luke", "Kroll", "Válečník", [20, 8, 20, 2, 8])
    app.add_character(c)
    app.open_character(c["id"])
    app.go("denik", journal_tab="Postava")
    t = texts_of(page)
    assert "Přesvědčení" in t and "Příběh postavy" in t
    journal.edit_story(app, c)
    d = page.dialogs[-1]
    f = [x for x in walk(d) if isinstance(x, ft.TextField)][0]
    f.value = "Vyrostl v krollím táboře."
    d.actions[-1].on_click(Ev(d.actions[-1]))
    drain(page)
    assert c["story"] == "Vyrostl v krollím táboře." and "Vyrostl v krollím táboře." in texts_of(page)


# ------------------------------------------------------------------------- výsledek seslání kouzla (25. 11.)

def test_spell_effects_counts():
    from app.rules import drd_ucinky as U
    assert U.count("Modré blesky", 7) == 3 and U.count("Modré blesky", 2) == 0
    assert U.count("Zelené blesky", 7) == 2 and U.count("Rudé blesky", 13) == 2
    assert U.summary("Modré blesky", 7) == "7 magů = 3 blesky · zranění 3 × k6"
    assert "zásah 80 %" in U.summary("Zelené blesky", 7)
    assert U.dice_label(U.EFFECTS["Černý blesk"]["dice"]) == "3k6+38"


def _cast(app, page, c, spell, mana, monkeypatch, roll):
    from app.ui import magic
    from app.rules import drd_kouzla
    import app.ui.magic as mg
    monkeypatch.setattr(mg, "d", lambda sides: roll)
    magic.spell_detail(app, c, drd_kouzla.SPELL_BY_NAME[spell], known=True)
    d = page.dialogs[-1]
    d.actions[0].on_click(Ev(d.actions[0]))  # Seslat
    f = page.dialogs[-1]
    tf = [x for x in walk(f) if isinstance(x, ft.TextField)]
    tf[0].value = str(mana)
    f.actions[-1].on_click(Ev(f.actions[-1]))
    drain(page)
    return page.dialogs[-1]


def test_cast_success_damage_and_failure(make_app, monkeypatch):
    app, page = make_app()
    c = model.create_character("drd", "Elwin", "Elf", "Kouzelník", [9, 14, 10, 17, 13])
    c["spells"] = ["Modré blesky", "Hypnóza"]
    c["mana"] = 30
    app.add_character(c)
    app.open_character(c["id"])
    res = _cast(app, page, c, "Modré blesky", 7, monkeypatch, 5)
    assert res.data == "spell-result" and c["mana"] == 23
    t = [getattr(x, "value", "") for x in walk(res)]
    assert "ÚSPĚCH" in t and any("3 blesky × k6" in str(v) for v in t)
    btn = next(x for x in walk(res) if getattr(x, "data", None) == "roll-effect")
    btn.on_click(Ev(btn))
    assert c["history"][0]["label"].startswith("Zranění") and 3 <= int(c["history"][0]["value"]) <= 18
    res = _cast(app, page, c, "Modré blesky", 3, monkeypatch, 99)
    t = [getattr(x, "value", "") for x in walk(res)]
    assert "NEÚSPĚCH" in t and any("padlo 99, potřeba nejvýš" in str(v) for v in t) and c["mana"] == 20
    assert not any(getattr(x, "data", None) == "roll-effect" for x in walk(res))
    res = _cast(app, page, c, "Hypnóza", 10, monkeypatch, 5)
    t = [getattr(x, "value", "") for x in walk(res)]
    assert "Past pro terč" in t


def test_player_has_no_bestiary(make_app):
    from app import core
    app, page = make_app()
    assert "bestiar" not in [n[0] for n in core.NAV] and "pj_bestiar" in [n[0] for n in core.PJ_NAV]
    c = model.create_character("drd", "Luke", "Kroll", "Válečník", [20, 8, 20, 2, 8])
    app.add_character(c)
    app.open_character(c["id"])
    app.go("bestiar")
    assert app.screen == "postava"


def test_password_hash_without_openssl(monkeypatch):
    import hashlib
    from app import vault
    from app.ui import start as st
    salt = bytes(range(16))
    fast = hashlib.pbkdf2_hmac("sha256", b"drak1234", salt, 1000)
    monkeypatch.delattr(hashlib, "pbkdf2_hmac")
    assert vault.pbkdf2(b"drak1234", salt, 1000) == fast
    camp = {"pw": st.hash_password("drak1234")}
    assert st.check_password(camp, "drak1234") and not st.check_password(camp, "drak123")


def test_delete_campaign_ends_it_for_players(make_app):
    """Smazání kampaně PJ bez spojení se serverem kampaň nesmaže – hráčům by zůstala přístupná."""
    from app.ui import pj, start as st
    app, page = make_app()
    camp = st.new_gm_campaign("drd", "Věž", "drak1234")
    camp["sid"], camp["code"] = "camp-x", "K7P-42Q"
    app.add_gm(camp)
    app.run(pj.end_campaign(app, camp))
    drain(page)
    assert camp["id"] in app.gm and any("Kampaň se nepodařilo ukončit" in str(getattr(x, "value", ""))
                                    for d in page.dialogs for x in walk(d))
    local = st.new_gm_campaign("drd", "Jen tady", "drak1234")
    app.add_gm(local)
    app.run(pj.end_campaign(app, local))
    drain(page)
    assert local["id"] not in app.gm and app.screen == "doupe"


def test_cast_below_minimum_is_refused(make_app, monkeypatch):
    app, page = make_app()
    c = model.create_character("drd", "Elwin", "Elf", "Kouzelník", [9, 14, 10, 17, 13])
    c["spells"] = ["Modré blesky"]
    c["mana"] = 30
    app.add_character(c)
    app.open_character(c["id"])
    n = len(c.get("history", []))
    res = _cast(app, page, c, "Modré blesky", 2, monkeypatch, 5)
    assert c["mana"] == 30 and len(c.get("history", [])) == n and getattr(res, "data", None) != "spell-result"


def test_fonts_on_web_and_phone(monkeypatch):
    import importlib, sys as _sys
    import main
    monkeypatch.setattr(_sys, "platform", "emscripten")
    assert set(main.available_fonts()) == set(main.FONT_FILES)


def test_gm_notes_encrypted_with_campaign_password(make_app):
    """Poznámky a mapy PJ jsou v zařízení i v záloze jen šifrované; otevře je jen heslo kampaně."""
    import asyncio as _a
    import json as _j
    from app.ui import backup, start as st
    app, page = make_app()
    camp = st.new_gm_campaign("drd", "Věž", "drak1234")
    app.unlock_gm(camp, "drak1234")
    camp["notes"].append({"id": "n1", "title": "Tajemství", "text": "Krysař je kníže"})
    camp["maps"].append({"id": "m1", "title": "Krypta", "ref": "img-x", "shared": False})
    app.add_gm(camp)
    drain(page)
    raw = _j.dumps(app.store.data)
    assert "Krysař je kníže" not in raw and "Krypta" not in raw and "vault" in raw
    blob = _a.run(backup.build_backup(app))
    assert b"Krysa" not in blob and "Krysař je kníže".encode() not in blob
    # nové spuštění: kampaň z úložiště, zamčená
    stored = app.store.data["gm." + camp["id"]]
    again = _j.loads(_j.dumps(stored))
    assert not again.get("notes") and not app.unlock_gm(dict(again, id="jiná"), "spatne")
    assert app.unlock_gm(again, "drak1234") and again["notes"][0]["text"] == "Krysař je kníže"
    assert again["maps"][0]["title"] == "Krypta"


def _click_text(page, text):
    for x in walk(page.views):
        if getattr(x, "on_click", None) and any(text in str(getattr(y, "value", "") or getattr(y, "content", ""))
                                                 for y in walk(x)):
            x.on_click(Ev(x))
            drain(page)
            return x
    raise AssertionError(f"tlačítko „{text}“ nenalezeno")


def test_faze4_postava_postreh_dvere(make_app):
    from app.rules import drd_pj
    from app import sync
    # pravidla
    assert drd.race_special("Trpaslík")[0] == "Infravidění" and drd.race_special("Elf") is None
    assert drd_pj.door_weapon_bonus("I", "ostré drtivé", 5) == 10 and drd_pj.door_weapon_bonus("II", "ostré bodné", 5) == 1
    assert drd_pj.door_weapon_bonus("III", "ostré bodné", 7) == 0
    assert drd_pj.door_weapon_damage("IV", "ostré bodné", 3) == 6 and drd_pj.door_weapon_damage("III", "tupé drtivé", 3) == 1
    assert drd_pj.weapon_damage_effect("dřevěná", 5) == "útočnost zbraně −2"
    assert drd_pj.weapon_damage_effect("kovová", 12) == "zbraň je zničena"
    assert drd_pj.notice_from_shifts(4) == 15  # příklad z PPZ PJ s. 110
    assert drd_pj.sound_notice(75, sahu=10, doors=1, again=True) == 45
    assert dict(drd_pj.LEAD)["podzemí"] == 4 and drd_pj.lead_needed(22) == 4
    # snížení úrovně: o 1 zk. méně, než je potřeba na ztracenou úroveň
    c = model.create_character("drd", "Ulaj", "Trpaslík", "Válečník", [16, 12, 15, 10, 10])
    c["level"], c["xp"] = 3, 1500
    txt = drd_pj.drain_level(c)
    assert c["level"] == 2 and c["xp"] == drd.xp_for_level("Válečník", 3) - 1 and "3 → 2" in txt
    c["level"] = 1
    assert drd_pj.drain_level(c) is None
    # úprava od PJ
    c2 = model.create_character("drd", "Mág", "Elf", "Kouzelník", [10, 12, 10, 17, 16])
    c2["level"], c2["xp"], c2["mana"] = 3, 5000, 20
    out = sync.apply_adjustment(c2, {"level_drain": 1, "reason": "dotyk upíra"})
    assert c2["level"] == 2 and c2["mana"] == 20 and "Úroveň 3 → 2" in out
    assert c2["mana_max"] == drd.class_mana("Kouzelník", 2, c2["attrs"])
    # deník pro PJ nese pohyblivost
    assert sync.sheet(c2)["move"] == drd.movement("Elf", c2["attrs"], model.load_ratio(c2))

    # karta postavy: rasová schopnost a přesvědčení
    app, page = make_app()
    c = _drd_char(app, page, "Válečník", attrs=(16, 12, 15, 10, 10), race="Trpaslík")
    c["alignment"] = "ZkD"
    app.go("postava")
    texts = " ".join(str(getattr(x, "value", "")) for v in page.views for x in walk(v))
    assert "Infravidění" in texts and "PPZ s. 23" in texts and "přesvědčení zákonné dobro" in texts
    # Kostky → Postřeh
    app.go("kostky", dice_tab="Postřeh")
    obj, mech = drd.perception("Trpaslík", c["attrs"])
    _click_text(page, f"Hledat · k% · {obj} %")
    assert app.ui["dice_last"]["label"] == "Hledání · objekty" and app.ui["dice_last"]["die"] == "%"
    app.go("kostky", per_mode="Hledání", per_what="Mechanismy", per_notice=-10, per_known=True)
    _click_text(page, f"Hledat · k% · {mech - 10 + 50} %")
    app.go("kostky", per_mode="Naslouchání", per_sound=75, per_again=True)
    _click_text(page, f"Naslouchat · k% · {min(99, 85 + c['attrs'][3])} %")
    assert app.ui["dice_last"]["label"] == "Naslouchání"
    # dveře s mečem: bonus síla + zbraň
    c["items"].append(model.item("Široký meč", "Zbraň", equipped=True, attack=5, damage=0, defense=0))
    app.go("kostky", per_mode="Dveře", per_door="I", per_danger=30, per_weapon="Široký meč", per_kind="ostré drtivé")
    texts = " ".join(str(getattr(x, "value", "")) for v in page.views for x in walk(v))
    assert "+10 zbraň (5 SZ)" in texts
    _click_text(page, "Vyrazit dveře")
    last = app.ui["dice_last"]
    assert last["label"] == "Dveře · dřevěné" and "dveře vydržely" in last["detail"]


def test_faze4_pj_ztrata_urovne_a_pomucky(make_app):
    from app.ui import pj
    from app.rules import drd_pj
    camp = {"id": "k1", "system": "drd", "name": "Doupě", "members": [
        {"user_id": "u1", "role": "player", "snapshot": {"name": "Ulaj", "level": 3}},
        {"user_id": "u2", "role": "player", "snapshot": {"name": "Kira", "level": 2}}],
        "sheets": {"u1": {"name": "Ulaj", "race": "Trpaslík", "cls": "Válečník", "level": 3, "xp": 1500, "move": 9,
                          "alignment": "N", "attrs": [16, 12, 15, 10, 10]},
                   "u2": {"name": "Kira", "race": "Hobit", "level": 2, "move": 12}}}
    assert pj.slowest(camp) == (9, "Ulaj")
    assert pj.slowest({**camp, "system": "dh"}) is None
    assert set(drd_pj.RACE_SPECIAL_GM) == set(drd.RACE_SPECIAL)
    app, page = make_app()
    m = camp["members"][0]
    pj.edit_player(app, camp, m)
    texts = " ".join(str(getattr(x, "value", "")) for x in walk(page.dialogs[-1]))
    assert "Ztráta úrovně" in texts
    pj.perception_help(app, camp)
    texts = " ".join(str(getattr(x, "value", "")) for x in walk(page.dialogs[-1]))
    assert "Kamenné: nebezpečnost 15–18" in texts and "PPZ PJ s. 110" in texts
    pj.show_sheet(app, camp, m)
    drain(page)
    texts = " ".join(str(getattr(x, "value", "")) for x in walk(page.dialogs[-1]))
    assert "Přesvědčení: Neutrální · pohyblivost 9" in texts and "Infravidění" in texts


def test_sirka_jako_telefon(make_app):
    from app import core
    assert core.phone_width(916) == 412 and core.phone_width(None) == 412
    assert core.phone_width(400) == 360 and core.phone_width(2000) == 480
    app, page = make_app()
    page.platform = ft.PagePlatform.WINDOWS
    page.height = 1000
    assert not app.is_phone() and app.frame_width() == 450
    page.platform = ft.PagePlatform.ANDROID
    assert app.is_phone() and app.frame_width() == core.MAX_WIDTH
    # dlouhý nadpis s více ikonami nemá ozdobné linky
    c = model.create_character("drd", "Gjhj", "Trpaslík", "Alchymista", [10, 12, 14, 12, 12])
    app.add_character(c)
    app.open_character(c["id"])
    hp = [x for x in walk(page.views) if getattr(x, "value", None) == "vyřazení při 1"]
    assert hp, "doplněk životů má být pod ukazatelem"


def test_jidlo_na_den():
    from app.rules import drd_vybava
    from app.ui import catalog
    food = {n: (mn, p) for n, mn, p, _note, _g in drd_vybava.GEAR}
    assert "Jídlo na týden – skromné" not in food
    assert food["Jídlo na den – skromné"] == (21, "3 st 3 md") and catalog.price_md("3 st 3 md") == 33
    assert food["Jídlo na den – dobré"] == (29, "7 st 9 md")
    assert round(230 / 7) == 33 and round(550 / 7) == 79  # týdenní cena z PPZ s. 101 ÷ 7


def test_bestiar_pj_balicek(make_app):
    import random
    from app.rules import drd_bestiar as rb
    from app.ui import pj
    # převody z bestiáře (příklady ve tvaru příručky PJ)
    assert rb.attack("(+3+5/+1) = 8/+1 pařáty + (+2+4/+1) = 6/+1 tlama") == (8, 1)
    assert rb.attack("(+7+5/+2, 5/+2) = 12/+2 + 12/+2 pařáty; (+7+9/+2) = 16/+2 tlama") == (12, 2)
    assert rb.attack("+1 + síla zbraně") == (1, 0) and rb.attack("(−1+3) = 2 kusadla") == (2, 0)
    assert rb.defense("(+3+4) = 7") == 7 and rb.defense("(−2+3) = 1") == 1 and rb.defense("4 tlama, 6 větve") == 4
    assert rb.xp_value("1 800") == 1800 and rb.xp_value("40") == 40
    rng = random.Random(1)
    assert all(3 <= rb.roll_hp("2+2", rng) <= 18 for _ in range(50))
    assert all(1 <= rb.roll_hp("½ (1–4 životy)", rng) <= 4 for _ in range(20))
    assert rb.size_matches("A–B", "B") and rb.size_matches("B až C", "C") and not rb.size_matches("C", "B")
    # balíček (stejný tvar jako soukromý soubor PJ, tady vymyšlená nestvůra)
    app, page = make_app()
    app.pj_content = {"bestiar": {"drd": [
        {"id": "t1", "name": "Zkušební skřet", "book": "PPZ", "src": "PPZ PJ 999", "group": "Test", "zvt": "1+1",
         "uc": "(−1+4/+1) = 3/+1 tesák", "oc": "(+1+2) = 3", "size": "A", "xp": "10", "zran": "humanoid", "note": "Jen test."},
        {"id": "t2", "name": "Zkušební drak", "book": "PPP", "src": "PPP PJ 999", "zvt": "20",
         "uc": "(+11+5/+2) = 16/+2 pařáty", "oc": "(+3+13) = 16", "size": "E", "xp": "12 500"}]},
        "legenda": {"typy": {"humanoid": "A, B, C"}}}
    from app.ui import start as st
    app.go("doupe")
    st.new_campaign_dialog(app)
    d = page.dialogs[-1]
    fields = [x for x in walk(d) if isinstance(x, ft.TextField)]
    fields[0].value, fields[1].value, fields[2].value = "Doupě", "drak1234", "drak1234"
    d.actions[-1].on_click(Ev(d.actions[-1]))
    drain(page)
    camp = app.camp
    app.go("pj_bestiar", pjb_book="PPP", pjb_size="Vše")
    rows = [x for x in walk(page.views) if str(getattr(x, "data", "")).startswith("beast:")]
    assert [r.data for r in rows] == ["beast:Zkušební drak"]
    app.go("pj_bestiar", pjb_book="Vše", pjb_size="A")
    rows = [x for x in walk(page.views) if str(getattr(x, "data", "")).startswith("beast:")]
    assert [r.data for r in rows] == ["beast:Zkušební skřet"]
    rows[0].on_click(Ev(rows[0]))
    dlg = page.dialogs[-1]
    texts = " ".join(str(getattr(x, "value", "")) for x in walk(dlg))
    assert "PPZ PJ 999" in texts and "humanoid: A, B, C" in texts
    fight = next(a for a in dlg.actions if getattr(a, "content", None) is not None and "Do souboje" in str(
        getattr(a.content, "value", a.content)))
    fight.on_click(Ev(fight))
    drain(page)
    mon = next(x for x in camp["combat"]["order"] if x["kind"] == "monster")
    assert (mon["uc"], mon["dmg"], mon["oc"], mon["xp"]) == (3, 1, 3, 10) and 2 <= mon["hp"] <= 9
    # upravit kopii → Moje nestvůry
    own = pj._to_own(camp, app.pj_content["bestiar"]["drd"][1])
    assert own["uc"] == 16 and own["dmg"] == 2 and own["oc"] == 16 and own["xp"] == 12500 and own["_new"]


def test_faze3_souboj_pj(make_app):
    import random
    from app.rules import drd_souboj as so
    from app.ui import pj
    from app.ui import start as st
    # pravidla
    assert so.attacks("(+7+5/+2, 5/+2) = 12/+2 + 12/+2 pařáty; (+7+9/+2) = 16/+2 tlama") == \
        [("pařáty", 12, 2), ("pařáty", 12, 2), ("tlama", 16, 2)]
    assert so.attacks("(+2+2/+1) = 4/+1 drápy + (+2+2/+1) = 4/+1 tlama") == [("drápy", 4, 1), ("tlama", 4, 1)]
    assert so.attacks("(+4+5) = 9; (+4+5/+6) = 9/+6 s rozběhem") == [("útok", 9, 0)]
    assert so.attacks("(+4+3) = 7 ruce (2× za kolo); +4 + síla zbraně") == [("ruce", 7, 0)] * 2
    assert so.multi_ini_bonus(3) == 12 and so.multi_ini_bonus(1) == 0  # +6 za každý útok nad jeden (PPZ PJ 109)
    assert so.water_penalty(25) == -4 and so.water_penalty(25, light=True) == -3 and so.water_penalty(5, night=True) == -7
    assert so.water_penalty(5, storm=True) == -3 and so.water_penalty(0) == 0
    assert so.brawl_split(5, defended=False) == (2, 3) and so.brawl_split(3, defended=False) == (3, 0)
    assert so.escape(22, "podzemí") == (4, 4, True) and so.escape(22, "cesta")[2] is False
    assert so.hexes("C") == "3 (1 × 3)"
    # shoda iniciativy: obratnější dřív
    a = {"ini": 4, "attrs": [10, 15, 10, 10, 10], "hp": 5, "hpm": 5}
    b = {"ini": 4, "attrs": [10, 12, 10, 10, 10], "hp": 5, "hpm": 5}
    assert sorted([b, a], key=so.order_key)[0] is a
    # Stůl PJ
    app, page = make_app()
    app.go("doupe")
    st.new_campaign_dialog(app)
    d = page.dialogs[-1]
    f = [x for x in walk(d) if isinstance(x, ft.TextField)]
    f[0].value, f[1].value, f[2].value = "Souboj", "drak1234", "drak1234"
    d.actions[-1].on_click(Ev(d.actions[-1]))
    drain(page)
    camp = app.camp
    camp["members"] = [{"user_id": "u1", "role": "player", "snapshot": {"name": "Ulaj"}}]
    camp["sheets"] = {"u1": {"name": "Ulaj", "hp": 20, "hp_max": 20, "oc": 5, "attrs": [12, 14, 12, 10, 10]}}
    pj.start_combat(app, camp)
    drak = {"name": "Drak", "zvt": "12", "uc": "(+7+5/+2, 5/+2) = 12/+2 + 12/+2 pařáty; (+7+9/+2) = 16/+2 tlama",
            "oc": "(+3+9) = 12", "size": "E", "xp": "3000", "pohyb": "8/drak"}
    pj.add_monster(app, camp, drak)
    pj.add_monster(app, camp, drak)
    c = camp["combat"]
    m1, m2 = [x for x in c["order"] if x["kind"] == "monster"]
    assert m1["ini"] == m2["ini"] and m1["ini_bonus"] == 12 and len(m1["atk"]) == 3  # stejné nestvůry hází jednou
    assert c["order"][0]["kind"] == "monster"  # +12 k iniciativě je vždy předběhne
    # překvapení: nestvůry v 1. kole nejednají
    pj._conditions(app, camp)
    c["surprise"] = "Nestvůry"
    c["turn"] = 0
    app.go("pj_souboj")
    assert pj._surprised(camp, c["order"][0])
    nxt = next(x for x in walk(page.views) if any("Další na tahu" in str(getattr(y, "value", "")) for y in walk(x))
               and getattr(x, "on_click", None))
    nxt.on_click(Ev(nxt))
    drain(page)
    assert c["order"][c["turn"]]["kind"] == "player"
    nxt = next(x for x in walk(page.views) if any("Další na tahu" in str(getattr(y, "value", "")) for y in walk(x))
               and getattr(x, "on_click", None))
    nxt.on_click(Ev(nxt))
    drain(page)
    assert c["round"] == 2 and c["order"][c["turn"]]["kind"] == "monster"
    # útoky drak: pařáty, pařáty, tlama; voda 25 sáhů = −4 hráči k obraně, drak (suchozemec) −4 k útoku
    c["water"] = 25
    tgt = next(x for x in c["order"] if x["kind"] == "player")
    random.seed(3)
    mon = c["order"][c["turn"]]
    pj.attack(app, camp, mon, tgt, hidden=True, idx=0)
    texts = " ".join(str(getattr(x, "value", "")) for x in walk(page.dialogs[-1]))
    assert "Pařáty: ÚČ 12" in texts and "−4 voda" in texts and "OČ 5 −4 voda = 1" in texts
    assert mon["used"] == 1 and mon["used_round"] == 2
    app.close_dialog()
    pj.escape_dialog(app, camp)
    pj.combat_rules(app)
    texts = " ".join(str(getattr(x, "value", "")) for x in walk(page.dialogs[-1]))
    assert "PPP PJ s. 130" in texts and "+6 za každý útok" in texts


def test_faze5_povolani(make_app):
    from app.rules import drd_povolani as pv
    from app.ui import start as st
    # příklady z příruček
    assert pv.estimate_chance(5, 0, 1, untrained=True) == 10   # Ulaj, 1 kolo, nepřirozený výcvik (PPZ PJ 102)
    assert pv.estimate_chance(5, 0, 1) == 20                   # ÚČ psa
    assert pv.estimate_chance(5, 0, 3, untrained=True) == 15   # skřet potřetí
    assert pv.estimate_chance(5, 1, 3, untrained=True) == 20   # po dalších dvou kolech
    assert pv.estimate_chance(8, 0, 1, direct=True) == 28 and pv.estimate_chance(8, 0, 1, direct=False) == 23
    assert pv.estimate_result(12, 15) == ("přesně", 0) and pv.estimate_result(50, 20) == ("níž", 30)
    assert pv.estimate_result(41, 20)[0] == "výš" and pv.estimate_result(5, 0)[0] == "neví"
    assert pv.animal_chance(9, 0, 0) == 46 and pv.animal_chance(9, 0, 3) == 55  # druid Chrastavec (PPP PJ 114)
    assert pv.contact_after(100, 3, ["zbroj"]) == 91 and pv.contact_after(50, 5, [], in_forest=True) == 55
    assert pv.distil_chance(87, "laboratoř") == 92 and pv.distil_chance(95, "vlastní laboratoř") == 99
    assert pv.distil_chance(90, mags=600) == 80 and pv.distil_chance(90, mags=1000) == 40
    assert pv.staff_damage_chance(500, 1) == 51
    assert pv.bomb_estimate_chance(74, 12, days_before=4) == 66  # pyrofor Grom (PPP PJ 117)
    assert pv.overdose_danger(3) is None and pv.overdose_danger(4) == 5 and pv.overdose_danger(6) == 9
    assert [d for _u, d in pv.poison_schedule(14, 6, 18)] == [3, 2, 2, 3, 2, 2] and sum(
        d for _u, d in pv.poison_schedule(14, 6)) == 14
    assert pv.indefinite_spell(9, 28, 5) == (False, 3)         # Nefel, Montyho čardáš (PPZ PJ 106)
    assert pv.indefinite_spell(30, 28, 1) == (False, 0) and pv.indefinite_spell(5, 50, 5) == (True, 5)
    assert pv.casting_ini_bonus("Kouzelník", 11) == 3 and pv.casting_ini_bonus("Hraničář", 13, "Druid") == 3
    assert pv.scroll_danger(False) == 6 and pv.scroll_danger(True) == 1
    assert pv.lock_key_penalty(9) == -30 and pv.lock_key_penalty(4) == 0
    assert pv.treasure_estimate(57, 32, 15) == ("níž", 3, 20)  # lupič Trn (PPP PJ 120)
    assert pv.treasure_estimate(57, 33, 15)[0] == "výš" and pv.treasure_estimate(57, 10, 15)[0] == "přesně"
    # obrazovka
    app, page = make_app()
    app.go("doupe")
    st.new_campaign_dialog(app)
    d = page.dialogs[-1]
    f = [x for x in walk(d) if isinstance(x, ft.TextField)]
    f[0].value, f[1].value, f[2].value = "Povolání", "drak1234", "drak1234"
    d.actions[-1].on_click(Ev(d.actions[-1]))
    drain(page)
    app.go("pj_nastroje")
    tile = next(x for x in walk(page.views) if getattr(x, "on_click", None)
                and any(str(getattr(y, "value", "")) == "Povolání" for y in walk(x)))
    tile.on_click(Ev(tile))
    drain(page)
    assert app.screen == "pj_povolani"
    for tab in ("Válečník", "Hraničář", "Alchymista", "Kouzelník", "Magie", "Zloděj"):
        app.go("pj_povolani", pv_tab=tab)
        assert len(list(walk(page.views))) > 20
    app.go("pj_povolani", pv_tab="Válečník", pv_lvl=5, pv_untr=True)
    btn = next(x for x in walk(page.views) if getattr(x, "on_click", None)
               and any("šance 10 %" in str(getattr(y, "value", "")) for y in walk(x)))
    btn.on_click(Ev(btn))
    drain(page)
    assert app.ui["pv_est"]["text"].startswith("Padlo")
    app.back()
    assert app.screen == "pj_nastroje"


def test_faze7_experti(make_app):
    from app.rules import drd_experti as ex
    from app.ui import start as st
    assert ex.expert_estimate(16, "prohlížení", 0) == 16 and ex.expert_estimate(16, "přímý boj", 4) == 71
    assert ex.expert_estimate(20, "přímý boj", 0, params=3) == 32
    assert ex.expert_estimate(16, "přímý boj", 0, fencer=True) == 46
    assert ex.expert_estimate(21, "přímý boj", 0, fencer=True, untrained=True) == 41
    assert ex.expert_estimate(22, "přímý boj", 0, fencer=True, untrained=True) == 52
    assert ex.expert_estimate(24, "přímý boj", 0, humanoid=False, dumb_big=True, untrained=True) == 47
    assert ex.druid_move_bonus(12) == 1 and ex.druid_move_bonus(18) == 2 and ex.druid_move_bonus(25) == 3
    assert ex.druid_move_bonus(8) == 0
    assert ex.forest_cast("Temnota", "III") is None and ex.forest_cast("Láska lesa", "V") == 99
    assert ex.forest_cast("Láska lesa", "IV", via_druid=True, druid_level=20) == 40
    assert ex.forest_block("Orientace", "V", 16) == 104 and ex.forest_block("Láska lesa", "III", 30) == 100
    assert ex.forest_hate_danger(1) == 7 and ex.wither_danger(250) == 9
    assert ex.fire_start("dřevo", "puma") == 75 and ex.fire_start("dřevo", "puma", ordinary_bomb=True) == 18
    assert ex.fire_start("kámen", "zia", zia_stage=3) == 60 and ex.fire_spread("dřevo", 3) == 70
    assert ex.staff_crack_chance(16, 16) == 0 and ex.staff_crack_chance(16, 20) == 10 and ex.staff_crack_chance(16, 40) == 20
    assert ex.new_spell_mags(6.5, 32, 48) == (3.25, 5.85)  # příklad z PPE PJ s. 126: 4–9 životů, rozdíl 16
    assert ex.recognize_chance(9) == 46 and ex.recognize_chance(9, spell_known=False) == 23
    assert ex.recognize_chance(20, only_watched=True) == 24
    assert ex.city_fix(-500) == 0 and ex.city_fix(-150) == -1 and ex.city_fix(250) == 1 and ex.city_fix(400) == 2
    assert ex.convert(1, "mag", "zl") == 8 and ex.convert(1, "zl", "mag") == 0.125 and ex.convert(3, "čet", "zl") == 6
    assert dict(ex.CHRYSOPRASE)["Nenápadnost"] == 5
    app, page = make_app()
    app.go("doupe")
    st.new_campaign_dialog(app)
    d = page.dialogs[-1]
    f = [x for x in walk(d) if isinstance(x, ft.TextField)]
    f[0].value, f[1].value, f[2].value = "Experti", "drak1234", "drak1234"
    d.actions[-1].on_click(Ev(d.actions[-1]))
    drain(page)
    app.go("pj_nastroje")
    tile = next(x for x in walk(page.views) if getattr(x, "on_click", None)
                and any(str(getattr(y, "value", "")) == "Experti" for y in walk(x)))
    tile.on_click(Ev(tile))
    drain(page)
    assert app.screen == "pj_experti"
    from app.ui import pj_experti
    for tab in pj_experti.TABS:
        app.go("pj_experti", ex_tab=tab)
        assert len(list(walk(page.views))) > 15
    app.go("pj_experti", ex_tab="Převody", ex_cfrom="mag", ex_cval=10)
    texts = " ".join(str(getattr(x, "value", "")) for x in walk(page.views))
    assert "80" in texts and "PPE PJ s. 130" in texts


def test_faze8_nastroje_pj(make_app):
    import random
    from app import sync
    from app.rules import drd_nastroje as nt
    from app.ui import pj
    from app.ui import start as st
    assert nt.xp_skill(10, 3) == 30 and nt.xp_skill(10, lucky_fail=True) == 20 and nt.xp_skill(10, big_step=True) == 50
    assert nt.xp_monster(40, 3) == 120 and nt.xp_split(1000, 3) == (333, 1)
    assert nt.fmt_time(8 * 60) == "1. den, 08:00" and nt.fmt_time(1440 + 90) == "2. den, 01:30"
    assert nt.fmt_left(0.5) == "3 kol" and nt.fmt_left(25) == "2 směn 5 min"
    rng = random.Random(4)
    t = nt.trap_generate(rng, "těžká")
    assert 10 <= t["danger"] <= 12 and t["attr"] in nt.ATTRS
    k10, total, ok = nt.trap_roll(16, 5, random.Random(1))
    assert total == k10 + 2 and ok == (total >= 5)
    tr = nt.treasure_generate(500, random.Random(2), magic=True)
    assert 450 <= nt.treasure_total(tr) <= 505 and "cursed" in tr["magic"]
    assert dict(((s, c), v) for s, c, v in nt.GEMS)[("diamant", "šedý")] == 33
    # úprava vlastností a peněz od PJ
    c = model.create_character("drd", "Ulaj", "Trpaslík", "Válečník", [16, 12, 15, 10, 10])
    out = sync.apply_adjustment(c, {"attrs": [1, 0, -2, 0, 0], "money": {"zl": 12, "st": 3}, "reason": "kletba"})
    assert c["attrs"] == [17, 12, 13, 10, 10] and c["money"]["zl"] == 85 + 12 and c["money"]["st"] == 3
    assert "Síl 16 → 17" in out and "Peníze +12 zl +3 st" in out
    # obrazovky
    app, page = make_app()
    app.go("doupe")
    st.new_campaign_dialog(app)
    d = page.dialogs[-1]
    f = [x for x in walk(d) if isinstance(x, ft.TextField)]
    f[0].value, f[1].value, f[2].value = "Nástroje", "drak1234", "drak1234"
    d.actions[-1].on_click(Ev(d.actions[-1]))
    drain(page)
    camp = app.camp
    camp["members"] = [{"user_id": "u1", "role": "player", "snapshot": {"name": "Ulaj"}}]
    camp["sheets"] = {"u1": {"name": "Ulaj", "attrs": [16, 12, 15, 10, 10], "hp": 20, "hp_max": 20}}
    for name, screen in (("Čas a směny", "pj_cas"), ("Pasti", "pj_pasti"), ("Poklady", "pj_poklady")):
        app.go("pj_nastroje")
        tile = next(x for x in walk(page.views) if getattr(x, "on_click", None)
                    and any(str(getattr(y, "value", "")) == name for y in walk(x)))
        tile.on_click(Ev(tile))
        drain(page)
        assert app.screen == screen
    # čas: přidat účinek a posunout
    app.go("pj_cas")
    camp["clock"]["effects"].append({"id": "e1", "name": "Neviditelnost", "who": "Ulaj", "end": camp["clock"]["min"] + 10})
    btn = next(x for x in walk(page.views) if getattr(x, "on_click", None)
               and any(str(getattr(y, "value", "")) == "+1 hodina" for y in walk(x)))
    btn.on_click(Ev(btn))
    drain(page)
    assert camp["clock"]["min"] == 8 * 60 + 60
    # past: hod hráče
    app.go("pj_pasti", trap={"name": "Šipka", "attr": "Obr", "effect": "1–6", "note": "", "level": "střední",
                             "danger": 7})
    hod = next(x for x in walk(page.views) if getattr(x, "on_click", None)
               and any(str(getattr(y, "value", "")) == "Hodit" for y in walk(x)))
    hod.on_click(Ev(hod))
    drain(page)
    assert "Ulaj" in app.ui["trap_res"] and app.ui["trap_res"]["Ulaj"].startswith("k10")
    # poklad: vytvořit a předat
    app.go("pj_poklady", tr_value=300)
    gen = next(x for x in walk(page.views) if getattr(x, "on_click", None)
               and any(str(getattr(y, "value", "")) == "Vytvořit poklad" for y in walk(x)))
    gen.on_click(Ev(gen))
    drain(page)
    assert app.ui["treasure"]["coins"]["zl"] >= 0
    give = next(x for x in walk(page.views) if getattr(x, "on_click", None)
                and any(str(getattr(y, "value", "")) == "Předat" for y in walk(x)))
    give.on_click(Ev(give))
    drain(page)
    assert app.ui["tr_sent"] == "Ulaj"
    assert any(o.get("op") == "adjust" and "money" in o.get("payload", {}) for o in camp.get("outbox", []))
    # úprava vlastností v dialogu hráče
    pj.edit_player(app, camp, camp["members"][0])
    dlg = page.dialogs[-1]
    plus = next(x for x in walk(dlg) if getattr(x, "tooltip", None) == "SIL +1")
    plus.on_click(Ev(plus))
    save = dlg.actions[-1]
    save.on_click(Ev(save))
    drain(page)
    assert camp["sheets"]["u1"]["attrs"][0] == 17


def test_dh_dovednosti_pevne_a_vyber(make_app):
    from app.rules import dh, drd_vybava
    torch = next(g for g in drd_vybava.GEAR if g[0].startswith("Pochod"))
    assert torch[0] == "Pochodeň" and torch[1] == 10 and torch[2] == "1 md"
    c = model.create_character("dh", "Rel", "Elf", "Hraničář", [10, 14, 12, 12, 10])
    assert [(s["name"], s["level"]) for s in c["skills"] if s["kind"] == "Blízká"] == [
        ("Přežití v přírodě", 3), ("První pomoc", 3), ("Znalost přírody", 3)]
    assert {s["name"] for s in c["skills"] if s["kind"] == "Profesní"} >= {"Lov", "Stopování"}
    assert c["skill_points"] == 3
    assert model.create_character("dh", "Ota", "Člověk", "Válečník", [12, 12, 12, 10, 10])["skill_points"] == 5
    assert dh.recommended_skills("Hraničář") == ["Jízda na zvířeti", "Plavání", "Zpracování zvěře"]
    app, page = make_app()
    app.add_character(c)
    app.open_character(c["id"])
    app.go("dovednosti")
    rows = [x for x in walk(page.views) if getattr(x, "on_click", None)
            and any(str(getattr(y, "value", "")) == "Plavání" for y in walk(x))]
    rows[0].on_click(Ev(rows[0]))
    drain(page)
    assert c["skill_points"] == 2 and any(s["name"] == "Plavání" and s["level"] == 1 for s in c["skills"])


def test_dh_spolecnici(make_app):
    from app.rules import dh
    from app.ui import companions as cu
    t = dh.companion_template("přítel", "Krysa", 3)
    assert t["hp"] == 11 and t["mana"] == 8 and t["spells"] == 5
    assert dh.companion_growth("zvíře", 2, 8) == {"hp": 18, "points": 2, "perc": 2}
    app, page = make_app()
    c = model.create_character("dh", "Rel", "Elf", "Hraničář", [10, 14, 12, 12, 10])
    app.add_character(c)
    app.open_character(c["id"])
    app.go("postava")
    link = next(x for x in walk(page.views) if getattr(x, "on_click", None)
                and any(str(getattr(y, "value", "")) == "Společník" for y in walk(x)))
    link.on_click(Ev(link))
    dlg = page.dialogs[-1]
    vlk = next(x for x in walk(dlg) if getattr(x, "on_click", None)
               and any(str(getattr(y, "value", "")) == "Vlk" for y in walk(x)))
    vlk.on_click(Ev(vlk))
    drain(page)
    comp = c["companions"][0]
    assert comp["name"] == "Vlk" and comp["dh"]["hp"] == 15
    c["level"] = 4
    v = cu.dh_values(c, comp)
    assert v["hp_max"] == 24 and v["points"] == 1
    # jiné zvíře – plně editovatelné
    cu.dh_add(app, c, "zvíře", None)
    form = page.dialogs[-1]
    tf = {getattr(x, "label", None): x for x in walk(form) if isinstance(x, ft.TextField)}
    tf["Druh zvířete"].value = "Medvěd"
    tf["Životy (max. při získání)"].value = "30"
    tf["Útočné číslo"].value = "(3+4/+2) = 7/+2 drápy"
    form.actions[-1].on_click(Ev(form.actions[-1]))
    drain(page)
    bear = c["companions"][1]
    assert bear["name"] == "Medvěd" and bear["dh"]["hp"] == 30 and bear["dh"]["uc"].startswith("(3+4")
    app.go("postava")
    texts = " ".join(str(getattr(x, "value", "")) for x in walk(page.views))
    assert "Medvěd" in texts and "7/+2 drápy" in texts or "7/+2" in texts


@pytest.mark.parametrize("cls", ["Válečník", "Hraničář", "Alchymista", "Kouzelník", "Zloděj", "Klerik"])
def test_dh_povolani_obrazovky(make_app, cls):
    """DH: schopnosti povolání, kouzla/prosby, alchymie, průzkum – všechno se postaví a odklikne."""
    from app.rules import dh_povolani as pov
    from app.ui import dh_ui
    app, page = make_app()
    c = model.create_character("dh", "Hrdina", "Člověk", cls, [12, 14, 12, 14, 14])
    c["level"] = 7
    app.add_character(c)
    app.open_character(c["id"])
    drain(page)
    # profesní dovednosti povolání se doplní na 3. stupni
    app.go("postava")
    for name, _a in pov.PROF_SKILLS.get(cls, []):
        assert any(s["name"] == name and s["level"] == 3 for s in c["skills"]), name
    # zvol schopnosti pro specializaci
    spec = next(s for s in pov.specs_for(cls, []))
    c["dh_abilities"] = list(spec["reqs"])
    dh_ui.ensure_prof(c)
    assert pov.specs_for(cls, c["dh_abilities"])[[s["name"] for s in pov.specs_for(cls, [])].index(spec["name"])]["ok"]
    screens = ["postava", "dh_povolani", "kostky"]
    if cls in ("Kouzelník", "Hraničář", "Klerik"):
        screens.append("dh_kouzla")
    if cls == "Alchymista":
        screens.append("dh_alchymie")
    for s in screens:
        app.active = c["id"]
        app.go(s)
        assert page.views, s
        assert click_everything(app, page, rounds=1) > 0, s
    for tab in ("Souboj", "Nehody a únava"):
        app.go("kostky", dice_tab=tab)
        assert click_everything(app, page, rounds=1) > 0, tab


def test_dh_mechaniky_pravidla():
    from app.rules import dh_kouzla as kz, dh_mechaniky as m, dh_povolani as pov
    assert [m.fall_dice(h) for h in (2, 3, 4, 5, 8, 10, 16)] == [0, 1, 1, 3, 6, 10, 28]
    assert m.fall_dice(6, planned=True) == 1
    assert m.crit_dice(1) == 0 and m.crit_dice(3) == 2 and m.crit_dice(3, 2) == 0
    assert m.bleed_tick(5, 7) == 7 and m.bleed_tick(0, 7) == 2
    assert m.situation_mods({"zaloha", "kryt_pul"}, 5)[:2] == (5, 0)
    assert m.travel_speed("Na koni – cval", "Hory") is None and m.travel_speed("Pěšky – běžně", "Bažiny") == 1.5
    assert m.fatigue_cost(1, True, hungry=True, heavy_armor=True, load_multiple=1) == 10
    assert pov.trick_limit(1) == 2 and pov.picks_allowed(1) == 0
    assert len(pov.SPECS) == 18 and all(c in pov.A for c in ("Zloděj", "Klerik"))
    assert kz.mana_number("3 + úroveň cíle") == 3 and kz.mana_number("X") is None
    assert {s["cls"] for s in kz.S} == {"Kouzelník", "Hraničář", "Klerik"}
    # každé kouzlo z oborových schopností je v seznamu kouzel
    names = {s["name"] for s in kz.S}
    for school, spells in pov.MAGIC_SCHOOLS.items():
        for n in spells:
            assert n in names, (school, n)


def test_dh_souboj_trik_a_krvaceni(make_app):
    from app.ui import dh_ui
    app, page = make_app()
    c = model.create_character("dh", "Baldur", "Trpaslík", "Válečník", [18, 12, 16, 8, 8])
    c["dh_tricks"] = ["Zuřivý útok"]
    c["mana"] = 5
    app.add_character(c)
    app.open_character(c["id"])
    app.go("kostky", dice_tab="Souboj", dh_trick="Zuřivý útok", dh_sit=["zaloha"])
    uc, oc, dmg, names, t = dh_ui.combat_state(app, c)
    assert uc == 8 and t["name"] == "Zuřivý útok"
    btn = next(x for x in walk(page.views) if getattr(x, "on_click", None)
               and any(str(getattr(y, "value", "")).startswith("Hodit útok") for y in walk(x)))
    btn.on_click(Ev(btn))
    drain(page)
    assert c["mana"] == 3 and "Zuřivý útok" in app.ui["dice_last"]["detail"]
    c["bleed"] = 4
    c["hp"] = 10
    app.go("postava")
    tick = next(x for x in walk(page.views) if getattr(x, "on_click", None)
                and any(str(getattr(y, "value", "")) == "Další kolo" for y in walk(x)))
    tick.on_click(Ev(tick))
    drain(page)
    assert c["hp"] == 6


def test_pj_dh_nastroje(make_app):
    from app.ui import start as st
    app, page = make_app()
    app.go("doupe")
    st.new_campaign_dialog(app)
    dlg = page.dialogs[-1]
    f = [x for x in walk(dlg) if isinstance(x, ft.TextField)]
    f[0].value, f[1].value, f[2].value = "Hlídka", "drak1234", "drak1234"
    dlg.actions[-1].on_click(Ev(dlg.actions[-1]))
    drain(page)
    camp = app.camp
    camp["system"] = "dh"
    camp["members"] = [{"user_id": "u1", "role": "player", "snapshot": {"name": "Rel"}}]
    camp["sheets"] = {"u1": {"name": "Rel", "attrs": [10, 14, 12, 12, 10], "hp": 20, "hp_max": 20}}
    app.go("pj_nastroje")
    tile = next(x for x in walk(page.views) if getattr(x, "on_click", None)
                and any(str(getattr(y, "value", "")) == "Dračí hlídka" for y in walk(x)))
    tile.on_click(Ev(tile))
    drain(page)
    assert app.screen == "pj_dh"
    for label in ("Hodit sílu vichru (k10)", "Hodit"):
        b = next(x for x in walk(page.views) if getattr(x, "on_click", None)
                 and any(str(getattr(y, "value", "")) == label for y in walk(x)))
        b.on_click(Ev(b))
        drain(page)
    assert app.ui.get("dh_storm") and "Rel" in (app.ui.get("dh_trap_res") or {})
    assert click_everything(app, page, rounds=1) > 0


def test_dh_seslani_okno_vysledku(make_app, monkeypatch):
    from app.rules import dh_kouzla as kz
    from app.ui import dh_ui
    app, page = make_app()
    c = model.create_character("dh", "Rel", "Elf", "Hraničář", [10, 14, 12, 16, 10])
    c["mana"] = 20
    app.add_character(c)
    app.open_character(c["id"])
    monkeypatch.setattr(dh_ui, "d", lambda n: 10)
    dh_ui.spell_dialog(app, c, kz.get("Uzdrav lehká zranění"), True)
    dlg = page.dialogs[-1]
    dlg.actions[0].on_click(Ev(dlg.actions[0]))
    f = page.dialogs[-1]
    f.actions[-1].on_click(Ev(f.actions[-1]))
    drain(page)
    res = page.dialogs[-1]
    assert res.data == "spell-result" and c["mana"] == 17
    t = [str(getattr(x, "value", "")) for x in walk(res)]
    assert "ÚSPĚCH" in t and any("Léčení · 1k6+2" in v for v in t)
    btn = next(x for x in walk(res) if getattr(x, "data", None) == "roll-effect")
    btn.on_click(Ev(btn))
    assert c["history"][0]["label"].startswith("Léčení") and int(c["history"][0]["value"]) == 12


def test_sbalovaci_sekce(make_app):
    from app.ui.character import FOLDED_BY_DEFAULT, section_key
    assert section_key("Kouzla 8/14") == "Kouzla" and section_key("Schopnosti povolání") == "Schopnosti povolání"
    app, page = make_app()
    app.settings["folds"] = {}
    c = model.create_character("drd", "Elwin", "Elf", "Kouzelník", [9, 14, 10, 17, 13])
    app.add_character(c)
    app.open_character(c["id"])
    app.go("postava")
    assert "Kouzlení" not in texts_of(page) and "Schopnosti povolání" in FOLDED_BY_DEFAULT
    head = next(x for x in walk(page.views) if getattr(x, "data", None) == "fold:Schopnosti povolání")
    head.on_click(Ev(head))
    drain(page)
    assert app.settings["folds"]["Schopnosti povolání"] is True and "Kouzlení" in texts_of(page)
    head = next(x for x in walk(page.views) if getattr(x, "data", None) == "fold:Boj")
    head.on_click(Ev(head))
    drain(page)
    assert app.settings["folds"]["Boj"] is False
    assert not any(str(getattr(x, "data", "")).startswith("weapon:") for x in walk(page.views))


def test_ikona_pripojeni(make_app):
    app, page = make_app()
    c = model.create_character("dh", "Hrana", "Barbar", "Hraničář", [14, 14, 14, 10, 8])
    app.add_character(c)
    app.open_character(c["id"])
    ic = next(x for x in walk(page.views) if getattr(x, "data", None) == "connection:off")
    assert "Nepřipojeno" in ic.tooltip and "Nepřipojeno ke hře" not in texts_of(page)
    ic.on_click(Ev(ic))
    drain(page)
    assert app.screen == "druzina"


def test_drd_vaha_v_mincich(make_app):
    from app.ui import inventory as inv
    app, page = make_app()
    c = model.create_character("drd", "Elwin", "Elf", "Kouzelník", [9, 14, 10, 17, 13])
    c["items"] = [model.item("Dýka", "Zbraň", weight=0.2)]
    app.add_character(c)
    app.open_character(c["id"])
    app.go("batoh")
    t = texts_of(page)
    assert "4 mn" in t
    info = next(x for x in walk(page.views) if getattr(x, "data", None) == "info")
    assert "1 kg = 20 mn" in info.tooltip
    assert inv.wtext(c, 18) == "360 mn" and inv.win(c, 360) == 18
    d = model.create_character("dh", "Hrana", "Barbar", "Hraničář", [14, 14, 14, 10, 8])
    assert inv.wtext(d, 3) == "3 lb"


def test_postava_menu_zaloha_a_dvoji_smazani(make_app):
    import asyncio
    import json as _json
    from app.ui import backup
    app, page = make_app()
    c = model.create_character("dh", "Hrana", "Barbar", "Hraničář", [14, 14, 14, 10, 8])
    d2 = model.create_character("drd", "Elwin", "Elf", "Kouzelník", [9, 14, 10, 17, 13])
    app.add_character(c)
    app.add_character(d2)
    app.go("start")
    saved = {}

    async def save_file(**kw):
        saved.update(kw)
    app.picker.save_file = save_file
    card = next(x for x in walk(page.views) if getattr(x, "data", None) == "char:" + c["id"])
    card.on_long_press(Ev(card))
    menu = page.dialogs[-1]
    assert menu.data == "char-menu"
    btn = next(x for x in walk(menu) if getattr(x, "on_click", None)
               and any(str(getattr(y, "value", "")) == "Zálohovat postavu" for y in walk(x)))
    btn.on_click(Ev(btn))
    drain(page)
    data = _json.loads(saved["src_bytes"].decode())
    assert data["single"] and [x["name"] for x in data["chars"]] == ["Hrana"]
    assert saved["file_name"].startswith("Hrana-zaloha-")
    # obnova jedné postavy
    del app.chars[c["id"]]
    app.order.remove(c["id"])
    asyncio.run(backup.restore(app, backup.parse_backup(saved["src_bytes"])))
    assert c["id"] in app.chars and d2["id"] in app.chars
    # smazání: dvě potvrzení
    app.go("start")
    card = next(x for x in walk(page.views) if getattr(x, "data", None) == "char:" + c["id"])
    card.on_long_press(Ev(card))
    menu = page.dialogs[-1]
    btn = next(x for x in walk(menu) if getattr(x, "on_click", None)
               and any(str(getattr(y, "value", "")) == "Smazat postavu" for y in walk(x)))
    btn.on_click(Ev(btn))
    drain(page)
    first = page.dialogs[-1]
    first.actions[-1].on_click(Ev(first.actions[-1]))
    drain(page)
    second = page.dialogs[-1]
    assert "Opravdu" in str(second.title.value) and c["id"] in app.chars
    second.actions[-1].on_click(Ev(second.actions[-1]))
    drain(page)
    assert c["id"] not in app.chars and d2["id"] in app.chars


def test_dh_tvorba_postavy_podle_pravidel(make_app):
    """DH s. 28–32: šest šestek je v pořádku, prohození hodů, drsnější varianta, vybavení a rodové schopnosti."""
    from app.rules import dh
    app, page = make_app()
    app.render()
    start.open_generator(app)
    u = app.ui
    u.update({"gen_sys": "dh", "gen_race": "Trpaslík", "gen_cls": "Válečník", "gen_mode": "own"})
    start.reset_gen(app)
    for i in range(5):
        for _ in range(4):
            start.step(app, i, +1)
    assert u["gen_points"] == [6, 6, 6, 6, 6] and u["gen_attrs"] == [19, 11, 19, 11, 11]
    # hod v aplikaci + prohození dvou vlastností klepnutím
    u["gen_mode"] = "auto"
    start.reset_gen(app)
    app.go("generator")
    before = list(u["gen_points"])
    for idx in (0, 3):
        row = next(x for x in walk(page.views) if getattr(x, "data", None) == f"genattr:{idx}")
        row.on_click(Ev(row))
        drain(page)
    assert u["gen_points"][0] == before[3] and u["gen_points"][3] == before[0]
    assert sorted(u["gen_rolls"][:5], reverse=True) == sorted(u["gen_points"], reverse=True)
    # adrenalin válečníka nemá maximum
    w = model.create_character("dh", "Baldur", "Člověk", "Válečník", [18, 12, 16, 8, 8])
    assert model.mana_uncapped(w) and not model.mana_uncapped(model.create_character(
        "dh", "Rel", "Elf", "Hraničář", [10, 14, 12, 16, 10]))
    # vybavení
    c = model.create_character("dh", "Ulfi", "Trpaslík", "Válečník", [18, 9, 19, 10, 7])
    names = {i["name"]: i for i in c["items"]}
    assert {"Krátký meč", "Prošívaná zbroj", "Cestovní šaty", "Železná zásoba", "Lano (10 sáhů)"} <= set(names)
    assert names["Pochodeň (světlo)"]["qty"] == 3 and c["money"]["zl"] == 2 and c["race_ability"] == "Vidění ve tmě"
    d = model.create_character("dh", "Ulfi", "Trpaslík", "Válečník", [18, 9, 19, 10, 7], kit="vlastní")
    assert d["items"] == [] and 31 <= d["money"]["zl"] <= 40
    # obr: Hroší kůže +2 k ZO
    assert dh.base_defense([12, 10, 12, 5, 5], 0, "Obr") == 2 and dh.base_defense([12, 10, 12, 5, 5], 0, "Člověk") == 0


def test_dh_bojove_skoly(make_app):
    from app.rules import dh_povolani as pov
    from app.ui import dh_ui
    meč = {"name": "Krátký meč", "attack": 4, "damage": 1, "defense": 2}
    dyka = {"name": "Dýka", "attack": 2, "damage": 0, "defense": 0}
    assert {"jednoruční"} <= pov.weapon_tags(meč)
    # bonusy škol se nesčítají: jednoruční + bodná → jen +1
    sb = pov.school_bonus(["Škola boje s bodnou zbraní", "Škola boje s jednoruční zbraní"], dyka)
    assert sb and sb[1] == 1
    assert pov.school_bonus(["Škola boje s obouruční zbraní"], meč) is None
    app, page = make_app()
    c = model.create_character("dh", "Baldur", "Člověk", "Válečník", [18, 12, 16, 8, 8], kit="vlastní")
    c["level"] = 3
    c["items"] = [model.item("Krátký meč", "Zbraň", equipped=True, attack=4, damage=1, defense=2),
                  model.item("Dýka", "Zbraň", equipped=True, attack=2, damage=0, defense=0)]
    c["dh_abilities"] = ["Škola boje s jednoruční zbraní"]
    app.add_character(c)
    app.open_character(c["id"])
    app.go("kostky", dice_tab="Souboj")
    uc, oc, dmg, names, _t = dh_ui.combat_state(app, c, c["items"][0])
    assert (uc, oc) == (1, 1) and any("jednoruční" in n for n in names)
    c["dh_abilities"] = ["Škola boje se dvěma zbraněmi"]
    uc, oc, dmg, names, _t = dh_ui.combat_state(app, c, c["items"][0])
    assert (uc, oc, dmg) == (2, 0, 0) and any("dvě zbraně" in n for n in names)
    # triky školy: nejvýš jeden za úroveň od zvládnutí
    c["dh_abilities"] = ["Škola boje s jednoruční zbraní"]
    c["dh_ability_lvl"] = {"Škola boje s jednoruční zbraní": 3}
    assert pov.school_tricks_allowed(c, "Škola boje s jednoruční zbraní") == 1
