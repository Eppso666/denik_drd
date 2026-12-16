"""Rozcestník obrazovek."""
from __future__ import annotations

from . import catalog, character, dh_ui, dice, druzina, inventory, journal, magic, pj, pj_experti, pj_nastroje, pj_povolani, start

BUILDERS = {
    "uvod": start.uvod,
    "start": start.start,
    "doupe": start.doupe,
    "generator": start.generator,
    "postava": character.postava,
    "postup": character.postup,
    "dovednosti": character.dovednosti,
    "batoh": inventory.batoh,
    "kostky": dice.kostky,
    "denik": journal.denik,
    "kouzla": magic.kouzla,
    "obor": magic.obor,
    "alchymie": magic.alchymie,
    "dh_povolani": dh_ui.dh_povolani,
    "dh_kouzla": dh_ui.dh_kouzla,
    "dh_alchymie": dh_ui.dh_alchymie,
    "pj_dh": dh_ui.pj_dh,
    "druzina": druzina.druzina,
    "katalog": catalog.katalog,
    "pj_kampan": pj.pj_kampan,
    "pj_souboj": pj.pj_souboj,
    "pj_bestiar": pj.pj_bestiar,
    "pj_nastroje": pj.pj_nastroje,
    "pj_poznamky": pj.pj_poznamky,
    "pj_povolani": pj_povolani.pj_povolani,
    "pj_experti": pj_experti.pj_experti,
    "pj_cas": pj_nastroje.pj_cas,
    "pj_pasti": pj_nastroje.pj_pasti,
    "pj_poklady": pj_nastroje.pj_poklady,
}


def build(app):
    if app.screen not in BUILDERS:  # např. Bestiář hráče už není – zůstal jen Pánovi jeskyně
        app.screen = "postava" if app.char else "start"
    if app.screen.startswith("pj_"):
        # Stůl PJ jen pro otevřenou kampaň, jejíž heslo bylo v tomto spuštění zadáno
        if app.camp is None or app.gm_active not in app.gm_unlocked:
            app.gm_active = None
            app.screen = "doupe"
    elif app.screen not in ("uvod", "start", "doupe", "generator") and app.char is None:
        app.screen = "start"
    return BUILDERS[app.screen](app)
