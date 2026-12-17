"""Záloha a obnova všech dat (postavy, kampaně PJ, bestiář, nastavení, obrázky) do jednoho souboru JSON."""
from __future__ import annotations

import base64
import json
import time

import flet as ft

from .. import model

FORMAT = 1
REMIND_DAYS = 14


def image_refs(c: dict) -> list[str]:
    refs = [img["ref"] for img in c.get("images", []) if img.get("ref")]
    if c.get("avatar"):
        refs.append(c["avatar"])
    return refs


async def build_backup(app) -> bytes:
    images: dict[str, str] = {}
    for cid in app.order:
        for ref in image_refs(app.chars[cid]):
            data = app.images.get(ref) or await app.store.load_image(ref)
            if data:
                images[ref] = base64.b64encode(data).decode("ascii")
    for cid in app.gm_order:  # připravené mapy PJ (i u zamčených kampaní)
        camp = app.gm[cid]
        for ref in {m.get("ref") for m in camp.get("maps") or []} | set(camp.get("map_refs") or []):
            data = (app.images.get(ref) or await app.store.load_image(ref)) if ref else None
            if data:
                images[ref] = base64.b64encode(data).decode("ascii")
    payload = {
        "app": "denik-dobrodruha", "format": FORMAT, "exported": time.strftime("%Y-%m-%d %H:%M"),
        "order": list(app.order), "chars": [app.chars[cid] for cid in app.order],
        "gm": [app.stored_gm(app.gm[cid]) for cid in app.gm_order],  # poznámky a mapy šifrované
        "bestiary": app.bestiary, "settings": {k: v for k, v in app.settings.items() if k != "last_backup"},
        "images": images,
    }
    return json.dumps(payload, ensure_ascii=False).encode("utf-8")


async def build_char_backup(app, c: dict) -> bytes:
    """Záloha jedné postavy (i s jejími obrázky) – na přenos do jiného zařízení nebo jako pojistka."""
    images: dict[str, str] = {}
    for ref in image_refs(c):
        data = app.images.get(ref) or await app.store.load_image(ref)
        if data:
            images[ref] = base64.b64encode(data).decode("ascii")
    payload = {
        "app": "denik-dobrodruha", "format": FORMAT, "exported": time.strftime("%Y-%m-%d %H:%M"), "single": True,
        "order": [c["id"]], "chars": [c], "gm": [], "bestiary": {}, "settings": {}, "images": images,
    }
    return json.dumps(payload, ensure_ascii=False).encode("utf-8")


def export_char_backup(app, c: dict) -> None:
    async def run():
        raw = await build_char_backup(app, c)
        safe = "".join(ch for ch in c["name"] if ch.isalnum() or ch in " -_").strip().replace(" ", "_") or "postava"
        name = f"{safe}-zaloha-{time.strftime('%Y-%m-%d')}.json"
        try:
            await app.picker.save_file(dialog_title="Uložit zálohu postavy", file_name=name, src_bytes=raw,
                                       file_type=ft.FilePickerFileType.CUSTOM, allowed_extensions=["json"])
        except Exception as ex:  # pragma: no cover - závisí na platformě
            app.toast(f"Zálohu se nepodařilo uložit: {ex}")
            return
        app.toast(f"Záloha postavy {c['name']} je připravená ({max(1, len(raw) // 1024)} kB).")
    app.run(run())


def parse_backup(raw: bytes) -> dict:
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict) or data.get("app") != "denik-dobrodruha" or not isinstance(data.get("chars"), list):
        raise ValueError("Tohle není záloha Deníku dobrodruha.")
    if int(data.get("format", 0)) > FORMAT:
        raise ValueError("Záloha je z novější verze aplikace – nejdřív aplikaci aktualizuj.")
    return data


async def restore(app, data: dict) -> int:
    """Sloučí zálohu s daty v zařízení: postavy se stejným id nahradí, ostatní přidá. Vrací počet postav."""
    remap: dict[str, str] = {}
    for old_ref, b64 in (data.get("images") or {}).items():
        try:
            raw = base64.b64decode(b64)
        except (ValueError, TypeError):
            continue
        new_ref = await app.store.save_image(model.new_id(), raw)
        app.images[new_ref] = raw
        remap[old_ref] = new_ref
    count = 0
    for c in data["chars"]:
        if not isinstance(c, dict) or "id" not in c or "system" not in c:
            continue
        for img in c.get("images", []):
            if img.get("ref") in remap:
                img["ref"] = remap[img["ref"]]
        if c.get("avatar") in remap:
            c["avatar"] = remap[c["avatar"]]
        for n in c.get("notes") or []:
            if n.get("tag") == "Postava":
                n["tag"] = "Osoba"
        app.chars[c["id"]] = c
        if c["id"] not in app.order:
            app.order.append(c["id"])
        await app.store.set_json("char." + c["id"], c)
        count += 1
    await app.store.set_json("order", app.order)
    for camp in data.get("gm") or []:  # kampaně PJ
        if not isinstance(camp, dict) or "id" not in camp or "system" not in camp:
            continue
        for mp in camp.get("maps") or []:
            if mp.get("ref") in remap:
                mp["ref"] = remap[mp["ref"]]
        if camp.get("map_refs"):  # mapy v šifrovaném trezoru: přečíslování se použije po odemčení
            moved = {r: remap[r] for r in camp["map_refs"] if r in remap}
            if moved:
                camp["ref_map"] = {**(camp.get("ref_map") or {}), **moved}
                camp["map_refs"] = [remap.get(r, r) for r in camp["map_refs"]]
        app.gm[camp["id"]] = camp
        app.gm_unlocked.discard(camp["id"])
        app.gm_keys.pop(camp["id"], None)
        if camp["id"] not in app.gm_order:
            app.gm_order.append(camp["id"])
        await app.store.set_json("gm." + camp["id"], camp)
    await app.store.set_json("gm_order", app.gm_order)
    for sys_key, beasts in (data.get("bestiary") or {}).items():
        if sys_key in app.bestiary and isinstance(beasts, list):
            known = {b.get("id") for b in app.bestiary[sys_key]}
            app.bestiary[sys_key] += [b for b in beasts if b.get("id") not in known]
            await app.store.set_json("bestiary." + sys_key, app.bestiary[sys_key])
    for key, val in (data.get("settings") or {}).items():
        if key == "custom_items" and isinstance(val, dict):
            mine = app.settings.setdefault("custom_items", {})
            for sys_key, lst in val.items():
                names = {t.get("name") for t in mine.get(sys_key, [])}
                mine.setdefault(sys_key, []).extend(t for t in lst if t.get("name") not in names)
        elif key not in app.settings:
            app.settings[key] = val
    await app.store.set_json("settings", app.settings)
    return count


def export_backup(app) -> None:
    async def run():
        raw = await build_backup(app)
        name = f"denik-zaloha-{time.strftime('%Y-%m-%d')}.json"
        try:
            await app.picker.save_file(dialog_title="Uložit zálohu", file_name=name, src_bytes=raw,
                                       file_type=ft.FilePickerFileType.CUSTOM, allowed_extensions=["json"])
        except Exception as ex:  # pragma: no cover - závisí na platformě
            app.toast(f"Zálohu se nepodařilo uložit: {ex}")
            return
        app.settings["last_backup"] = time.time()
        app.save(settings=True)
        app.toast(f"Záloha {name} je připravená ({len(raw) // 1024} kB).")
        app.refresh()
    app.run(run())


def import_backup(app) -> None:
    async def run():
        files = await app.picker.pick_files(dialog_title="Vyber zálohu", file_type=ft.FilePickerFileType.CUSTOM,
                                            allowed_extensions=["json"], with_data=True)
        if not files:
            return
        f = files[0]
        raw = getattr(f, "bytes", None)
        if not raw and getattr(f, "path", None):
            with open(f.path, "rb") as fh:
                raw = fh.read()
        try:
            data = parse_backup(raw or b"")
        except (ValueError, UnicodeDecodeError) as ex:
            app.toast(str(ex) if isinstance(ex, ValueError) and "Deník" in str(ex) else "Soubor nejde načíst.")
            return
        n = len(data["chars"])

        def go():
            async def do():
                count = await restore(app, data)
                app.toast(f"Obnoveno {count} postav ze zálohy {data.get('exported', '')}.")
                app.refresh()
            app.run(do())
        if data.get("single") and data["chars"]:
            nm = data["chars"][0].get("name", "?")
            exists = data["chars"][0].get("id") in app.chars
            app.confirm("Obnovit postavu?",
                        f"Záloha postavy {nm} z {data.get('exported', '?')}. " +
                        ("Postava už v zařízení je – přepíše se verzí ze zálohy." if exists else
                         "Postava se přidá mezi tvé postavy."), go, yes_label="Obnovit")
            return
        app.confirm("Obnovit ze zálohy?",
                    f"Záloha z {data.get('exported', '?')} obsahuje {n} postav. Postavy se stejným id se přepíšou "
                    "verzí ze zálohy, ostatní zůstanou.", go, yes_label="Obnovit")
    app.run(run())


def backup_card(app) -> ft.Control:
    """Oddíl Záloha podle návrhu úvodní obrazovky."""
    k = app.kit
    l = app.look
    last = app.settings.get("last_backup")
    if last:
        days = int((time.time() - float(last)) // 86400)
        when = "dnes" if days == 0 else f"před {days} dny" if days > 1 else "včera"
        info = f"Poslední záloha {when}."
    else:
        info = "Zatím žádná záloha."
    warn = bool(app.order) and (not last or time.time() - float(last) > REMIND_DAYS * 86400)
    rows: list[ft.Control] = [k.muted(info + " Vše se ukládá jen v tomto zařízení.", size=13)]
    if warn:
        rows.append(ft.Row([ft.Icon(ft.Icons.WARNING_AMBER, size=16, color=l.warn),
                            k.text("Zálohuj – prohlížeč nebo telefon může data smazat.", size=13, color=l.warn,
                                   expand=True)], spacing=6))
    rows.append(ft.Row([k.button("Zálohovat", lambda e: export_backup(app), primary=False, icon=ft.Icons.DOWNLOAD,
                                 expand=1, height=44),
                        k.button("Obnovit", lambda e: import_backup(app), primary=False, icon=ft.Icons.UPLOAD,
                                 expand=1, height=44)], spacing=8))
    return ft.Column([k.section("Záloha", icon=ft.Icons.DOWNLOAD),
                      k.framed(ft.Column(rows, spacing=10), glow=warn, border_color=l.warn if warn else None)],
                     spacing=8)
