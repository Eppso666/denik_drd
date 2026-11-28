"""Stůl PJ → Nástroje: Čas a směny, Pasti, Poklady (fáze 8 plánu, PPZ PJ s. 109, 115–129)."""
from __future__ import annotations

import random

import flet as ft

from .. import model
from ..rules import drd, drd_nastroje as nt
from .kit import column
from .pj_povolani import _card, _num, _result, _table


def _members(camp) -> list[tuple[dict, dict]]:
    from .pj import players
    return [(m, (camp.get("sheets") or {}).get(m["user_id"]) or {}) for m in players(camp)]


# =============================================================================================== Čas
def pj_cas(app):
    from ..core import Screen

    camp = app.camp
    k = app.kit
    l = app.look
    clock = camp.setdefault("clock", {"min": 8 * 60, "effects": []})
    now = float(clock.get("min", 0))
    effects = clock.setdefault("effects", [])

    def step(minutes):
        def h(e):
            before = float(clock["min"])
            clock["min"] = before + minutes
            ended = [x for x in effects if before < x["end"] <= clock["min"]]
            app.save_gm(camp)
            app.refresh()
            if ended:
                app.toast("Skončilo: " + ", ".join(x["name"] for x in ended))
        return h

    def add_effect(e):
        def save(v):
            name = str(v.get("name") or "").strip()
            n = max(1, int(v.get("n") or 1))
            unit = dict(nt.DURATIONS).get(v.get("unit"), 10)
            if name:
                effects.append({"id": model.new_id(), "name": name, "who": str(v.get("who") or "").strip(),
                                "end": float(clock["min"]) + n * unit})
                app.save_gm(camp)
                app.refresh()
        app.form("Nový účinek", [("name", "Co (kouzlo, lektvar, pochodeň…)", "", "text"),
                                 ("who", "Na kom", "", "text"), ("n", "Trvání – počet", 1, "int"),
                                 ("unit", "Jednotka", "1 směna", "choice", [u for u, _ in nt.DURATIONS])],
                 save, save_label="Přidat")

    def remove(x):
        def h(e):
            effects.remove(x)
            app.save_gm(camp)
            app.refresh()
        return h

    active = sorted([x for x in effects if x["end"] > now], key=lambda x: x["end"])
    done = [x for x in effects if x["end"] <= now]
    rows = [ft.Row([ft.Column([k.text(x["name"], size=15, weight=ft.FontWeight.BOLD),
                               k.muted((x["who"] + " · " if x.get("who") else "") + "zbývá " + nt.fmt_left(x["end"] - now),
                                       size=12)], spacing=2, expand=True),
                    ft.IconButton(ft.Icons.CLOSE, on_click=remove(x), icon_color=l.muted, tooltip="Odebrat")])
            for x in active]
    controls = [
        k.framed(ft.Column([
            k.text(nt.fmt_time(now), size=26, weight=ft.FontWeight.BOLD, head=True, align=ft.TextAlign.CENTER),
            k.muted(f"směna {int(now // 10) + 1} · 1 minuta = 6 kol, 1 směna = 10 minut", size=12,
                    align=ft.TextAlign.CENTER),
            ft.Row([k.pill(lbl, False, step(v), expand=1) for lbl, v in nt.STEPS[:3]], spacing=6),
            ft.Row([k.pill(lbl, False, step(v), expand=1) for lbl, v in nt.STEPS[3:]], spacing=6),
        ], spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH), glow=True),
        k.section("Aktivní účinky", icon=ft.Icons.AUTO_AWESOME, trailing=k.link("Přidat", add_effect)),
        *(rows or [k.empty("Žádné běžící kouzlo ani lektvar.")]),
    ]
    if done:
        def clear(e):
            clock["effects"] = [x for x in effects if x["end"] > now]
            app.save_gm(camp)
            app.refresh()
        controls += [k.muted("Skončilo: " + ", ".join(x["name"] for x in done[-6:]), size=12),
                     ft.TextButton("Smazat skončené", on_click=clear)]
    controls.append(k.muted("Hlídej čas kvůli únavě, světlu, dni a noci; postavy zvenku nepoznají, kolik je hodin. "
                            f"({nt.TIME_PAGE})", size=12))
    return Screen("Čas a směny", [column(controls)])


# =============================================================================================== Pasti
def pj_pasti(app):
    from ..core import Screen
    from .pj import queue

    camp = app.camp
    k = app.kit
    trap = app.ui.get("trap") or nt.trap_generate()
    app.ui["trap"] = trap
    danger = int(trap["danger"])
    attr = trap["attr"]

    def new(e):
        app.go(app.screen, trap=nt.trap_generate(level=app.ui.get("trap_lvl")), trap_res=None)

    def set_attr(v):
        trap["attr"] = v
        app.refresh()

    def ch(d):
        def h(e):
            trap["danger"] = max(1, danger + d)
            app.refresh()
        return h

    members = _members(camp)
    res = app.ui.get("trap_res") or {}

    def roll(m, sh):
        def h(e):
            attrs = sh.get("attrs") or []
            i = nt.ATTRS.index(attr)
            val = int(attrs[i]) if i < len(attrs) else 10
            kk, total, ok = nt.trap_roll(val, danger)
            name = (m.get("snapshot") or {}).get("name", "?")
            res[name] = f"k10 {kk} {drd.bonus(val):+d} = {total} – " + ("štěstí" if ok else "smůla: " + trap["effect"])
            app.ui["trap_res"] = res
            queue(app, camp, {"op": "roll", "who": name, "label": f"Past ({trap['name']}, {attr} ~ {danger})",
                              "result": str(total), "hidden": True})
            app.refresh()
        return h

    rows = []
    for m, sh in members:
        name = (m.get("snapshot") or {}).get("name", "?")
        rows.append(ft.Row([k.text(name, size=15, weight=ft.FontWeight.BOLD, expand=True),
                            k.button("Hodit", roll(m, sh), primary=False, height=36)]))
        if name in res:
            rows.append(k.muted(res[name], size=12))
    controls = [
        k.pills([x[0] for x in nt.DANGER_LEVELS], app.ui.get("trap_lvl") or "střední",
                lambda v: app.go(app.screen, trap_lvl=v), equal=True),
        k.button("Nová past", new, icon=ft.Icons.CASINO_OUTLINED, height=48),
        _card(app, trap["name"], [
            k.muted(trap["note"], size=13),
            k.stepper(danger, ch(-1), ch(1), label="Nebezpečnost", sub=f"úroveň {trap['level']}"),
            k.muted("Hod na vlastnost", size=12),
            k.pills(nt.ATTRS, attr, set_attr, equal=True),
            k.muted(f"Při smůle: {trap['effect']}", size=13),
        ], nt.TRAP_PAGE),
        k.section("Hod hráčů (skrytě)", icon=ft.Icons.VISIBILITY_OFF_OUTLINED),
        *(rows or [k.empty("V kampani zatím nejsou hráči.")]),
        k.muted(nt.TRAP_NOTE, size=12),
        _card(app, "Druhy pastí", _table(app, [(n, f"{a} · {eff}") for n, a, eff, _ in nt.TRAPS])),
    ]
    return Screen("Pasti", [column(controls)])


# =============================================================================================== Poklady
def pj_poklady(app):
    from ..core import Screen
    from .pj import queue

    camp = app.camp
    k = app.kit
    value = int(app.ui.get("tr_value", 200))
    t = app.ui.get("treasure")

    def gen(e):
        app.go(app.screen, treasure=nt.treasure_generate(value, magic=bool(app.ui.get("tr_magic"))), tr_sent=None)

    members = _members(camp)

    def send(m):
        def h(e):
            if not t:
                return
            items = [{"name": g["name"], "qty": 1, "weight": 0.1, "category": "Ostatní"} for g in t["gems"]]
            items += [{"name": j["name"], "qty": 1, "weight": 0, "category": "Ostatní"} for j in t["jewels"]]
            payload = {"money": t["coins"], "items": items, "reason": "poklad"}
            queue(app, camp, {"op": "adjust", "uid": m["user_id"], "payload": payload})
            app.go(app.screen, tr_sent=(m.get("snapshot") or {}).get("name"))
        return h

    controls = [
        _num(app, "tr_value", 200, "Hodnota pokladu (zl)", step=50, lo=10, hi=100000),
        app.kit.switch_row("Včetně kouzelného předmětu", bool(app.ui.get("tr_magic")),
                           lambda e: app.go(app.screen, tr_magic=bool(e.control.value))),
        k.button("Vytvořit poklad", gen, icon=ft.Icons.DIAMOND_OUTLINED, height=48),
    ]
    if t:
        c = t["coins"]
        body = [k.text(f"Mince: {c['zl']} zl, {c['st']} st, {c['md']} md", size=15, weight=ft.FontWeight.BOLD)]
        body += [k.muted(f"• {j['name']} – {j['price']} zl ({j['weight']})", size=13) for j in t["jewels"]]
        body += [k.muted(f"• {g['name']} – {g['price']:g} zl  [PJ: {g['real']}]", size=13) for g in t["gems"]]
        if t.get("magic"):
            body.append(k.text("Kouzelný předmět: " + ("PROKLETÝ (1–2 na k6)" if t["magic"]["cursed"] else "v pořádku"),
                               size=14, weight=ft.FontWeight.BOLD,
                               color=app.look.bad if t["magic"]["cursed"] else app.look.ok))
        body.append(k.muted(f"Celkem asi {nt.treasure_total(t):.0f} zl. Hráčům drahokamy jen popiš (barva), jméno kamene "
                            "vidíš jen ty.", size=12))
        controls.append(_card(app, "Poklad", body, nt.TREASURE_PAGE))
        if members:
            controls.append(k.section("Dát do batohu", icon=ft.Icons.BACKPACK_OUTLINED))
            controls += [ft.Row([k.text((m.get("snapshot") or {}).get("name", "?"), size=15, expand=True),
                                 k.button("Předat", send(m), primary=False, height=36)]) for m, _sh in members]
            if app.ui.get("tr_sent"):
                controls.append(k.muted(f"Předáno: {app.ui['tr_sent']} (propíše se při jeho synchronizaci).", size=12))
    controls += [
        _card(app, "Šperky", _table(app, [(n, f"{lo}–{hi} zl · {w}") for n, lo, hi, w in nt.JEWELS])),
        _card(app, "Drahokamy (opracované)", _table(app, [(f"{s} {c}", f"{v:g} zl") for s, c, v in nt.GEMS])
              + [k.muted("Neopracované asi desetkrát levnější. Ceny jen přibližné.", size=12)]),
        k.muted(nt.TREASURE_NOTES, size=12),
    ]
    return Screen("Poklady", [column(controls)])


_ = (random, _result)
