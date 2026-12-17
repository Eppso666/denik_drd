import asyncio
import dataclasses
import os
import sys

import flet as ft
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from app import core  # noqa: E402


class FakePage:
    """Minimální náhrada stránky Flet pro testy bez grafického klienta."""

    def __init__(self, web=False):
        self.views = []
        self.dialogs = []
        self.web = web
        self.title = ""
        self.fonts = {}
        self.theme = self.dark_theme = self.theme_mode = self.bgcolor = None
        self.on_view_pop = None
        self.tasks = []

    def update(self, *a):
        pass

    def show_dialog(self, d):
        self.dialogs.append(d)

    def pop_dialog(self):
        return self.dialogs.pop() if self.dialogs else None

    def run_task(self, fn, *a, **kw):
        self.tasks.append(fn(*a, **kw))


class MemoryStore:
    def __init__(self):
        self.data = {}
        self.imgs = {}

    async def get_json(self, key, default):
        return self.data.get(key, default)

    async def set_json(self, key, value):
        import json
        self.data[key] = json.loads(json.dumps(value))

    async def remove(self, key):
        self.data.pop(key, None)

    async def save_image(self, image_id, data):
        self.imgs[image_id] = data
        return "pref:" + image_id

    async def load_image(self, ref):
        return self.imgs.get(ref[5:])

    async def delete_image(self, ref):
        self.imgs.pop(ref[5:], None)


def drain(page):
    loop = asyncio.new_event_loop()
    try:
        for _ in range(10):
            if not page.tasks:
                break
            tasks, page.tasks = page.tasks, []
            for t in tasks:
                loop.run_until_complete(t)
    finally:
        loop.close()


def walk(ctrl, seen=None):
    """Projde strom ovládacích prvků."""
    if seen is None:
        seen = set()
    if ctrl is None or id(ctrl) in seen:
        return
    if isinstance(ctrl, (list, tuple)):
        for c in ctrl:
            yield from walk(c, seen)
        return
    if not isinstance(ctrl, ft.BaseControl):
        return
    seen.add(id(ctrl))
    yield ctrl
    for f in dataclasses.fields(ctrl):
        if f.name.startswith("_") or f.name in ("parent", "page"):
            continue
        v = getattr(ctrl, f.name, None)
        if isinstance(v, (ft.BaseControl, list, tuple)):
            yield from walk(v, seen)


class Ev:
    def __init__(self, control, value=None):
        self.control = control
        self.data = value


class FakePicker:
    """Výběr souborů bez grafického klienta: nic nevybere."""

    async def pick_files(self, **kw):
        return None

    async def save_file(self, **kw):
        return None


@pytest.fixture
def make_app():
    pages = []

    def _make(web=False):
        page = FakePage(web=web)
        pages.append(page)
        app = core.App(page, set())
        app.store = MemoryStore()
        app.picker = FakePicker()
        # v testech jsou všechny sekce karty postavy rozbalené (sbalování ověřuje test_sbalovaci_sekce)
        from app.ui.character import FOLDED_BY_DEFAULT
        app.settings["folds"] = {key: True for key in FOLDED_BY_DEFAULT}

        async def no_pick(**kw):  # bez grafického klienta není výběr souborů
            return None
        app.pick_image = no_pick
        return app, page
    yield _make
    for page in pages:  # dokončit rozpracované ukládání, ať nezůstanou neočekávané korutiny
        drain(page)


@pytest.fixture(autouse=True)
def _no_network(monkeypatch):
    """Testy nikdy nesahají na skutečný server Supabase."""
    from app import sync

    async def offline(method, url, headers, body):
        raise OSError("offline v testech")
    monkeypatch.setattr(sync, "TRANSPORT", offline)
    monkeypatch.setattr(sync, "SYNC_INTERVAL", None)
