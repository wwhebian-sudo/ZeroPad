"""4 original high-contrast themes for ZeroPad Stream Deck."""

from dataclasses import dataclass
from typing import Dict, List, Tuple

RGB = Tuple[int, int, int]


@dataclass(frozen=True)
class Theme:
    id: str
    name_zh: str
    bg: RGB
    bg_bar: RGB
    card: RGB
    card_hi: RGB
    border: RGB
    accent: RGB
    accent2: RGB
    text: RGB
    text_dim: RGB
    ok: RGB
    warn: RGB
    err: RGB


THEMES: Dict[str, Theme] = {
    "teal": Theme(
        id="teal", name_zh="青锋",
        bg=(8, 12, 17), bg_bar=(12, 18, 25),
        card=(16, 25, 34), card_hi=(24, 42, 54),
        border=(34, 54, 68), accent=(32, 218, 198), accent2=(116, 152, 255),
        text=(240, 248, 250), text_dim=(136, 160, 172),
        ok=(64, 224, 152), warn=(248, 194, 72), err=(244, 96, 112),
    ),
    "amber": Theme(
        id="amber", name_zh="琥珀",
        bg=(15, 11, 8), bg_bar=(22, 16, 12),
        card=(30, 23, 17), card_hi=(46, 34, 22),
        border=(70, 52, 34), accent=(248, 176, 56), accent2=(255, 112, 92),
        text=(252, 244, 228), text_dim=(178, 158, 130),
        ok=(138, 218, 116), warn=(252, 204, 72), err=(244, 102, 86),
    ),
    "violet": Theme(
        id="violet", name_zh="霓紫",
        bg=(11, 9, 19), bg_bar=(17, 14, 30),
        card=(25, 20, 42), card_hi=(40, 30, 66),
        border=(60, 46, 94), accent=(168, 112, 255), accent2=(255, 104, 182),
        text=(244, 240, 255), text_dim=(162, 152, 196),
        ok=(84, 226, 182), warn=(250, 194, 92), err=(252, 96, 136),
    ),
    "mint": Theme(
        id="mint", name_zh="霜绿",
        bg=(9, 15, 12), bg_bar=(14, 22, 18),
        card=(19, 30, 24), card_hi=(28, 46, 36),
        border=(40, 68, 54), accent=(92, 222, 148), accent2=(88, 196, 240),
        text=(234, 246, 239), text_dim=(144, 176, 158),
        ok=(106, 232, 162), warn=(240, 198, 86), err=(244, 102, 112),
    ),
}

THEME_ORDER: List[str] = ["teal", "amber", "violet", "mint"]


def get_theme(theme_id: str) -> Theme:
    return THEMES.get(theme_id, THEMES["teal"])
