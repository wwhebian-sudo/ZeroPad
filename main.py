#!/usr/bin/env python3
"""ZeroPad - Wireless Mini Stream Deck for M5Stack CardputerZero."""

import argparse
import datetime
import os
import sys
import time

from PIL import Image, ImageTk

from zeropad.client import PadClient
from zeropad.config import Config
from zeropad.gfx import HEIGHT, WIDTH, render_deck
from zeropad.lan_setup import get_local_ip, start_setup_server
from zeropad.theme import THEME_ORDER, get_theme


class ZeroPadApp:
    def __init__(self, server_url: str = "", theme_override: str = "", start_lan: bool = True):
        self.config = Config.load()
        if server_url:
            self.config.server_url = server_url
        if theme_override:
            self.config.theme = theme_override
        self.scene_idx = 0
        self.sel_idx = 0
        self.flash_idx = -1
        self.flash_timer = 0.0
        self.toast_msg = ""
        self.toast_until = 0.0
        self.show_guide = False
        self._guide_auto_shown = False
        self._guide_dismissed = False
        self._start_time = time.time()
        self.local_ip = get_local_ip()
        self._poll_acc = 2.0
        self.client = PadClient(self.config.server_url)
        self.client.on_scenes_update = self._apply_scenes
        if start_lan:
            start_setup_server(8888)

    def _apply_scenes(self, scenes):
        if isinstance(scenes, list) and scenes:
            self.config.scenes = scenes
            if self.scene_idx >= len(scenes):
                self.scene_idx = 0

    def _toast(self, msg: str, dur: float = 1.6):
        self.toast_msg = msg
        self.toast_until = time.time() + dur

    def trigger(self, idx: int):
        keys = self.config.scenes[self.scene_idx]["keys"]
        if not (0 <= idx < len(keys)):
            return
        self.sel_idx = idx
        self.flash_idx = idx
        self.flash_timer = 0.28
        key = keys[idx]
        action = key.get("action", "")
        label = key.get("label", "")
        if action == "__theme__":
            cur = THEME_ORDER.index(self.config.theme) if self.config.theme in THEME_ORDER else 0
            self.config.theme = THEME_ORDER[(cur + 1) % len(THEME_ORDER)]
            self.config.save()
            self._toast(f"主题切换: {get_theme(self.config.theme).name_zh}")
            return
        self.client.trigger_async(action, label, lambda ok, msg: self._toast(msg, 1.4))

    def on_key(self, name: str, ch: str = ""):
        if name == "HELP":
            self.show_guide = not self.show_guide
            if not self.show_guide:
                self._guide_dismissed = True
            return
        if self.show_guide:
            if name in ("OK", "BACK"):
                self.show_guide = False
                self._guide_dismissed = True
            return
        if name == "TAB":
            self.scene_idx = (self.scene_idx + 1) % len(self.config.scenes)
            self.sel_idx = 0
            self._toast(f"场景: {self.config.scenes[self.scene_idx]['name']}", 1.0)
        elif name == "LEFT":
            self.sel_idx = (self.sel_idx - 1) % 10
        elif name == "RIGHT":
            self.sel_idx = (self.sel_idx + 1) % 10
        elif name == "UP":
            self.sel_idx = (self.sel_idx - 5) % 10
        elif name == "DOWN":
            self.sel_idx = (self.sel_idx + 5) % 10
        elif name == "OK":
            self.trigger(self.sel_idx)
        elif name == "NUM" and ch.isdigit():
            n = int(ch)
            self.trigger(9 if n == 0 else n - 1)

    def step(self, dt: float) -> Image.Image:
        if self.flash_timer > 0:
            self.flash_timer = max(0.0, self.flash_timer - dt)
        self._poll_acc += dt
        if self._poll_acc >= 2.0:
            self._poll_acc = 0.0
            self.client.poll_async()
        # Smart auto-popup: if still disconnected 1.5s after launch, show guide once.
        # Auto-dismiss the instant PC connects!
        if self.client.connected:
            if self.show_guide:
                self.show_guide = False
            self._guide_dismissed = False
            self._guide_auto_shown = False
        elif not self._guide_auto_shown and not self._guide_dismissed and (time.time() - self._start_time) >= 1.5:
            self.show_guide = True
            self._guide_auto_shown = True
        msg = self.toast_msg if time.time() < self.toast_until else ""
        return render_deck(
            theme=get_theme(self.config.theme),
            scenes=self.config.scenes,
            scene_idx=self.scene_idx,
            sel_idx=self.sel_idx,
            flash_idx=self.flash_idx,
            flash_alpha=self.flash_timer / 0.28 if self.flash_timer > 0 else 0.0,
            connected=self.client.connected,
            pc_status=self.client.status,
            toast_msg=msg,
            clock_str=datetime.datetime.now().strftime("%H:%M"),
            show_guide=self.show_guide,
            local_ip=self.local_ip,
        )


def render_screenshots(out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    app = ZeroPadApp(start_lan=False)
    shots = [
        ("01_media.png", 0, 0, -1, 0.0, "teal", False),
        ("02_office.png", 1, 4, 4, 0.9, "violet", False),
        ("03_dev.png", 2, 1, -1, 0.0, "mint", False),
        ("04_sys.png", 3, 6, -1, 0.0, "amber", False),
        ("05_guide.png", 0, 0, -1, 0.0, "teal", True),
    ]
    for fn, sc, sel, fl, fa, th, gd in shots:
        img = render_deck(
            theme=get_theme(th),
            scenes=app.config.scenes,
            scene_idx=sc,
            sel_idx=sel,
            flash_idx=fl,
            flash_alpha=fa,
            connected=not gd,
            pc_status={"cpu": 31 if not gd else 0, "ram": 52, "muted": False},
            toast_msg="已触发: 复制 (Ctrl+C)" if fl >= 0 else "",
            clock_str=datetime.datetime.now().strftime("%H:%M"),
            show_guide=gd,
            local_ip="192.168.31.232",
        )
        p = os.path.join(out_dir, fn)
        img.save(p)  # Native 320x170 ready for CardputerZero store!
        print("Saved:", p)


def run_gui(scale: int = 3, server: str = "", theme: str = ""):
    import tkinter as tk
    app = ZeroPadApp(server_url=server, theme_override=theme)
    root = tk.Tk()
    root.title("ZeroPad 零控台 — Mini Stream Deck")
    root.configure(bg="#080C11")
    root.geometry(f"{WIDTH * scale}x{HEIGHT * scale}")
    root.resizable(False, False)
    lbl = tk.Label(root, bd=0, bg="#080C11")
    lbl.pack(expand=True, fill="both")

    def on_tk(e):
        s, c = e.keysym, e.char or ""
        if s == "F12":
            root.destroy(); return
        if s == "Tab": app.on_key("TAB")
        elif s in ("h", "H"): app.on_key("HELP")
        elif s == "Escape": app.on_key("BACK")
        elif s in ("Up", "w", "W", "f", "F"): app.on_key("UP")
        elif s in ("Down", "s", "S", "x", "X"): app.on_key("DOWN")
        elif s in ("Left", "a", "A", "z", "Z"): app.on_key("LEFT")
        elif s in ("Right", "d", "D", "c", "C"): app.on_key("RIGHT")
        elif s in ("Return", "space"): app.on_key("OK")
        elif c.isdigit() and len(c) == 1: app.on_key("NUM", c)

    root.bind("<Key>", on_tk)
    st = {"last": time.time(), "photo": None}

    def loop():
        now = time.time()
        dt = min(0.1, max(0.01, now - st["last"]))
        st["last"] = now
        img = app.step(dt).resize((WIDTH * scale, HEIGHT * scale), Image.NEAREST)
        st["photo"] = ImageTk.PhotoImage(img)
        lbl.configure(image=st["photo"])
        root.after(33, loop)

    loop()
    root.mainloop()


def main():
    p = argparse.ArgumentParser(description="ZeroPad Mini Stream Deck")
    p.add_argument("--scale", type=int, default=3)
    p.add_argument("--fb", action="store_true")
    p.add_argument("--server", type=str, default="")
    p.add_argument("--theme", type=str, default="")
    p.add_argument("--screenshot", type=str, default="")
    args = p.parse_args()

    if args.screenshot:
        render_screenshots(args.screenshot)
        return
    if args.fb or (
        sys.platform.startswith("linux")
        and not os.environ.get("DISPLAY")
        and not os.environ.get("WAYLAND_DISPLAY")
        and os.path.exists("/dev/fb0")
    ):
        from zeropad.fb_backend import run_fb
        run_fb(ZeroPadApp(server_url=args.server, theme_override=args.theme))
        return
    run_gui(scale=max(1, args.scale), server=args.server, theme=args.theme)


if __name__ == "__main__":
    main()
