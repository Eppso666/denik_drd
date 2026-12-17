"""Pomocníci postavy DrD: přátelé kouzelníka (kočka, havran, ďáblík) a psi hraničáře."""
from __future__ import annotations

import flet as ft

from .. import model
from ..rules import dh, drd_obory
from ..rules.common import d

# které vlastnosti pomocníka ukázat v okénkách (zbytek v řádku pod nimi)
TILE_KEYS = [("Životy", "ŽIVOTY"), ("Životaschopnost", "ŽS"), ("Útočné číslo", "ÚČ"), ("Obranné číslo", "OČ"), ("Odolnost", "ODL"),
             ("Inteligence", "INT"), ("Charisma", "CHA"), ("Magenergie", "MAG"), ("Počet kouzel", "KOUZEL"),
             ("Bojovnost", "BOJ")]


def kind_for(c: dict) -> str | None:
    if c.get("system") == "dh":
        return dh.companion_kind(c.get("cls", ""))
    if c.get("system") != "drd":
        return None
    return {"Kouzelník": "přítel", "Hraničář": "pes"}.get(c.get("cls"))


def add_button(app, c: dict) -> ft.Control | None:
    """Malé tlačítko + vedle nadpisu Vlastnosti (jen kouzelník a hraničář)."""
    kind = kind_for(c)
    if not kind:
        return None
    l = app.look
    return ft.IconButton(ft.Icons.ADD_CIRCLE_OUTLINE, icon_color=l.hi, icon_size=22,
                         tooltip="Přidat přítele" if kind == "přítel" else "Přidat psa",
                         on_click=lambda e: open_picker(app, c))


def _numeric(v: str) -> str:
    """Z „(+1 + 2) = 3, drápy“ udělá „3“ pro okénko; jinak vrátí původní text."""
    s = str(v)
    if "=" in s:
        s = s.split("=", 1)[1]
    return s.split(",")[0].strip()


def info_button(app, title: str, lines: list[str], color: str | None = None) -> ft.Control:
    """Ikona ⓘ: po najetí myší ukáže podrobnosti v bublině, po klepnutí v okně."""
    k = app.kit
    l = app.look
    lines = [x for x in lines if x]

    def show(e):
        app.page.show_dialog(ft.AlertDialog(
            title=k.text(title, size=19, weight=ft.FontWeight.BOLD, head=True), bgcolor=l.card,
            content=ft.Container(ft.Column([k.text(x, size=14) for x in lines], spacing=6, tight=True), width=320),
            actions=[ft.TextButton("Zavřít", on_click=lambda ev: app.close_dialog())]))
    return ft.IconButton(ft.Icons.INFO_OUTLINE, icon_size=20, icon_color=color or l.muted, tooltip="\n".join(lines),
                         on_click=show, style=ft.ButtonStyle(padding=ft.Padding.all(2)), width=30, height=30,
                         data="info")


def _mini(app, label: str, value) -> ft.Control:
    """Malé okénko hodnoty společníka – všechna se vejdou vedle sebe i na telefonu."""
    k = app.kit
    l = app.look
    val = str(value if value not in (None, "") else "–").split(" ")[0]
    return ft.Container(ft.Column([
        k.muted(label, size=10, weight=ft.FontWeight.BOLD, max_lines=1),
        k.text(val, size=16, weight=ft.FontWeight.BOLD, head=True, max_lines=1),
    ], spacing=0, horizontal_alignment=ft.CrossAxisAlignment.CENTER), expand=1,
        padding=ft.Padding.symmetric(vertical=6, horizontal=2), border=ft.Border.all(1, l.frame),
        border_radius=ft.BorderRadius.all(max(4, l.radius - 2)), bgcolor=l.card2, alignment=ft.Alignment.CENTER)


def open_picker(app, c: dict) -> None:
    if c.get("system") == "dh":
        dh_picker(app, c)
        return
    k = app.kit
    l = app.look
    kind = kind_for(c)
    owned = {x["name"] for x in c.get("companions", [])}
    rows: list[ft.Control] = []
    if kind == "přítel":
        intro = drd_obory.FAMILIAR_NOTE
        if c["level"] < drd_obory.FAMILIAR_LEVEL:
            intro += f" Tvůj kouzelník je na {c['level']}. úrovni – přítele si podle pravidel povolá až od 3. úrovně."
        pool = drd_obory.FAMILIARS
    else:
        intro = drd_obory.DOG_NOTE
        pool = drd_obory.DOGS

    def pick(name):
        def h(e):
            app.close_dialog()
            add_companion(app, c, kind, name)
        return h

    for x in pool:
        sub = x["special"]
        if kind == "pes":
            sub = f"k% {x['roll'][0]}–{x['roll'][1]} · " + sub
        disabled = kind == "přítel" and x["name"] in owned
        rows.append(k.row_item(x["name"], "už má" if disabled else "", sub=sub,
                               on_click=None if disabled else pick(x["name"])))

    def roll_dog(e):
        r = d(100)
        dog = drd_obory.dog_for_roll(r)
        app.close_dialog()
        model.add_history(c, "Hod na psa", f"k% = {r}")
        if dog:
            add_companion(app, c, "pes", dog["name"])
            app.toast(f"Padlo {r}: {dog['name']}.")
        else:
            app.save(c)
            app.toast(f"Padlo {r} – tentokrát pes není (šance {drd_obory.DOG_CHANCE} %). Zkus to při dalším postupu.")

    content: list[ft.Control] = [k.muted(intro, size=13), k.list_card(rows)]
    actions: list[ft.Control] = [ft.TextButton("Zavřít", on_click=lambda e: app.close_dialog())]
    if kind == "pes":
        actions.insert(0, ft.TextButton("Hodit k% na psa", on_click=roll_dog))
    app.page.show_dialog(ft.AlertDialog(
        title=k.text("Přítel kouzelníka" if kind == "přítel" else "Pes hraničáře", size=19,
                     weight=ft.FontWeight.BOLD, head=True),
        bgcolor=l.card, content=ft.Container(ft.Column(content, spacing=10, tight=True, scroll=ft.ScrollMode.AUTO),
                                             width=380),
        actions=actions, scrollable=True,
    ))


def add_companion(app, c: dict, kind: str, name: str) -> None:
    comp = {"id": model.new_id(), "kind": kind, "name": name, "nick": "", "since": c["level"], "overrides": {},
            "note": ""}
    c.setdefault("companions", []).append(comp)
    model.add_history(c, "Pomocník", name)
    app.save(c)
    app.refresh()


def companion_cards(app, c: dict) -> list[ft.Control]:
    if c.get("system") == "dh":
        return dh_cards(app, c)
    k = app.kit
    l = app.look
    out: list[ft.Control] = []
    for comp in c.get("companions", []):
        stats = drd_obory.companion_stats(comp, c["cls"], c["level"], c.get("branch"))
        dfn = drd_obory.companion_def(comp["kind"], comp["name"])
        tiles = []
        for key, short in TILE_KEYS:
            if key in stats:
                tiles.append(ft.Container(k.stat(short, _numeric(stats[key])), width=64))
        extra = [f"{key}: {stats[key]}" for key in ("Velikost", "Pohyblivost", "Vytrvalost", "Zranitelnost", "Váha",
                                                     "Zkušenost") if key in stats]
        title = comp["name"] + (f" „{comp['nick']}“" if comp.get("nick") else "")
        badge = None
        if comp["kind"] == "pes" and c["level"] - int(comp.get("since", c["level"])) >= 5:
            badge = "ZESÍLIL"
        elif comp["kind"] == "přítel" and c.get("branch") == "Čaroděj" and c["level"] >= 6:
            badge = "ČARODĚJ"
        head = ft.Row([
            ft.Column([k.text(title, size=16, weight=ft.FontWeight.BOLD, head=True),
                       k.muted(dfn["special"] if dfn else "", size=12)], spacing=2, expand=True),
            *([k.badge(badge)] if badge else []),
            ft.IconButton(ft.Icons.EDIT_OUTLINED, icon_color=l.muted, tooltip="Upravit",
                          on_click=lambda e, comp=comp: edit_companion(app, c, comp)),
        ], vertical_alignment=ft.CrossAxisAlignment.START)
        body = [head, ft.Row(tiles, spacing=6, wrap=True, run_spacing=6), k.muted(" · ".join(extra), size=12)]
        if comp.get("note"):
            body.append(k.muted(comp["note"], size=12, italic=True))
        out.append(k.card(ft.Column(body, spacing=8)))
    return out


def edit_companion(app, c: dict, comp: dict) -> None:
    stats = drd_obory.companion_stats(comp, c["cls"], c["level"], c.get("branch"))
    fields = [("nick", "Jméno (volitelné)", comp.get("nick", ""), "text"),
              ("since", "U pána od úrovně", comp.get("since", c["level"]), "int"),
              ("hp", "Životy (poznámka)", comp.get("overrides", {}).get("Životy", ""), "text"),
              ("note", "Poznámka", comp.get("note", ""), "long")]

    def save(v):
        comp["nick"] = v["nick"].strip()
        comp["since"] = max(1, int(v["since"]))
        comp["note"] = v["note"].strip()
        if v["hp"].strip():
            comp.setdefault("overrides", {})["Životy"] = v["hp"].strip()
        else:
            comp.get("overrides", {}).pop("Životy", None)
        app.save(c)
        app.refresh()

    def delete():
        c["companions"].remove(comp)
        app.save(c)
        app.refresh()

    app.form(comp["name"], fields, save, on_delete=delete)



# ============================================================================================ Dračí hlídka
DH_FIELDS = [("hp", "Životy (max. při získání)", "int"), ("hp_now", "Aktuální životy (prázdné = plné)", "text"),
             ("size", "Velikost", "text"), ("move", "Pohyblivost", "int"), ("uc", "Útočné číslo", "text"),
             ("zo", "Základní obrana", "text"), ("oc", "Obranné číslo", "text"), ("perc", "Postřeh", "int"),
             ("mana", "Mana (max. při získání)", "int"), ("spells", "Počet kouzel (při získání)", "int"),
             ("note", "Schopnosti a poznámka", "long")]


def dh_picker(app, c: dict) -> None:
    k = app.kit
    l = app.look
    kind = dh.companion_kind(c["cls"])
    pool = dh.WIZARD_FRIENDS if kind == "přítel" else dh.ANIMAL_FRIENDS
    owned = {x["name"] for x in c.get("companions", [])}

    def pick(name):
        def h(e):
            app.close_dialog()
            dh_add(app, c, kind, name)
        return h

    rows = []
    for name, t in pool.items():
        hp = t["hp"] if isinstance(t["hp"], int) else f"{t['hp'][0]} + 2× úroveň"
        rows.append(k.row_item(name, f"obtížnost {t['diff']}", sub=f"životy {hp} · {t['note']}",
                               on_click=pick(name)))
    if kind == "zvíře":
        rows.append(k.row_item("Jiné zvíře…", "vlastní", sub="medvěd, kůň, krkavec… – hodnoty si vyplníš sám",
                               on_click=pick(None)))
    note = dh.COMPANION_NOTE[kind] + f" ({dh.COMPANION_PAGE[kind]})"
    if owned:
        note += " Už má: " + ", ".join(sorted(owned)) + "."
    app.page.show_dialog(ft.AlertDialog(
        title=k.text("Zvířecí přítel" if kind == "zvíře" else "Přítel kouzelníka", size=19,
                     weight=ft.FontWeight.BOLD, head=True),
        bgcolor=l.card, content=ft.Container(ft.Column([k.muted(note, size=13), k.list_card(rows)], spacing=10,
                                                       tight=True, scroll=ft.ScrollMode.AUTO), width=380),
        actions=[ft.TextButton("Zavřít", on_click=lambda e: app.close_dialog())], scrollable=True))


def dh_add(app, c: dict, kind: str, name: str | None) -> None:
    if name is None:
        tpl = dh.companion_template("zvíře", "", c["level"])
        comp = {"id": model.new_id(), "kind": kind, "name": "Zvíře", "nick": "", "since": c["level"], "dh": tpl}
        dh_edit(app, c, comp, new=True)
        return
    comp = {"id": model.new_id(), "kind": kind, "name": name, "nick": "", "since": c["level"],
            "dh": dh.companion_template(kind, name, c["level"])}
    c.setdefault("companions", []).append(comp)
    model.add_history(c, "Společník", name)
    app.save(c)
    app.refresh()


def dh_values(c: dict, comp: dict) -> dict:
    """Aktuální hodnoty: uložené + růst s úrovní postavy."""
    v = dict(comp.get("dh") or {})
    g = dh.companion_growth(comp["kind"], comp.get("since", c["level"]), c["level"])
    v["hp_max"] = int(v.get("hp") or 0) + g.get("hp", 0)
    if comp["kind"] == "přítel":
        v["mana_max"] = int(v.get("mana") or 0) + g.get("mana", 0)
        v["spells_now"] = int(v.get("spells") or 0) + g.get("spells", 0)
    else:
        v["points"] = g.get("points", 0)
        v["perc_now"] = int(v.get("perc") or 0) + g.get("perc", 0)
    return v


def dh_cards(app, c: dict) -> list[ft.Control]:
    k = app.kit
    l = app.look
    out: list[ft.Control] = []
    for comp in c.get("companions", []):
        v = dh_values(c, comp)
        hp_now = v.get("hp_now") if str(v.get("hp_now") or "").strip() else v["hp_max"]
        tiles = [("ŽIVOTY", f"{hp_now}/{v['hp_max']}"), ("ÚČ", _numeric(v.get("uc", ""))),
                 ("OČ", _numeric(v.get("oc", ""))),
                 ("POSTŘEH", v.get("perc_now", v.get("perc", "")))]
        if comp["kind"] == "přítel":
            tiles += [("MANA", v.get("mana_max")), ("KOUZEL", v.get("spells_now"))]
        extra = [f"Velikost {v.get('size', '?')}", f"pohyblivost {v.get('move', '?')}"]
        if v.get("zo"):
            extra.append(f"základní obrana {v['zo']}")
        if v.get("uc") and "=" in str(v["uc"]):
            extra.append(f"útok {v['uc']}")
        title = comp["name"] + (f" „{comp['nick']}“" if comp.get("nick") else "")
        badge = f"+{v['points']} BOD" if v.get("points") else None
        info = [("zvířecí přítel" if comp["kind"] == "zvíře" else "přítel kouzelníka")
                + f" · od {comp.get('since', c['level'])}. úrovně", *extra]
        if v.get("points"):
            info.append(f"Za společné úrovně: {v['points']} bod(y) na ÚČ nebo základní obranu – zapiš v Upravit.")
        if v.get("note"):
            info.append(v["note"])
        head = ft.Row([
            k.text(title, size=16, weight=ft.FontWeight.BOLD, head=True),
            info_button(app, title, info),
            ft.Container(expand=True),
            *([k.badge(badge)] if badge else []),
            ft.IconButton(ft.Icons.EDIT_OUTLINED, icon_color=l.muted, tooltip="Upravit",
                          on_click=lambda e, comp=comp: dh_edit(app, c, comp)),
        ], vertical_alignment=ft.CrossAxisAlignment.START)
        body = [head, ft.Row([_mini(app, a, b) for a, b in tiles], spacing=4)]
        out.append(k.card(ft.Column(body, spacing=6)))
    return out


def dh_edit(app, c: dict, comp: dict, new: bool = False) -> None:
    v = comp.setdefault("dh", {})
    fields = [("name", "Druh zvířete", comp["name"], "text"), ("nick", "Jméno (volitelné)", comp.get("nick", ""), "text"),
              ("since", "U pána od úrovně", comp.get("since", c["level"]), "int")]
    for key, label, kind in DH_FIELDS:
        if key in ("mana", "spells") and comp["kind"] != "přítel":
            continue
        val = v.get(key, 0 if kind == "int" else "")
        fields.append((key, label, val if val is not None else "", kind))
    fields.append(("info", "", "Hodnoty jsou při získání; životy, mana, kouzla a postřeh se s úrovní dopočítají "
                               "samy. " + dh.COMPANION_PAGE[comp["kind"]], "info"))

    def save(vals):
        comp["name"] = (vals.get("name") or comp["name"]).strip() or comp["name"]
        comp["nick"] = (vals.get("nick") or "").strip()
        comp["since"] = max(1, int(vals.get("since") or 1))
        for key, _label, kind in DH_FIELDS:
            if key in vals:
                v[key] = int(vals[key] or 0) if kind == "int" else str(vals[key] or "").strip()
        if new:
            c.setdefault("companions", []).append(comp)
            model.add_history(c, "Společník", comp["name"])
        app.save(c)
        app.refresh()

    def delete():
        c["companions"].remove(comp)
        app.save(c)
        app.refresh()

    app.form(comp["name"] if not new else "Nové zvíře", fields, save, on_delete=None if new else delete)
