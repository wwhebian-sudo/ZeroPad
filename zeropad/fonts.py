"""Cross-platform CJK & monospace font loader for ZeroPad."""

import os
from functools import lru_cache
from typing import Optional
from PIL import ImageFont

UI_FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    "/System/Library/Fonts/PingFang.ttc",
]

UI_BOLD_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\msyh.ttc",
]

MONO_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    r"C:\Windows\Fonts\consola.ttf",
    "/System/Library/Fonts/Menlo.ttc",
]


def _pick(paths) -> Optional[str]:
    for p in paths:
        if os.path.exists(p):
            return p
    return None


UI_PATH = _pick(UI_FONT_CANDIDATES)
BOLD_PATH = _pick(UI_BOLD_CANDIDATES) or UI_PATH
MONO_PATH = _pick(MONO_CANDIDATES) or UI_PATH


@lru_cache(maxsize=48)
def get_font(size: int = 10, bold: bool = False, mono: bool = False):
    p = MONO_PATH if mono else (BOLD_PATH if bold else UI_PATH)
    if p:
        try:
            return ImageFont.truetype(p, size=size)
        except Exception:
            pass
    return ImageFont.load_default()
