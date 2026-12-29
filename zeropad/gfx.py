"""Crisp 320x170 Stream Deck card renderer & vector icon library for ZeroPad."""

import math
from typing import List, Tuple
from PIL import Image, ImageDraw
from .fonts import get_font
from .theme import RGB, Theme

WIDTH = 320
HEIGHT = 170
TOP_H = 22
BOT_H = 18


def blend(c1: RGB, c2: RGB, t: float) -> RGB:
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def draw_key_icon(draw: ImageDraw.ImageDraw, kind: str, cx: int, cy: int, color: RGB, size: int = 18) -> None:
    r = size // 2
    if kind == "play":
        draw.polygon([(cx - r + 3, cy - r + 2), (cx + r - 1, cy), (cx - r + 3, cy + r - 2)], fill=color)
    elif kind == "stop":
        draw.rounded_rectangle((cx - r + 3, cy - r + 3, cx + r - 3, cy + r - 3), radius=2, fill=color)
    elif kind == "prev":
        draw.rectangle((cx - r + 2, cy - r + 3, cx - r + 4, cy + r - 3), fill=color)
        draw.polygon([(cx + r - 2, cy - r + 3), (cx - 2, cy), (cx + r - 2, cy + r - 3)], fill=color)
    elif kind == "next":
        draw.rectangle((cx + r - 4, cy - r + 3, cx + r - 2, cy + r - 3), fill=color)
        draw.polygon([(cx - r + 2, cy - r + 3), (cx + 2, cy), (cx - r + 2, cy + r - 3)], fill=color)
    elif kind == "rew":
        draw.polygon([(cx, cy - r + 3), (cx - r + 1, cy), (cx, cy + r - 3)], fill=color)
        draw.polygon([(cx + r - 1, cy - r + 3), (cx, cy), (cx + r - 1, cy + r - 3)], fill=color)
    elif kind == "fwd":
        draw.polygon([(cx - r + 1, cy - r + 3), (cx, cy), (cx - r + 1, cy + r - 3)], fill=color)
        draw.polygon([(cx, cy - r + 3), (cx + r - 1, cy), (cx, cy + r - 3)], fill=color)
    elif kind in ("vol_up", "vol_dn", "mute"):
        draw.polygon([(cx - r + 1, cy - 3), (cx - 3, cy - 3), (cx + 1, cy - 7), (cx + 1, cy + 7), (cx - 3, cy + 3), (cx - r + 1, cy + 3)], fill=color)
        if kind == "vol_up":
            draw.arc((cx - 1, cy - 5, cx + 6, cy + 5), 300, 60, fill=color, width=2)
            draw.arc((cx - 2, cy - 8, cx + 9, cy + 8), 305, 55, fill=color, width=1)
        elif kind == "vol_dn":
            draw.arc((cx - 1, cy - 5, cx + 6, cy + 5), 300, 60, fill=color, width=2)
        else:
            draw.line([(cx + 3, cy - 4), (cx + 8, cy + 4)], fill=color, width=2)
            draw.line([(cx + 8, cy - 4), (cx + 3, cy + 4)], fill=color, width=2)
    elif kind == "full":
        s = r - 2
        for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            draw.line([(cx + sx * s, cy + sy * s), (cx + sx * (s - 4), cy + sy * s)], fill=color, width=2)
            draw.line([(cx + sx * s, cy + sy * s), (cx + sx * s, cy + sy * (s - 4))], fill=color, width=2)
    elif kind == "shot":
        draw.rounded_rectangle((cx - r + 1, cy - r + 4, cx + r - 1, cy + r - 1), radius=2, outline=color, width=2)
        draw.ellipse((cx - 3, cy - 2, cx + 3, cy + 4), outline=color, width=2)
        draw.rectangle((cx - 3, cy - r + 1, cx + 3, cy - r + 4), fill=color)
    elif kind == "copy":
        draw.rectangle((cx - 5, cy - 7, cx + 2, cy + 3), outline=color, width=1)
        draw.rectangle((cx - 2, cy - 3, cx + 6, cy + 7), fill=color)
    elif kind == "paste":
        draw.rounded_rectangle((cx - 6, cy - 6, cx + 6, cy + 7), radius=2, outline=color, width=2)
        draw.rectangle((cx - 3, cy - 8, cx + 3, cy - 4), fill=color)
    elif kind == "undo":
        draw.arc((cx - 6, cy - 4, cx + 6, cy + 8), 200, 30, fill=color, width=2)
        draw.polygon([(cx - 8, cy - 2), (cx - 2, cy - 6), (cx - 2, cy + 2)], fill=color)
    elif kind == "save":
        draw.rounded_rectangle((cx - 7, cy - 7, cx + 7, cy + 7), radius=2, outline=color, width=2)
        draw.rectangle((cx - 3, cy - 7, cx + 3, cy - 2), fill=color)
        draw.rectangle((cx - 4, cy + 2, cx + 4, cy + 7), outline=color, width=1)
    elif kind == "lock":
        draw.arc((cx - 4, cy - 8, cx + 4, cy), 180, 360, fill=color, width=2)
        draw.rounded_rectangle((cx - 6, cy - 2, cx + 6, cy + 7), radius=2, fill=color)
    elif kind == "desk":
        draw.rounded_rectangle((cx - 8, cy - 6, cx + 8, cy + 4), radius=2, outline=color, width=2)
        draw.line([(cx - 4, cy + 7), (cx + 4, cy + 7)], fill=color, width=2)
        draw.line([(cx, cy + 4), (cx, cy + 7)], fill=color, width=2)
    elif kind == "term":
        draw.rounded_rectangle((cx - 8, cy - 6, cx + 8, cy + 6), radius=2, outline=color, width=2)
        draw.line([(cx - 5, cy - 3), (cx - 1, cy), (cx - 5, cy + 3)], fill=color, width=2)
        draw.line([(cx + 1, cy + 3), (cx + 5, cy + 3)], fill=color, width=2)
    elif kind == "code":
        draw.line([(cx - 3, cy - 5), (cx - 8, cy), (cx - 3, cy + 5)], fill=color, width=2)
        draw.line([(cx + 3, cy - 5), (cx + 8, cy), (cx + 3, cy + 5)], fill=color, width=2)
        draw.line([(cx + 1, cy - 6), (cx - 1, cy + 6)], fill=color, width=1)
    elif kind == "bug":
        draw.ellipse((cx - 4, cy - 4, cx + 4, cy + 6), fill=color)
        draw.line([(cx - 7, cy - 2), (cx + 7, cy - 2)], fill=color, width=1)
        draw.line([(cx - 7, cy + 3), (cx + 7, cy + 3)], fill=color, width=1)
        draw.ellipse((cx - 2, cy - 7, cx + 2, cy - 3), fill=color)
    elif kind == "spark":
        draw.polygon([(cx, cy - 8), (cx + 2, cy - 2), (cx + 8, cy), (cx + 2, cy + 2), (cx, cy + 8), (cx - 2, cy + 2), (cx - 8, cy), (cx - 2, cy - 2)], fill=color)
    elif kind == "search":
        draw.ellipse((cx - 6, cy - 6, cx + 3, cy + 3), outline=color, width=2)
        draw.line([(cx + 2, cy + 2), (cx + 7, cy + 7)], fill=color, width=2)
    elif kind == "hash":
        draw.line([(cx - 3, cy - 7), (cx - 5, cy + 7)], fill=color, width=2)
        draw.line([(cx + 4, cy - 7), (cx + 2, cy + 7)], fill=color, width=2)
        draw.line([(cx - 7, cy - 2), (cx + 7, cy - 2)], fill=color, width=2)
        draw.line([(cx - 7, cy + 3), (cx + 7, cy + 3)], fill=color, width=2)
    elif kind == "cmd":
        draw.rounded_rectangle((cx - 7, cy - 7, cx + 7, cy + 7), radius=2, outline=color, width=2)
        draw.line([(cx - 4, cy), (cx + 4, cy)], fill=color, width=2)
        draw.line([(cx, cy - 4), (cx, cy + 4)], fill=color, width=2)
    elif kind == "cpu":
        draw.rounded_rectangle((cx - 5, cy - 5, cx + 5, cy + 5), radius=1, outline=color, width=2)
        for o in (-3, 0, 3):
            draw.line([(cx + o, cy - 8), (cx + o, cy - 5)], fill=color)
            draw.line([(cx + o, cy + 5), (cx + o, cy + 8)], fill=color)
            draw.line([(cx - 8, cy + o), (cx - 5, cy + o)], fill=color)
            draw.line([(cx + 5, cy + o), (cx + 8, cy + o)], fill=color)
    elif kind == "gear":
        draw.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), outline=color, width=2)
        for k in range(6):
            a = k * math.pi / 3
            draw.line([(cx + int(math.cos(a) * 4), cy + int(math.sin(a) * 4)),
                       (cx + int(math.cos(a) * 8), cy + int(math.sin(a) * 8))], fill=color, width=2)
    elif kind == "folder":
        draw.polygon([(cx - 8, cy - 5), (cx - 1, cy - 5), (cx + 1, cy - 2), (cx + 8, cy - 2), (cx + 8, cy + 6), (cx - 8, cy + 6)], fill=color)
    elif kind == "globe":
        draw.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), outline=color, width=2)
        draw.ellipse((cx - 3, cy - 7, cx + 3, cy + 7), outline=color, width=1)
        draw.line([(cx - 7, cy), (cx + 7, cy)], fill=color, width=1)
    elif kind == "calc":
        draw.rounded_rectangle((cx - 6, cy - 7, cx + 6, cy + 7), radius=2, outline=color, width=2)
        draw.rectangle((cx - 4, cy - 5, cx + 4, cy - 2), fill=color)
        for dx in (-3, 1):
            for dy in (1, 4):
                draw.rectangle((cx + dx, cy + dy, cx + dx + 2, cy + dy + 2), fill=color)
    elif kind == "swap":
        draw.line([(cx - 7, cy - 3), (cx + 6, cy - 3)], fill=color, width=2)
        draw.polygon([(cx + 7, cy - 3), (cx + 3, cy - 6), (cx + 3, cy)], fill=color)
        draw.line([(cx + 7, cy + 3), (cx - 6, cy + 3)], fill=color, width=2)
        draw.polygon([(cx - 7, cy + 3), (cx - 3, cy), (cx - 3, cy + 6)], fill=color)
    else:
        draw.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=color)


def render_deck(
    theme: Theme,
    scenes: List[dict],
    scene_idx: int,
    sel_idx: int,
    flash_idx: int,
    flash_alpha: float,
    connected: bool,
    pc_status: dict,
    toast_msg: str,
    clock_str: str,
    show_guide: bool = False,
    local_ip: str = "127.0.0.1",
) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), theme.bg)
    d = ImageDraw.Draw(img)

    # Top bar
    d.rectangle((0, 0, WIDTH, TOP_H - 1), fill=theme.bg_bar)
    d.line([(0, TOP_H - 1), (WIDTH, TOP_H - 1)], fill=theme.border, width=1)

    # Scene tabs on top left
    f_tab = get_font(9, bold=True)
    tx = 6
    for i, sc in enumerate(scenes[:4]):
        active = i == scene_idx
        sc_col = tuple(sc.get("color", theme.accent))
        name = sc["name"]
        nw = int(d.textlength(name, font=f_tab)) + 12
        if active:
            d.rounded_rectangle((tx, 3, tx + nw, TOP_H - 4), radius=4, fill=blend(theme.bg_bar, sc_col, 0.25), outline=sc_col, width=1)
            d.text((tx + 6, 4), name, font=f_tab, fill=theme.text)
        else:
            d.text((tx + 6, 4), name, font=f_tab, fill=theme.text_dim)
        tx += nw + 3

    # Right cluster: connection dot + PC CPU + clock
    fc = get_font(9, mono=True)
    cw = int(d.textlength(clock_str, font=fc))
    cx = WIDTH - 6 - cw
    d.text((cx, 5), clock_str, font=fc, fill=theme.text)

    cpu_txt = f"CPU{pc_status.get('cpu', 0):2d}%"
    cpu_w = int(d.textlength(cpu_txt, font=fc))
    cpu_x = cx - cpu_w - 8
    d.text((cpu_x, 5), cpu_txt, font=fc, fill=theme.accent if connected else theme.text_dim)

    dot_col = theme.ok if connected else theme.warn
    d.ellipse((cpu_x - 10, 8, cpu_x - 4, 14), fill=dot_col)

    # 2x5 Glowing Stream Deck Cards
    scene = scenes[scene_idx]
    keys = scene["keys"]
    cw_card, ch_card = 58, 58
    gx, gy = 4, 6
    sx, sy = 7, TOP_H + 5
    f_lbl = get_font(9, bold=True)
    f_num = get_font(8, bold=True, mono=True)

    for i in range(min(10, len(keys))):
        k = keys[i]
        r, c = divmod(i, 5)
        x0 = sx + c * (cw_card + gx)
        y0 = sy + r * (ch_card + gy)
        x1, y1 = x0 + cw_card, y0 + ch_card

        sel = i == sel_idx
        kc = tuple(k.get("color", theme.accent))
        is_flash = i == flash_idx and flash_alpha > 0.05

        # Subtle press bounce + glow fill
        if is_flash:
            x0 += 1; y0 += 1; x1 -= 1; y1 -= 1
            fill = blend(theme.card_hi, kc, 0.45 * flash_alpha)
            outline = blend(kc, (255, 255, 255), 0.55 * flash_alpha)
        elif sel:
            fill = blend(theme.card_hi, kc, 0.14)
            outline = kc
        else:
            fill = theme.card
            outline = theme.border

        d.rounded_rectangle((x0, y0, x1, y1), radius=8, fill=fill, outline=outline, width=2 if (sel or is_flash) else 1)

        # Top glowing accent bar inside card
        d.rounded_rectangle((x0 + 14, y0 + 4, x1 - 14, y0 + 6), radius=1, fill=kc if (sel or is_flash) else blend(theme.card, kc, 0.55))

        # Shortcut digit (1..9, 0)
        num_lbl = "0" if i == 9 else str(i + 1)
        d.text((x0 + 5, y0 + 3), num_lbl, font=f_num, fill=kc if sel else theme.text_dim)

        # Vector icon
        ic_col = (255, 255, 255) if is_flash else (kc if sel else blend(theme.text, kc, 0.35))
        draw_key_icon(d, k.get("icon", "spark"), (x0 + x1) // 2, y0 + 25, ic_col, size=18)

        # Chinese/EN label centered
        lbl = k.get("label", "")[:4]
        lw = int(d.textlength(lbl, font=f_lbl))
        d.text(((x0 + x1 - lw) // 2, y1 - 17), lbl, font=f_lbl, fill=theme.text if (sel or is_flash) else theme.text_dim)

    # Bottom status / hint bar
    yb = HEIGHT - BOT_H
    d.rectangle((0, yb, WIDTH, HEIGHT), fill=theme.bg_bar)
    d.line([(0, yb), (WIDTH, yb)], fill=theme.border, width=1)
    if toast_msg:
        ft = get_font(9, bold=True)
        d.text((8, yb + 2), toast_msg, font=ft, fill=theme.accent)
    else:
        fk = get_font(8, bold=True)
        fl = get_font(9)
        hints = [("1-0", "触发"), ("F/Z/X/C", "选格"), ("TAB", "换页"), ("H", "指南")]
        hx = 7
        for key, txt in hints:
            kw = int(d.textlength(key, font=fk)) + 6
            d.rounded_rectangle((hx, yb + 3, hx + kw, yb + 14), radius=2, fill=theme.card_hi, outline=theme.border)
            d.text((hx + 3, yb + 3), key, font=fk, fill=theme.warn if (key == "H" and not connected) else theme.accent)
            hx += kw + 3
            d.text((hx, yb + 2), txt, font=fl, fill=theme.text_dim)
            hx += int(d.textlength(txt, font=fl)) + 11

    if show_guide:
        d.rounded_rectangle((12, TOP_H + 6, WIDTH - 12, HEIGHT - BOT_H - 6), radius=10, fill=(10, 16, 22), outline=theme.accent, width=2)
        d.text((24, TOP_H + 14), "PC 伴侣未连接 · 3 步极速上手", font=get_font(11, bold=True), fill=theme.accent)
        d.line([(20, TOP_H + 34), (WIDTH - 20, TOP_H + 34)], fill=theme.border)
        fg = get_font(9)
        fm = get_font(10, bold=True, mono=True)
        d.text((24, TOP_H + 41), "1. 电脑与 Zero 连接同一个 WiFi", font=fg, fill=theme.text)
        d.text((24, TOP_H + 58), "2. 电脑浏览器打开以下地址下载 PC 端：", font=fg, fill=theme.text)
        url_box = f"http://{local_ip}:8888"
        d.rounded_rectangle((24, TOP_H + 74, WIDTH - 24, TOP_H + 94), radius=5, fill=theme.card_hi, outline=theme.accent)
        uw = int(d.textlength(url_box, font=fm))
        d.text(((WIDTH - uw) // 2, TOP_H + 78), url_box, font=fm, fill=theme.ok)
        d.text((24, TOP_H + 101), "3. 解压双击 Start_ZeroPad.bat 自动连接", font=fg, fill=theme.text_dim)
        d.text((WIDTH - 78, TOP_H + 15), "H/ESC 关闭", font=get_font(8), fill=theme.text_dim)

    return img
