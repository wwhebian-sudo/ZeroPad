"""Native /dev/fb0 (RGB565) + tca8418c evdev backend for CardputerZero."""

import array
import fcntl
import mmap
import os
import re
import select
import signal
import struct
import time
from typing import List, Optional, Tuple
from PIL import Image
from .gfx import HEIGHT, WIDTH

EV_KEY = 1
KEY_MAP = {
    1: ("BACK", ""),
    14: ("BACK", ""),
    16: ("BACK", "q"),
    15: ("TAB", ""),
    35: ("HELP", "h"),
    28: ("OK", ""),
    96: ("OK", ""),
    57: ("OK", " "),
    # Official CardputerZero arrow keys (both Fn+arrow and bare F/Z/X/C!)
    103: ("UP", ""), 33: ("UP", "f"),
    108: ("DOWN", ""), 45: ("DOWN", "x"),
    105: ("LEFT", ""), 44: ("LEFT", "z"),
    106: ("RIGHT", ""), 46: ("RIGHT", "c"),
    # USB keyboard fallback
    17: ("UP", "w"), 31: ("DOWN", "s"), 30: ("LEFT", "a"), 32: ("RIGHT", "d"),
    # Instant trigger keys 1..9, 0
    2: ("NUM", "1"), 3: ("NUM", "2"), 4: ("NUM", "3"), 5: ("NUM", "4"), 6: ("NUM", "5"),
    7: ("NUM", "6"), 8: ("NUM", "7"), 9: ("NUM", "8"), 10: ("NUM", "9"), 11: ("NUM", "0"),
}

_EVT_FMT = "llHHI"
_EVT_SIZE = struct.calcsize(_EVT_FMT)


try:
    import numpy as _np
    _HAS_NP = True
except Exception:
    _HAS_NP = False


def _rgb565(img: Image.Image) -> bytes:
    if img.size != (WIDTH, HEIGHT):
        img = img.resize((WIDTH, HEIGHT), Image.NEAREST)
    if _HAS_NP:
        arr = _np.asarray(img.convert("RGB"), dtype=_np.uint16)
        v = ((arr[:, :, 0] & 0xF8) << 8) | ((arr[:, :, 1] & 0xFC) << 3) | (arr[:, :, 2] >> 3)
        return v.tobytes()
    raw = img.convert("RGB").tobytes()
    out = array.array("H", [0]) * (WIDTH * HEIGHT)
    j = 0
    for i in range(0, len(raw), 3):
        out[j] = ((raw[i] & 0xF8) << 8) | ((raw[i + 1] & 0xFC) << 3) | (raw[i + 2] >> 3)
        j += 1
    return out.tobytes()


def _find_kbd() -> List[str]:
    found = []
    try:
        blocks = open("/proc/bus/input/devices", "r", errors="ignore").read().split("\n\n")
        for b in blocks:
            if "tca8418" in b.lower() or "cardputer" in b.lower():
                m = re.search(r"event(\d+)", b)
                if m and os.path.exists(f"/dev/input/event{m.group(1)}"):
                    found.append(f"/dev/input/event{m.group(1)}")
    except Exception:
        pass
    return found


def run_fb(app, fb_path: str = "/dev/fb0", fps: int = 15) -> None:
    running = {"ok": True}
    signal.signal(signal.SIGINT, lambda *_: running.__setitem__("ok", False))
    signal.signal(signal.SIGTERM, lambda *_: running.__setitem__("ok", False))

    fb_fd = os.open(fb_path, os.O_RDWR)
    fb_size = WIDTH * HEIGHT * 2
    try:
        fi = fcntl.ioctl(fb_fd, 0x4602, b"\x00" * 80)
        line_len = struct.unpack_from("I", fi, 48)[0]
        fb_size = line_len * HEIGHT
    except Exception:
        pass
    fb_map: Optional[mmap.mmap] = None
    try:
        fb_map = mmap.mmap(fb_fd, fb_size, mmap.MAP_SHARED, mmap.PROT_WRITE | mmap.PROT_READ)
    except Exception:
        pass

    kfds = []
    for p in _find_kbd():
        try:
            kfds.append(os.open(p, os.O_RDONLY | os.O_NONBLOCK))
        except Exception:
            pass

    last = time.time()
    last_draw = 0.0
    dirty = True
    try:
        while running["ok"]:
            # Wait up to 30ms for an immediate evdev keypress (<1ms wake latency!)
            wait_t = 0.02 if getattr(app, "flash_timer", 0.0) > 0 else 0.08
            if kfds:
                rlist, _, _ = select.select(kfds, [], [], wait_t)
                for fd in rlist:
                    try:
                        while True:
                            buf = os.read(fd, _EVT_SIZE)
                            if len(buf) < _EVT_SIZE:
                                break
                            _, _, et, code, val = struct.unpack(_EVT_FMT, buf)
                            if et == EV_KEY and val == 1 and code in KEY_MAP:
                                name, ch = KEY_MAP[code]
                                if name == "BACK":
                                    if getattr(app, "show_guide", False):
                                        app.show_guide = False
                                        dirty = True
                                        continue
                                    running["ok"] = False
                                    break
                                app.on_key(name, ch)
                                dirty = True
                    except BlockingIOError:
                        pass
            else:
                time.sleep(wait_t)
            if not running["ok"]:
                break

            now = time.time()
            dt = min(0.2, max(0.01, now - last))
            last = now
            animating = getattr(app, "flash_timer", 0.0) > 0
            periodic = (now - last_draw) >= 0.45

            if dirty or animating or periodic:
                data = _rgb565(app.step(dt))
                if fb_map is not None:
                    fb_map.seek(0)
                    fb_map.write(data[:fb_size])
                else:
                    os.lseek(fb_fd, 0, os.SEEK_SET)
                    os.write(fb_fd, data[:fb_size])
                dirty = False
                last_draw = now
    finally:
        for fd in kfds:
            os.close(fd)
        if fb_map is not None:
            fb_map.close()
        os.close(fb_fd)
