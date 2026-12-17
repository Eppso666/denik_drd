"""Dračí hlídka – schopnosti povolání, bojové triky, specializace, víra klerika, kouzla a prosby, alchymie,
netradiční bojové situace a kritická zranění, průzkum, cestování a únava."""
from __future__ import annotations

import flet as ft

from .. import model
from ..rules import dh
from ..rules import dh_alchymie as alch
from ..rules import dh_kouzla as kz
from ..rules import dh_mechaniky as mech
from ..rules import dh_povolani as pov
from ..rules.common import d, fmt, roll_expr
from .kit import column

MAGIC_CLASSES = ("Kouzelník", "Hraničář", "Klerik")


def is_dh(c: dict) -> bool:
    return c.get("system") == "dh"


def chosen(c: dict) -> list[str]:
    return list(c.get("dh_abilities") or [])


def bonus_of(c: dict, attr: str) -> int:
    return dh.bonus(c["attrs"][dh.ATTRS.index(attr)])


def skill_level(c: dict, name: str) -> int:
    s = next((s for s in c.get("skills", []) if s["name"] == name), None)
    return int(s["level"]) if s else 0


def ensure_prof(c: dict) -> bool:
    """Profesní dovednosti povolání a zvolených schopností (3. stupeň) doplní, pokud chybí."""
    have = {s["name"] for s in c.get("skills", [])}
    changed = False
    for name, attr in pov.prof_skills_for(c["cls"], chosen(c)):
        if name not in have:
            c.setdefault("skills", []).append({"name": name, "attr": attr, "level": 3, "kind": "Profesní"})
            have.add(name)
            changed = True
    return changed


def _dialog(app, title: str, body: list[ft.Control], actions: list[tuple[str, object]] | None = None) -> None:
    k = app.kit
    l = app.look
    btns = [ft.TextButton(lbl, on_click=fn) for lbl, fn in (actions or [])]
    btns.append(ft.TextButton("Zavřít", on_click=lambda e: app.close_dialog()))
    app.page.show_dialog(ft.AlertDialog(
        title=k.text(title, size=19, weight=ft.FontWeight.BOLD, head=True), bgcolor=l.card,
        content=ft.Container(ft.Column(body, spacing=6, tight=True, scroll=ft.ScrollMode.AUTO), width=380),
        actions=btns, scrollable=True))


def _ability_body(app, a: dict) -> list[ft.Control]:
    k = app.kit
    body = [k.text(a["note"], size=14)]
    if a.get("cost") not in (None, ""):
        body.append(k.muted(f"Cena: {a['cost']}" + (f" · {a['use']}" if a.get("use") else ""), size=13))
    if a.get("req"):
        body.append(k.muted(f"Vyžaduje: {a['req']}", size=13))
    if a.get("mod"):
        body.append(k.muted("Úprava hodu: " + ", ".join(f"{ {'uc': 'útok', 'oc': 'obrana', 'dmg': 'zranění'}.get(x, x)} "
                                                       f"{fmt(v)}" for x, v in a["mod"].items()), size=13))
    body.append(k.muted(f"Dračí hlídka s. {a['page']} – podrobnosti v pravidlech.", size=12, italic=True))
    return body


# ============================================================================================== karta postavy
def class_section(app, c: dict) -> list[ft.Control]:
    """Sekce na kartě postavy DH: schopnosti povolání, triky, specializace, víra."""
    if ensure_prof(c):
        app.save(c)
    k = app.kit
    ch = chosen(c)
    free = pov.picks_allowed(c["level"]) - len(ch)
    rows = []
    for a in pov.base(c["cls"]):
        if a["name"] == "Postup na úroveň":
            continue
        rows.append(k.row_item(a["name"], sub=a["note"], badge="ZÁKLADNÍ",
                               on_click=lambda e, a=a: _dialog(app, a["name"], _ability_body(app, a))))
    for n in ch:
        a = pov.get(c["cls"], n)
        if a:
            rows.append(k.row_item(n, sub=a["note"], badge="VOLBA",
                                   on_click=lambda e, a=a: _dialog(app, a["name"], _ability_body(app, a))))
    if c.get("dh_spec"):
        sp = pov.SPECS.get(c["dh_spec"])
        rows.append(k.row_item(c["dh_spec"], sub=sp[2] if sp else "", badge="SPECIALIZACE",
                               on_click=lambda e: app.go("dh_povolani")))
    if c["cls"] == "Válečník":
        tr = list(c.get("dh_tricks") or [])
        rows.append(k.row_item("Bojové triky", f"{len(tr)}/{pov.trick_limit(c['level'])}",
                               sub=", ".join(tr) if tr else "Zatím žádné – vyber je.",
                               on_click=lambda e: app.go("dh_povolani")))
    if c["cls"] == "Klerik":
        f = c.get("dh_faith") or {}
        rows.append(k.row_item("Bůh", sub=(f"{f.get('god') or '?'} · {f.get('side') or 'Světlo'}"
                                           + (f" · {f['domain']}" if f.get("domain") else "")
                                           + (f" · symbol: {f['symbol']}" if f.get("symbol") else "")),
                               on_click=lambda e: faith_form(app, c)))
    trailing = k.link(f"Spravovat{f' (+{free})' if free > 0 else ''}", lambda e: app.go("dh_povolani"))
    out = [k.section("Schopnosti povolání", trailing, icon=ft.Icons.AUTO_AWESOME), k.list_card(rows)]
    if c["level"] >= pov.SPEC_LEVEL and not c.get("dh_spec") and any(s["ok"] for s in pov.specs_for(c["cls"], ch)):
        out.append(k.button("Zvolit specializaci (6. úroveň)", lambda e: app.go("dh_povolani"), primary=False,
                            icon=ft.Icons.ALT_ROUTE, height=44))
    out += magic_section(app, c)
    return out


def faith_form(app, c: dict) -> None:
    f = c.get("dh_faith") or {}

    def save(v):
        c["dh_faith"] = {"god": str(v.get("god") or "").strip(), "side": v.get("side") or "Světlo",
                         "domain": str(v.get("domain") or "").strip(), "symbol": str(v.get("symbol") or "").strip()}
        app.save(c)
        app.refresh()
    app.form("Víra klerika", [("god", "Bůh (jméno)", f.get("god", ""), "text"),
                              ("side", "Bůh světla, nebo temnoty", f.get("side") or "Světlo", "choice", mech.SIDES),
                              ("domain", "Doména (život, smrt, moudrost, voda…)", f.get("domain", ""), "text"),
                              ("symbol", "Posvátný symbol", f.get("symbol", ""), "text"),
                              ("i", "", mech.FAITH_NOTE + " " + mech.FAITH_PAGE, "info")], save)


# ============================================================================================== obrazovka Povolání
def dh_povolani(app):
    from ..core import Screen

    c = app.char
    k = app.kit
    l = app.look
    cls = c["cls"]
    ch = chosen(c)
    free = pov.picks_allowed(c["level"]) - len(ch)

    def pick_ability(e):
        opts = [a for a in pov.optional(cls) if a["name"] not in ch]

        def take(a):
            def h(ev):
                app.close_dialog()
                c.setdefault("dh_abilities", []).append(a["name"])
                c.setdefault("dh_ability_lvl", {})[a["name"]] = c["level"]
                ensure_prof(c)
                model.add_history(c, "Nová schopnost", a["name"])
                app.save(c)
                app.refresh()
            return h
        rows = [k.row_item(a["name"], sub=a["note"], on_click=take(a)) for a in opts]
        _dialog(app, "Vybrat schopnost", [k.muted(f"Volných výběrů: {max(0, free)} (jeden za každou úroveň od 2.)",
                                                  size=12), k.list_card(rows) if rows else k.empty("Nic dalšího.")])

    def drop(name, key="dh_abilities"):
        def h(e):
            def yes():
                lst = c.get(key) or []
                if name in lst:
                    lst.remove(name)
                app.save(c)
                app.refresh()
            app.confirm("Odebrat", f"Odebrat „{name}“? (Přidané dovednosti zůstanou.)", yes, yes_label="Odebrat")
        return h

    controls: list[ft.Control] = [
        k.muted(f"{cls} · {c['level']}. úroveň · dovednostní body za úroveň {dh.SKILL_POINTS.get(cls, 3)}× úroveň",
                size=13),
        k.section("Základní schopnosti", icon=ft.Icons.AUTO_AWESOME),
        k.list_card([k.row_item(a["name"], sub=a["note"],
                                on_click=lambda e, a=a: _dialog(app, a["name"], _ability_body(app, a)))
                     for a in pov.base(cls)]),
        k.section("Zvolené schopnosti", k.link("Vybrat", pick_ability) if free > 0 else None, icon=ft.Icons.STARS),
    ]
    if ch:
        controls.append(k.list_card([k.row_item(n, sub=(pov.get(cls, n) or {}).get("note", ""),
                                                trailing=ft.IconButton(ft.Icons.CLOSE, icon_size=18, icon_color=l.muted,
                                                                       on_click=drop(n), tooltip="Odebrat"),
                                                on_click=lambda e, n=n: _dialog(app, n, _ability_body(
                                                    app, pov.get(cls, n) or {"note": "", "page": "?"})))
                                     for n in ch]))
    else:
        controls.append(k.empty("Na 1. úrovni žádné – první volbu získáš při postupu na 2. úroveň."))
    if free > 0:
        controls.append(k.button(f"Vybrat schopnost ({free} volná)", pick_ability, icon=ft.Icons.ADD, height=44))
    elif free < 0:
        controls.append(k.muted(f"Zvoleno o {-free} víc, než odpovídá úrovni.", size=12, color=l.bad))

    if cls == "Válečník":
        known = list(c.get("dh_tricks") or [])
        limit = pov.trick_limit(c["level"])

        def learn(t):
            def h(e):
                if len(known) >= limit:
                    app.toast(f"Na {c['level']}. úrovni můžeš znát {limit} triků.")
                    return
                if t.get("req"):
                    allowed = pov.school_tricks_allowed(c, t["req"])
                    have_n = sum(1 for n in known if (pov.get(cls, n) or {}).get("req") == t["req"])
                    if allowed is not None and have_n >= allowed:
                        app.toast(f"Triky školy se učí nejvýš jeden za úroveň od jejího zvládnutí – "
                                  f"teď můžeš znát {allowed}.")
                        return
                c.setdefault("dh_tricks", []).append(t["name"])
                app.save(c)
                app.refresh()
            return h
        controls.append(k.section(f"Bojové triky {len(known)}/{limit}", icon=ft.Icons.FLASH_ON_OUTLINED))
        rows = []
        for t in pov.tricks(cls):
            have = t["name"] in known
            ok = pov.trick_available(t, ch)
            if not have and not ok:
                continue
            rows.append(k.row_item(t["name"], f"{t['cost']} A" if t["cost"] else "0 A",
                                   sub=f"{t['use']} · {t['note']}", badge="UMÍ" if have else None,
                                   trailing=ft.IconButton(ft.Icons.CLOSE if have else ft.Icons.ADD, icon_size=18,
                                                          icon_color=l.muted,
                                                          on_click=drop(t["name"], "dh_tricks") if have else learn(t))))
        controls.append(k.list_card(rows))
        locked = [t["name"] for t in pov.tricks(cls) if not pov.trick_available(t, ch)]
        if locked:
            controls.append(k.muted("Triky bojových škol se odemknou zvolením školy: " + ", ".join(locked), size=12))
        controls.append(k.muted("Trik se ohlásí předem; adrenalin se platí i při neúspěchu. Použití: Kostky → Souboj.",
                                size=12))

    # specializace
    specs = pov.specs_for(cls, ch)
    if specs:
        controls.append(k.section("Specializace (od 6. úrovně)", icon=ft.Icons.ALT_ROUTE))

        def set_spec(name):
            def h(e):
                if c["level"] < pov.SPEC_LEVEL:
                    app.toast("Specializace je dostupná od 6. úrovně.")
                    return
                c["dh_spec"] = None if c.get("dh_spec") == name else name
                if c["dh_spec"]:
                    model.add_history(c, "Specializace", name)
                app.save(c)
                app.refresh()
            return h
        rows = []
        for s in specs:
            reqs = " · ".join(("✓ " if h else "✗ ") + r for r, h in zip(s["reqs"], s["have"]))
            sel = c.get("dh_spec") == s["name"]
            rows.append(k.row_item(s["name"], sub=f"{s['desc']} ({reqs}; s. {s['page']})",
                                   badge="ZVOLENO" if sel else ("SPLNĚNO" if s["ok"] else None),
                                   on_click=set_spec(s["name"]) if (s["ok"] or sel) else None))
        controls.append(k.list_card(rows))
        controls.append(k.muted("Specializace vyžaduje zvládnutí všech tří uvedených schopností; schopnosti "
                                "specializace jsou v Pravidlech pro pokročilé.", size=12))
    if cls == "Klerik":
        controls += [k.section("Víra", icon=ft.Icons.TEMPLE_BUDDHIST_OUTLINED),
                     k.list_card([k.row_item("Bůh a doména", sub=(c.get("dh_faith") or {}).get("god") or "Nezvoleno",
                                             on_click=lambda e: faith_form(app, c))])]
    return Screen("Schopnosti povolání", [column(controls)])


# ============================================================================================== kouzla a prosby
def accessible_schools(c: dict) -> list[str]:
    cls = c["cls"]
    ch = chosen(c)
    out = []
    for s in kz.schools(cls):
        if cls == "Kouzelník":
            ok = s == "Obecná magie" or ("Obor " + s) in ch
        elif cls == "Hraničář":
            ok = s == "Základní kouzla" or s in ch
        else:
            ok = s == "Základní prosby" or (s.startswith("Obecné") and c["level"] >= 2) or s in ch
        if ok:
            out.append(s)
    return out


def wizard_limit(c: dict) -> int:
    lim = 3 + 2 * max(0, c["level"] - 1)
    if "Paměť na kouzla" in chosen(c):
        lim += c["level"]
    return lim


def known_spells(c: dict) -> list[dict]:
    schools = accessible_schools(c)
    if c["cls"] == "Kouzelník":
        names = set(c.get("dh_spells") or [])
        return [s for s in kz.for_class("Kouzelník") if s["name"] in names]
    return [s for s in kz.for_class(c["cls"]) if s["school"] in schools]


def cast_attr(c: dict) -> str:
    return "CHAR" if c["cls"] == "Klerik" else "INT"


def magic_section(app, c: dict) -> list[ft.Control]:
    k = app.kit
    if c["cls"] not in MAGIC_CLASSES and c["cls"] != "Alchymista":
        return []
    if c["cls"] == "Alchymista":
        n = len(alch.recipes(chosen(c), c["level"]))
        return [k.section("Alchymie", k.link("Laboratoř", lambda e: app.go("dh_alchymie")), icon=ft.Icons.SCIENCE),
                k.list_card([k.row_item("Recepty", str(n), sub="výroba, vidění a destilace many",
                                        on_click=lambda e: app.go("dh_alchymie"))])]
    sp = known_spells(c)
    word = "Prosby" if c["cls"] == "Klerik" else "Kouzla"
    rows = [k.row_item(s["name"], str(s["mana"]) if len(str(s["mana"])) <= 7 else "",
                       sub=f"{s['school']} · obtížnost {s['diff']}",
                       on_click=lambda e, s=s: spell_dialog(app, c, s, True)) for s in sp]
    extra = [k.muted("Klepnutím na kouzlo zobrazíš popis a můžeš ho seslat.", size=12)] if sp else []
    return [k.section(word, k.link("Kniha", lambda e: app.go("dh_kouzla")), icon=ft.Icons.AUTO_FIX_HIGH),
            k.list_card(rows) if rows else k.empty("Zatím žádná – otevři Knihu."), *extra]


def spell_dialog(app, c: dict, s: dict, known: bool) -> None:
    k = app.kit
    res = "přízně" if c["cls"] == "Klerik" else ("duševní síly" if c["cls"] == "Hraničář" else "many")
    rows = [("Cena", f"{s['mana']} {res}"), ("Dosah", s["range"]), ("Rozsah", s["area"]), ("Trvání", s["dur"]),
            ("Vyvolání", s["cast"]), ("Obtížnost", str(s["diff"])), ("Skupina", s["school"])]
    body = [k.text(s["note"], size=14)]
    for a, b in rows:
        body.append(ft.Row([k.muted(a, size=13, expand=True), k.text(str(b), size=13, weight=ft.FontWeight.W_600)]))
    body.append(k.muted(f"Dračí hlídka s. {s['page']} – podrobný popis v pravidlech.", size=12, italic=True))
    acts = [("Seslat" if c["cls"] != "Klerik" else "Vzývat", lambda e: cast(app, c, s))] if known else []
    _dialog(app, s["name"], body, acts)


def _resource(c: dict) -> str:
    return {"Klerik": "přízně", "Hraničář": "duševní síly"}.get(c["cls"], "many")


def _effect_box(app, c: dict, s: dict) -> ft.Control | None:
    """Hod na účinek kouzla (zranění / léčení) jako v DrD: kostky a součet."""
    import re

    from . import dice_shapes as shapes
    m = re.match(r"(\d+)k(\d+)\s*([+-]\s*\d+)?", str(s.get("dmg") or ""))
    if not m:
        return None
    k = app.kit
    l = app.look
    n, sides, add = int(m.group(1)), int(m.group(2)), int((m.group(3) or "0").replace(" ", ""))
    heal = any(w in s["note"].lower() for w in ("vyléčí", "uzdrav"))
    kind = "Léčení" if heal else "Zranění"
    out = ft.Column(spacing=8)
    total_txt = k.text("", size=30, weight=ft.FontWeight.BOLD, head=True, color=l.hi)
    title = k.text(f"{kind} · {s['dmg']}", size=15, weight=ft.FontWeight.BOLD, head=True)

    def roll(e=None):
        vals = [d(sides) for _ in range(n)]
        total = sum(vals) + add
        chips = [shapes.die(app, str(sides), str(v), 40) for v in vals]
        if add:
            chips.append(k.text(fmt(add), size=16, weight=ft.FontWeight.BOLD, head=True))
        total_txt.value = str(total)
        model.add_history(c, f"{kind} · {s['name']}", str(total))
        app.save(c)
        out.controls = [title, ft.Row([ft.Row(chips, spacing=6, wrap=True, expand=True), total_txt],
                                      vertical_alignment=ft.CrossAxisAlignment.CENTER)]
        try:
            out.update()
        except Exception:  # pragma: no cover - mimo stránku (testy)
            pass

    btn = k.button(f"Hodit {s['dmg']}", roll, icon=ft.Icons.CASINO_OUTLINED, height=46)
    btn.data = "roll-effect"
    out.controls = [title, btn]
    return k.framed(out, padding=12)


def _show_result(app, c: dict, s: dict, kk: int, parts: str, total: int, diff: int, ok: bool, spent: int,
                 tracked: str = "") -> None:
    from . import dice_shapes as shapes
    k = app.kit
    l = app.look
    col = l.ok if ok else l.bad
    word = "Úspěch" if ok else "Neúspěch"
    verdict = ft.Container(ft.Row([
        shapes.die(app, "10", str(kk), 64),
        ft.Column([k.text(word.upper(), size=12, weight=ft.FontWeight.BOLD, color=col),
                   k.text(s["name"], size=20, weight=ft.FontWeight.BOLD, head=True, max_lines=2),
                   k.muted(f"{parts} = {total} {'>' if ok else '≤'} {diff}", size=13)], spacing=2, expand=True),
    ], spacing=12, vertical_alignment=ft.CrossAxisAlignment.CENTER), padding=14,
        border=ft.Border.all(1, col), border_radius=ft.BorderRadius.all(l.radius), bgcolor=l.card2, data="verdict")
    body: list[ft.Control] = [verdict]
    if ok:
        box = _effect_box(app, c, s)
        if box is not None:
            body.append(box)
        body.append(k.muted(s["note"], size=13))
        if tracked:
            body.append(k.muted(f"Trvání {tracked} se odpočítává v Aktivních účincích.", size=12))
    else:
        body.append(k.muted(("Prosba nebyla vyslyšena" if c["cls"] == "Klerik" else "Kouzlo se nepovedlo")
                            + f". {_resource(c).capitalize()} se spotřebuje i tak.", size=13))
    body.append(ft.Row([ft.Icon(ft.Icons.AUTO_AWESOME, size=15, color=l.mana),
                        k.muted(f"−{spent} {_resource(c)} · zbývá {int(c.get('mana', 0))}", size=13)], spacing=8))

    def done(e):
        app.close_dialog(dlg)
        app.refresh()

    dlg = ft.AlertDialog(
        bgcolor=l.card, content=ft.Container(ft.Column(body, spacing=12, tight=True, scroll=ft.ScrollMode.AUTO),
                                             width=360),
        actions=[ft.FilledButton(content=ft.Text("Hotovo" if ok else "Zavřít"), on_click=done,
                                 style=ft.ButtonStyle(bgcolor=l.accent, color=l.on_accent))],
        scrollable=True, data="spell-result")
    app.open_dialog(dlg)


def cast(app, c: dict, s: dict) -> None:
    from .magic import UNITS, add_active, parse_duration
    app.close_dialog()
    cost = kz.mana_number(s["mana"])
    skill = pov.CAST_SKILL.get(c["cls"], "")
    verb = "Vzývat" if c["cls"] == "Klerik" else "Seslat"

    def do(v):
        spent = max(0, int(v.get("mana") or 0))
        if spent > int(c.get("mana", 0)):
            app.toast(f"Nemáš tolik {_resource(c)}.")
            return
        diff = kz.diff_number(s["diff"]) + (5 if v.get("rush") else 0)
        adv = int({"Nevýhoda −5": -5, "Bez úpravy": 0, "Výhoda +5": 5}.get(v.get("adv"), 0))
        b = bonus_of(c, cast_attr(c))
        lvl = skill_level(c, skill)
        kk = d(10)
        total = kk + b + lvl + adv
        ok = total > diff
        c["mana"] = int(c.get("mana", 0)) - spent
        n = int(v.get("dur") or 0)
        tracked = ""
        if ok and n > 0:
            add_active(c, s["name"], n, v.get("unit") or "kolo")
            tracked = f"{n} × {v.get('unit') or 'kolo'}"
        model.add_history(c, f"{'Prosba' if c['cls'] == 'Klerik' else 'Kouzlo'} {s['name']}",
                          f"{total} – {'Úspěch' if ok else 'Neúspěch'}")
        app.save(c)
        parts = f"k10 {kk} {fmt(b)} {cast_attr(c)} + {skill} {lvl}" + (f" {fmt(adv)}" if adv else "")
        _show_result(app, c, s, kk, parts, total, diff, ok, spent, tracked)

    dn, du = parse_duration(s["dur"])
    app.form(f"{verb}: {s['name']}", [
        ("mana", f"Cena ({s['mana']}) – odečte se předem", cost if cost is not None else 1, "int"),
        ("adv", "Okolnosti", "Bez úpravy", "choice", ["Nevýhoda −5", "Bez úpravy", "Výhoda +5"]),
        ("rush", "Vyrušení (+5 k obtížnosti)", False, "bool"),
        ("dur", "Sledovat trvání – počet (0 = ne)", dn, "int"),
        ("unit", "Jednotka", du, "choice", UNITS),
        ("i", "", "Bez řeči nebo gest Nevýhoda −5, bez obojího −10; zbroj podle kvality (DH s. 93–94). "
                  "Při kouzlení se brání jen Základní obranou.", "info"),
    ], do, save_label=f"{verb} a hodit k10")


def dh_kouzla(app):
    from ..core import Screen

    c = app.char
    k = app.kit
    l = app.look
    cls = c["cls"]
    schools = accessible_schools(c)
    all_schools = kz.schools(cls)
    sel = app.ui.get("dhk_school")
    if sel not in all_schools:
        sel = schools[0] if schools else (all_schools[0] if all_schools else "")
    wiz = cls == "Kouzelník"
    names = set(c.get("dh_spells") or [])

    def toggle(s):
        def h(e):
            lst = c.setdefault("dh_spells", [])
            if s["name"] in lst:
                lst.remove(s["name"])
            elif len(lst) >= wizard_limit(c):
                app.toast(f"Na {c['level']}. úrovni můžeš znát {wizard_limit(c)} kouzel.")
                return
            else:
                lst.append(s["name"])
            app.save(c)
            app.refresh()
        return h

    rows = []
    open_ = sel in schools
    for s in kz.for_class(cls):
        if s["school"] != sel:
            continue
        known = (s["name"] in names) if wiz else open_
        trail = None
        if wiz and open_:
            trail = ft.IconButton(ft.Icons.CHECK_CIRCLE if known else ft.Icons.ADD_CIRCLE_OUTLINE, icon_size=20,
                                  icon_color=l.hi if known else l.muted, on_click=toggle(s),
                                  tooltip="Zapomenout" if known else "Naučit")
        rows.append(k.row_item(s["name"], str(s["mana"]) if len(str(s["mana"])) <= 7 else "",
                               sub=f"obtížnost {s['diff']} · {s['range']} · {s['note']}",
                               badge="UMÍ" if known else None, trailing=trail,
                               on_click=lambda e, s=s, kn=known: spell_dialog(app, c, s, kn)))
    head = (f"Zná {len(names)}/{wizard_limit(c)} kouzel (3 na 1. úrovni, +2 za úroveň)." if wiz else
            "Kouzla dostupných skupin umí automaticky." if cls == "Hraničář" else
            "Prosby dostupných skupin ovládá automaticky (obecné od 2. úrovně, nauky volbou schopnosti).")
    skill = pov.CAST_SKILL.get(cls, "")
    controls = [
        k.muted(f"{head} Sesílání: k10 + {cast_attr(c)} {fmt(bonus_of(c, cast_attr(c)))} + {skill} "
                f"{skill_level(c, skill)} > obtížnost. Zbývá {c.get('mana', 0)} {c.get('mana_name') or 'many'}.",
                size=13),
        k.pills(all_schools, sel, lambda v: app.go("dh_kouzla", dhk_school=v)),
    ]
    if not open_:
        controls.append(k.note(f"Skupina „{sel}“ se otevře zvolením příslušné schopnosti (Schopnosti povolání)."))
    controls.append(k.list_card(rows) if rows else k.empty("Nic."))
    return Screen("Prosby" if cls == "Klerik" else "Kouzla", [column(controls)])


# ============================================================================================== alchymie
def dh_alchymie(app):
    from ..core import Screen

    c = app.char
    k = app.kit
    recs = alch.recipes(chosen(c), c["level"])
    schools = []
    for r in recs:
        if r["school"] not in schools:
            schools.append(r["school"])
    sel = app.ui.get("dha_school")
    if sel not in schools:
        sel = schools[0] if schools else ""
    obr = bonus_of(c, "OBR")
    intb = bonus_of(c, "INT")

    def make(r):
        def h(e):
            need_m = alch.mana_cost(r["mana"])
            need_r = int(r["raw"])
            eff = "Efektivní výroba" in chosen(c)
            if eff:
                need_m, need_r = -(-need_m * 3 // 4), -(-need_r * 3 // 4)

            def do(v):
                m = max(0, int(v.get("mana") or 0))
                raw = max(0, int(v.get("raw") or 0))
                if m > int(c.get("mana", 0)) or raw > int(c.get("raw", 0)):
                    app.toast("Nemáš dost many nebo surovin.")
                    return
                c["mana"] = int(c.get("mana", 0)) - m
                c["raw"] = int(c.get("raw", 0)) - raw
                kk = d(10)
                prec = 5 if "Precizní výroba" in chosen(c) else 0
                total = kk + obr + skill_level(c, "Lučba") + prec
                ok = total > int(r["diff"])
                if ok:
                    c.setdefault("items", []).append(model.item(r["name"], "Lektvar", weight=0.5))
                model.add_history(c, f"Výroba {r['name']}", f"{total} – {'Úspěch' if ok else 'Neúspěch'}")
                app.save(c)
                app.refresh()
                app.toast(f"{r['name']}: k10 {kk} {fmt(obr)} OBR + Lučba {skill_level(c, 'Lučba')}"
                          + (" +5 precizní" if prec else "") + f" = {total} vs {r['diff']} – "
                          + ("hotovo, přidáno do Batohu." if ok else "nepovedlo se (mana i suroviny jsou pryč)."))
            app.form(f"Vyrobit: {r['name']}", [
                ("mana", f"Mana ({r['mana']})", need_m, "int"), ("raw", f"Suroviny ({r['raw']})", need_r, "int"),
                ("i", "", f"Základ: {r['base']} · výroba {r['make']} · trvání {r['dur']} · obtížnost {r['diff']}"
                          + (" · Efektivní výroba: −¼ many a surovin, o ¼ déle" if eff else ""), "info"),
            ], do, save_label="Vyrobit (hod k10)")
        return h

    rows = [k.row_item(r["name"], str(r["diff"]),
                       sub=f"mana {r['mana']} · suroviny {r['raw']} · {r['base']} · {r['note']}",
                       on_click=lambda e, r=r: _dialog(app, r["name"], [
                           k.text(r["note"], size=14),
                           k.muted(f"Mana {r['mana']} · suroviny {r['raw']} · základ {r['base']}", size=13),
                           k.muted(f"Výroba {r['make']} · trvání {r['dur']} · obtížnost {r['diff']}", size=13),
                           k.muted(f"Dračí hlídka s. {r['page']}.", size=12, italic=True)],
                           [("Vyrobit", lambda ev, r=r: (app.close_dialog(), make(r)(ev)))]))
            for r in recs if r["school"] == sel]

    def seeing(e):
        kk = d(10)
        total = kk + intb + skill_level(c, "Vidění many")
        th = alch.seeing_threshold(total)
        app.toast(f"Vidění many: k10 {kk} {fmt(intb)} INT + {skill_level(c, 'Vidění many')} = {total} – " +
                  (f"postřehneš i {th[1]}" if th else "nic nepostřehneš") + ".")

    def distil(e):
        def do(v):
            hours = max(1, min(16, int(v.get("h") or 1)))
            avail = max(0, int(v.get("avail") or 0))
            kk = d(10)
            per = kk + obr + skill_level(c, "Destilace many")
            got = alch.distil(per, hours, avail)
            c["mana"] = int(c.get("mana", 0)) + got
            model.add_history(c, "Destilace many", f"+{got}")
            app.save(c)
            app.refresh()
            app.toast(f"Destilace: k10 {kk} {fmt(obr)} OBR + {skill_level(c, 'Destilace many')} = {per}/h × {hours} h "
                      f"→ +{got} many (nejvýš co je v předmětu).")
        app.form("Destilace many", [("h", "Hodin (nejvýš 16)", 4, "int"),
                                    ("avail", "Many v předmětu (určí PJ)", 100, "int"),
                                    ("i", "", alch.DISTIL_NOTE, "info")], do, save_label="Destilovat")

    controls = [
        k.framed(ft.Row([k.stat("MANA", c.get("mana", 0)), k.stat("SUROVINY", c.get("raw", 0)),
                         k.stat("LUČBA", skill_level(c, "Lučba"))], alignment=ft.MainAxisAlignment.SPACE_AROUND),
                 padding=10),
        ft.Row([k.button("Vidění many", seeing, primary=False, expand=1, height=44),
                k.button("Destilace", distil, primary=False, expand=1, height=44)], spacing=8),
        k.pills(schools, sel, lambda v: app.go("dh_alchymie", dha_school=v)),
        k.list_card(rows) if rows else k.empty("Žádné recepty."),
        k.muted("Výroba: k10 + OBR + Lučba > obtížnost; mana, základ i suroviny se spotřebují i při neúspěchu "
                "(DH s. 66). Obory receptů se otevřou volbou schopnosti.", size=12),
    ]
    return Screen("Alchymie", [column(controls)])


# ============================================================================================== Kostky → Souboj (DH)
def combat_state(app, c: dict, w: dict | None = None) -> tuple[int, int, int, list[str], dict | None]:
    """(úprava útoku, úprava obrany, zranění navíc, popisky, zvolený trik).
    Se zbraní w se přičte i jedna bojová škola (nesčítají se), škola dvou zbraní a bonusy povolání."""
    active = set(app.ui.get("dh_sit") or [])
    uc, oc, names = mech.situation_mods(active, int(app.ui.get("dh_outnum") or 0))
    dmg = 0
    if w is not None:
        ch = chosen(c)
        has_shield = bool(model.equipped(c, "Štít"))
        melee = [x for x in model.equipped(c, "Zbraň") if "střelná" not in pov.weapon_tags(x)]
        other = next((x for x in melee if x is not w and x.get("id") != w.get("id")), None)
        if pov.TWO_WEAPONS in ch and other is not None and "střelná" not in pov.weapon_tags(w):
            # škola boje se dvěma zbraněmi: útočnost, zranění a obrana obou zbraní se sčítají
            uc += int(other.get("attack", 0))
            oc += int(other.get("defense", 0))
            dmg += int(other.get("damage", 0))
            names.append(f"dvě zbraně + {other['name']}")
        else:
            sb = pov.school_bonus(ch, w, has_shield)
            if sb:
                uc += sb[1]
                oc += sb[2]
                names.append(sb[0].replace("Škola boje ", "škola ") + " +1")
        for n, du, do in pov.class_combat_bonus(c["cls"], ch, w, has_shield):
            uc += du
            oc += do
            names.append(f"{n} {fmt(du)}" + (f"/{fmt(do)}" if do != du else ""))
    t = None
    tn = app.ui.get("dh_trick")
    if tn and tn in (c.get("dh_tricks") or []):
        t = pov.get(c["cls"], tn)
    if t:
        uc += int(t["mod"].get("uc", 0))
        oc += int(t["mod"].get("oc", 0))
        dmg += int(t["mod"].get("dmg", 0))
        names.append(f"trik {t['name']}")
    return uc, oc, dmg, names, t


def pay_trick(app, c: dict, t: dict | None) -> str:
    if not t or not t.get("cost"):
        return ""
    cost = int(t["cost"]) if str(t["cost"]).isdigit() else 0
    c["mana"] = max(0, int(c.get("mana", 0)) - cost)
    app.ui["dh_trick"] = None
    return f" · adrenalin −{cost}"


def crit_text(rolls: list[int]) -> str:
    sixes = sum(1 for x in rolls if x == 6)
    n = mech.crit_dice(sixes)
    if not n:
        return ""
    extra = [d(6) for _ in range(n)]
    return f" · KRITICKÝ ÚTOK: {sixes}× šestka → krvácení {sum(extra)} ž/kolo ({roll_expr(extra)}), pokud zasáhne"


def combat_controls(app, c: dict) -> list[ft.Control]:
    k = app.kit
    active = list(app.ui.get("dh_sit") or [])

    def tog(sid):
        def h(e):
            cur = set(app.ui.get("dh_sit") or [])
            cur.symmetric_difference_update({sid})
            app.go("kostky", dh_sit=sorted(cur))
        return h

    chips = [k.pill(name + f" {fmt(du) if du else ''}{'/' + fmt(do) if do else ''}".rstrip(), sid in active, tog(sid))
             for sid, name, du, do, _n in mech.SITUATIONS]
    out = [k.section("Situace", icon=ft.Icons.TUNE),
           ft.Row(chips, wrap=True, spacing=6, run_spacing=6),
           k.stepper(int(app.ui.get("dh_outnum") or 0),
                     lambda e: app.go("kostky", dh_outnum=max(0, int(app.ui.get("dh_outnum") or 0) - 1)),
                     lambda e: app.go("kostky", dh_outnum=min(mech.OUTNUMBERED_MAX,
                                                              int(app.ui.get("dh_outnum") or 0) + 1)),
                     label="Přesila – útočníků navíc", sub="−1 k obraně za každého, nejvýš −3")]
    tricks = [pov.get(c["cls"], n) for n in (c.get("dh_tricks") or [])]
    tricks = [t for t in tricks if t]
    if tricks:
        cur = app.ui.get("dh_trick")
        out += [k.section(f"Bojový trik · adrenalin {c.get('mana', 0)}", icon=ft.Icons.FLASH_ON_OUTLINED),
                ft.Row([k.pill(f"{t['name']} ({t['cost']})", cur == t["name"],
                               lambda e, n=t["name"]: app.go("kostky", dh_trick=None if cur == n else n))
                        for t in tricks], wrap=True, spacing=6, run_spacing=6)]
        if cur:
            t = pov.get(c["cls"], cur)
            if t:
                out.append(k.muted(f"{t['use']}: {t['note']}", size=12))
    ch = chosen(c)
    schools = [n for n in pov.SCHOOL_KIND if n in ch] + ([pov.TWO_WEAPONS] if pov.TWO_WEAPONS in ch else [])
    if schools:
        out.append(k.muted("Bojové školy se přičítají samy podle zbraně – vždy jen jedna (+1), škola dvou zbraní "
                           "sčítá obě zbraně v rukou (DH s. 40–41). Zvládnuto: "
                           + ", ".join(x.replace("Škola boje ", "") for x in schools) + ".", size=12))
    out.append(k.muted(" · ".join(mech.SIT_NOTES[:2]) + f" ({mech.SIT_PAGE})", size=12))
    out.append(k.link("Kritická zranění a další situace", lambda e: _dialog(
        app, "Netradiční situace", [k.muted(mech.CRIT_NOTE, size=13)] + [k.muted("• " + n, size=13)
                                                                          for n in mech.SIT_NOTES]
        + [k.muted(mech.HEAL_NOTE, size=13), k.muted(mech.SIT_PAGE + ", " + mech.CRIT_PAGE, size=12, italic=True)])))
    return out


# ============================================================================================== Kostky → Průzkum (DH)
def explore_tab(app) -> list[ft.Control]:
    c = app.char
    k = app.kit
    l = app.look
    from .dice import _push

    h = float(app.ui.get("dh_fall", 4))
    planned = bool(app.ui.get("dh_jump"))
    n = mech.fall_dice(h, planned)

    def roll_fall(e):
        rolls = mech.roll_k6(n)
        _push(app, f"Pád z {h:g} sáhů", sum(rolls), (f"{n}k6 ({roll_expr(rolls)})" if n else "bez zranění") +
              (" · plánovaný skok" if planned else "") + " · od 6 sáhů možné kritické zranění (PJ)", l.bad, die="6")

    def take_fall(e):
        last = app.ui.get("dice_last") or {}
        try:
            v = int(last.get("value"))
        except (TypeError, ValueError):
            return
        c["hp"] = int(c["hp"]) - v
        model.add_history(c, "Zranění pádem", f"−{v}")
        app.save(c)
        app.refresh()

    def roll_breath(e):
        kk, rounds = mech.breath_rounds(bonus_of(c, "ODO"), skill_level(c, "Výdrž"))
        _push(app, "Zadržení dechu", rounds, f"k10 ({kk}) {fmt(bonus_of(c, 'ODO'))} ODO + Výdrž "
              f"{skill_level(c, 'Výdrž')} kol; pak 1k6, 2k6, 3k6… životů za kolo", l.hi, die="10")

    hungry = bool(app.ui.get("dh_hungry"))
    heavy = bool(app.ui.get("dh_heavy"))
    ratio = model.load_ratio(c) if hasattr(model, "load_ratio") else 0
    mult = max(0, int(ratio) if ratio and ratio > 1 else 0)

    def tire(name, base, phys):
        def hnd(e):
            pts = mech.fatigue_cost(base, phys, hungry, heavy, mult)
            c["fatigue"] = int(c.get("fatigue", 0)) + pts
            model.add_history(c, f"Únava · {name}", f"+{pts}")
            app.save(c)
            app.refresh()
        return hnd

    def rest(pts, label):
        def hnd(e):
            c["fatigue"] = max(0, int(c.get("fatigue", 0)) - pts)
            model.add_history(c, f"Únava · {label}", f"−{pts}")
            app.save(c)
            app.refresh()
        return hnd

    fname, fpen = dh.fatigue_state(int(c.get("fatigue", 0)), c["attrs"])
    fat_btns = [k.button(f"{n_} +{b}{'*' if p else ''}", tire(n_, b, p), primary=False, height=40)
                for n_, b, p in mech.FATIGUE_ACTIONS]
    out = [
        k.section("Pád z výšky", icon=ft.Icons.TRENDING_DOWN),
        k.stepper(f"{h:g} sáhů", lambda e: app.go("kostky", dh_fall=max(0, h - 1)),
                  lambda e: app.go("kostky", dh_fall=h + 1), label="Výška",
                  sub=f"{n}k6 · do 2 sáhů nic, pak za každé 2 sáhy kumulativně ({mech.FALL_PAGE})"),
        k.switch_row("Plánovaný skok (jako o 2 sáhy nižší)", planned, lambda e: app.go("kostky", dh_jump=e.control.value)),
        ft.Row([k.button("Hodit zranění", roll_fall, expand=1, height=44),
                k.button("Odečíst z životů", take_fall, primary=False, expand=1, height=44)], spacing=8),
        k.section("Tonutí a dušení", icon=ft.Icons.WATER),
        k.button("Jak dlouho zadržím dech", roll_breath, primary=False, height=44),
        k.muted(mech.DROWN_NOTE, size=12),
        k.section(f"Únava · {int(c.get('fatigue', 0))} bodů · {fname}", icon=ft.Icons.BEDTIME_OUTLINED),
        k.muted(f"Hranice únavy {dh.fatigue_limit(c['attrs'])} (10 + ODO); unavený −3, zcela vyčerpaný −6.",
                size=12, color=l.bad if fpen else None),
        k.switch_row("Hladový (×2)", hungry, lambda e: app.go("kostky", dh_hungry=e.control.value)),
        k.switch_row("Zbroj bez potřebné síly (+3 u *)", heavy, lambda e: app.go("kostky", dh_heavy=e.control.value)),
        ft.Row(fat_btns, wrap=True, spacing=6, run_spacing=6),
        ft.Row([k.button("Odpočinek 1 h −1", rest(1, "odpočinek"), primary=False, expand=1, height=40),
                k.button("Spánek 8 h −10", rest(10, "spánek"), primary=False, expand=1, height=40)], spacing=8),
        k.muted(mech.FATIGUE_NOTE + f" ({mech.FATIGUE_PAGE})", size=12),
    ]
    return out


def travel_explore(app) -> list[ft.Control]:
    """Pro PJ: rychlost cestování a připomínky k průzkumu podzemí."""
    k = app.kit
    mode = app.ui.get("dh_tmode") or "Pěšky – běžně"
    terr = app.ui.get("dh_terr") or "Cesta"
    speed = mech.travel_speed(mode, terr)
    speed_txt = "nelze" if speed is None else f"{speed:g} mil/h"
    return [
        k.section("Cestování", icon=ft.Icons.HIKING),
        k.pills([m for m, _ in mech.TRAVEL], mode, lambda v: app.go(app.screen, dh_tmode=v)),
        k.pills(mech.TERRAINS, terr, lambda v: app.go(app.screen, dh_terr=v), equal=True),
        k.framed(ft.Row([k.muted(f"{mode} · {terr}", size=13, expand=True),
                         k.text(speed_txt, size=18, weight=ft.FontWeight.BOLD, head=True)]), padding=12),
        k.muted(mech.TRAVEL_NOTE + f" ({mech.TRAVEL_PAGE})", size=12),
        k.section("Průzkum podzemí", icon=ft.Icons.EXPLORE_OUTLINED),
        k.list_card([k.row_item(t, sub=x, on_click=lambda e, t=t, x=x: _dialog(
            app, t, [k.text(x, size=14), k.muted(mech.EXPLORE_PAGE, size=12, italic=True)]))
            for t, x in mech.EXPLORE]),
    ]


# ============================================================================================== krvácení na kartě postavy
def bleed_controls(app, c: dict) -> list[ft.Control]:
    k = app.kit
    l = app.look
    bleed = int(c.get("bleed", 0))

    def add(e):
        def save(v):
            c["bleed"] = int(c.get("bleed", 0)) + max(0, int(v.get("n") or 0))
            app.save(c)
            app.refresh()
        app.form("Kritické zranění", [("n", "Krvácení – životů za kolo (součet k6)", 3, "int"),
                                      ("i", "", mech.CRIT_NOTE, "info")], save, save_label="Přidat")

    def tick(e):
        loss = mech.bleed_tick(int(c["hp"]), int(c.get("bleed", 0)))
        c["hp"] = int(c["hp"]) - loss
        model.add_history(c, "Krvácení", f"−{loss}")
        app.save(c)
        app.refresh()

    def aid(e):
        b = bonus_of(c, "OBR")
        lvl = skill_level(c, "První pomoc")
        kk = d(10)
        total = kk + b + lvl
        ok = total > mech.FIRST_AID_DIFF
        if ok:
            c["bleed"] = 0
        model.add_history(c, "První pomoc", f"{total} – {'ošetřeno' if ok else 'nepovedlo se'}")
        app.save(c)
        app.refresh()
        app.toast(f"První pomoc: k10 {kk} {fmt(b)} OBR + {lvl} = {total} vs {mech.FIRST_AID_DIFF} – " +
                  ("krvácení zastaveno." if ok else "nepovedlo se, zkus to další kolo."))

    if not bleed:
        return [k.link("Kritické zranění (krvácení)…", add)]
    return [k.framed(ft.Column([
        ft.Row([ft.Icon(ft.Icons.WATER_DROP, color=l.bad), k.text(f"Krvácí {bleed} životů za kolo", size=15,
                                                                   weight=ft.FontWeight.BOLD, color=l.bad, expand=True),
                k.link("+", add)]),
        ft.Row([k.button("Další kolo", tick, primary=False, expand=1, height=40),
                k.button("První pomoc (OBR vs 14)", aid, primary=False, expand=1, height=40),
                k.button("Vyléčeno", lambda e: (c.update(bleed=0), app.save(c), app.refresh()), primary=False,
                         expand=1, height=40)], spacing=6),
        k.muted("V bezvědomí nejvýš 2 životy za kolo. Léčivé kouzlo, prosba či lektvar krvácení také zastaví.", size=12),
    ], spacing=8), padding=12)]


# ============================================================================================== Stůl PJ → Dračí hlídka
def pj_dh(app):
    from ..core import Screen
    from .pj import queue
    from .pj_nastroje import _members

    camp = app.camp
    k = app.kit
    trap = app.ui.get("dh_trap") or mech.trap_generate()
    app.ui["dh_trap"] = trap
    res = app.ui.get("dh_trap_res") or {}

    def new(e):
        app.go(app.screen, dh_trap=mech.trap_generate(app.ui.get("dh_trap_lvl")), dh_trap_res=None)

    def ch(dv):
        def h(e):
            trap["danger"] = max(1, int(trap["danger"]) + dv)
            app.refresh()
        return h

    def set_attr(v):
        trap["attr"] = v
        app.refresh()

    def roll(m, sh):
        def h(e):
            attrs = sh.get("attrs") or []
            i = dh.ATTRS.index(trap["attr"])
            val = int(attrs[i]) if i < len(attrs) else 10
            kk, total, ok = mech.trap_roll(dh.bonus(val), int(trap["danger"]))
            name = (m.get("snapshot") or {}).get("name", "?")
            res[name] = (f"k10 {kk} {fmt(dh.bonus(val))} = {total} – " +
                         ("vyhnul se" if ok else "zasažen: " + trap["effect"]))
            app.ui["dh_trap_res"] = res
            queue(app, camp, {"op": "roll", "who": name, "label": f"Past ({trap['name']}, {trap['attr']} vs "
                                                                   f"{trap['danger']})", "result": str(total),
                              "hidden": True})
            app.refresh()
        return h

    rows = []
    for m, sh in _members(camp):
        name = (m.get("snapshot") or {}).get("name", "?")
        rows.append(ft.Row([k.text(name, size=15, weight=ft.FontWeight.BOLD, expand=True),
                            k.button("Hodit", roll(m, sh), primary=False, height=36)]))
        if name in res:
            rows.append(k.muted(res[name], size=12))

    storm = app.ui.get("dh_storm")

    def new_storm(e):
        app.go(app.screen, dh_storm=mech.storm_generate())

    controls = [
        k.section("Pasti", icon=ft.Icons.GPS_FIXED),
        k.pills([x[0] for x in mech.DANGER_LEVELS], app.ui.get("dh_trap_lvl") or "střední",
                lambda v: app.go(app.screen, dh_trap_lvl=v), equal=True),
        k.button("Nová past", new, icon=ft.Icons.CASINO_OUTLINED, height=48),
        k.framed(ft.Column([
            k.text(trap["name"], size=17, weight=ft.FontWeight.BOLD, head=True),
            k.stepper(int(trap["danger"]), ch(-1), ch(1), label="Nebezpečnost", sub=trap["level"]),
            k.pills(dh.ATTRS, trap["attr"], set_attr, equal=True),
            k.muted(f"Při zásahu: {trap['effect']}", size=13),
        ], spacing=8), padding=12),
        k.section("Hod hráčů (skrytě)", icon=ft.Icons.VISIBILITY_OFF_OUTLINED),
        *(rows or [k.empty("V kampani zatím nejsou hráči.")]),
        k.muted(mech.TRAP_NOTE + " Pasti výše jsou příklady pro inspiraci, ne seznam z pravidel. " + mech.TRAP_PAGE,
                size=12),
        k.section("Vichry many", icon=ft.Icons.CYCLONE),
        k.button("Hodit sílu vichru (k10)", new_storm, primary=False, icon=ft.Icons.CASINO_OUTLINED, height=44),
    ]
    if storm:
        controls.append(k.framed(ft.Column([
            k.text(f"{storm['name']} (k10 = {storm['roll']})", size=17, weight=ft.FontWeight.BOLD, head=True),
            k.muted(storm["desc"], size=13), k.muted(f"Nasátí many: {storm['absorb']}", size=13),
            k.muted(f"Kouzla: {storm['effect']}", size=13), k.muted(f"Trvání: {storm['duration']}", size=13),
        ], spacing=4), padding=12))
    controls += [
        k.list_card([k.row_item(n, sub=f"nasátí {a} · {e}") for n, _d, a, e in mech.STORMS]),
        k.muted(mech.STORM_NOTE + " " + mech.STORM_PAGE, size=12),
        *travel_explore(app),
        k.section("Rychlá pravidla", icon=ft.Icons.MENU_BOOK_OUTLINED),
        k.list_card([k.row_item(name, f"{fmt(du) if du else ''} / {fmt(do) if do else ''}", sub=note)
                     for _s, name, du, do, note in mech.SITUATIONS]),
        *[k.muted("• " + n, size=12) for n in mech.SIT_NOTES],
        k.muted(mech.CRIT_NOTE, size=12),
        k.muted(mech.HEAL_NOTE, size=12),
    ]
    return Screen("Dračí hlídka – PJ", [column(controls)])
