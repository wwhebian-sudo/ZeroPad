"""Default 4 scenes (40 Stream Deck keys) and persistent JSON config."""

import json
import os
from typing import Dict, List

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(BASE_DIR, "zeropad_config.json")


def default_scenes() -> List[Dict]:
    return [
        {
            "id": "media",
            "name": "影音",
            "color": [32, 218, 198],
            "keys": [
                {"label": "播放", "icon": "play", "color": [32, 218, 198], "action": "media_play_pause"},
                {"label": "上一首", "icon": "prev", "color": [96, 172, 255], "action": "media_prev"},
                {"label": "下一首", "icon": "next", "color": [96, 172, 255], "action": "media_next"},
                {"label": "音量-", "icon": "vol_dn", "color": [248, 194, 72], "action": "vol_down"},
                {"label": "音量+", "icon": "vol_up", "color": [64, 224, 152], "action": "vol_up"},
                {"label": "静音", "icon": "mute", "color": [244, 96, 112], "action": "vol_mute"},
                {"label": "快退", "icon": "rew", "color": [148, 168, 188], "action": "hotkey:left"},
                {"label": "快进", "icon": "fwd", "color": [148, 168, 188], "action": "hotkey:right"},
                {"label": "全屏", "icon": "full", "color": [168, 112, 255], "action": "hotkey:f"},
                {"label": "截图", "icon": "shot", "color": [248, 176, 56], "action": "screenshot"},
            ],
        },
        {
            "id": "office",
            "name": "办公",
            "color": [116, 152, 255],
            "keys": [
                {"label": "上页", "icon": "prev", "color": [116, 152, 255], "action": "hotkey:pageup"},
                {"label": "下页", "icon": "next", "color": [116, 152, 255], "action": "hotkey:pagedown"},
                {"label": "放映", "icon": "play", "color": [64, 224, 152], "action": "hotkey:f5"},
                {"label": "退出", "icon": "stop", "color": [244, 96, 112], "action": "hotkey:esc"},
                {"label": "复制", "icon": "copy", "color": [32, 218, 198], "action": "hotkey:ctrl+c"},
                {"label": "粘贴", "icon": "paste", "color": [32, 218, 198], "action": "hotkey:ctrl+v"},
                {"label": "撤销", "icon": "undo", "color": [248, 194, 72], "action": "hotkey:ctrl+z"},
                {"label": "保存", "icon": "save", "color": [64, 224, 152], "action": "hotkey:ctrl+s"},
                {"label": "锁屏", "icon": "lock", "color": [244, 96, 112], "action": "lock_screen"},
                {"label": "桌面", "icon": "desk", "color": [168, 112, 255], "action": "hotkey:win+d"},
            ],
        },
        {
            "id": "dev",
            "name": "开发",
            "color": [64, 224, 152],
            "keys": [
                {"label": "终端", "icon": "term", "color": [64, 224, 152], "action": "open:terminal"},
                {"label": "Code", "icon": "code", "color": [96, 172, 255], "action": "open:vscode"},
                {"label": "运行", "icon": "play", "color": [32, 218, 198], "action": "hotkey:ctrl+f5"},
                {"label": "调试", "icon": "bug", "color": [248, 194, 72], "action": "hotkey:f5"},
                {"label": "格式", "icon": "spark", "color": [168, 112, 255], "action": "hotkey:shift+alt+f"},
                {"label": "搜索", "icon": "search", "color": [116, 152, 255], "action": "hotkey:ctrl+shift+f"},
                {"label": "注释", "icon": "hash", "color": [148, 168, 188], "action": "hotkey:ctrl+/"},
                {"label": "保存", "icon": "save", "color": [64, 224, 152], "action": "hotkey:ctrl+s"},
                {"label": "全选", "icon": "copy", "color": [32, 218, 198], "action": "hotkey:ctrl+a"},
                {"label": "命令", "icon": "cmd", "color": [248, 176, 56], "action": "hotkey:ctrl+shift+p"},
            ],
        },
        {
            "id": "sys",
            "name": "系统",
            "color": [248, 176, 56],
            "keys": [
                {"label": "任务", "icon": "cpu", "color": [248, 176, 56], "action": "hotkey:ctrl+shift+esc"},
                {"label": "设置", "icon": "gear", "color": [148, 168, 188], "action": "hotkey:win+i"},
                {"label": "文件", "icon": "folder", "color": [248, 194, 72], "action": "hotkey:win+e"},
                {"label": "浏览", "icon": "globe", "color": [96, 172, 255], "action": "open:browser"},
                {"label": "计算", "icon": "calc", "color": [32, 218, 198], "action": "open:calc"},
                {"label": "切窗", "icon": "swap", "color": [168, 112, 255], "action": "hotkey:alt+tab"},
                {"label": "截图", "icon": "shot", "color": [64, 224, 152], "action": "screenshot"},
                {"label": "静音", "icon": "mute", "color": [244, 96, 112], "action": "vol_mute"},
                {"label": "锁屏", "icon": "lock", "color": [244, 96, 112], "action": "lock_screen"},
                {"label": "主题", "icon": "spark", "color": [168, 112, 255], "action": "__theme__"},
            ],
        },
    ]


class Config:
    def __init__(self, server_url: str = "http://192.168.31.247:8765", theme: str = "teal", scenes=None):
        self.server_url = server_url
        self.theme = theme
        self.scenes = scenes if scenes else default_scenes()

    def save(self, path: str = CONFIG_PATH) -> None:
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"server_url": self.server_url, "theme": self.theme, "scenes": self.scenes}, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    @classmethod
    def load(cls, path: str = CONFIG_PATH) -> "Config":
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    d = json.load(f)
                return cls(
                    server_url=d.get("server_url", "http://192.168.31.247:8765"),
                    theme=d.get("theme", "teal"),
                    scenes=d.get("scenes") or default_scenes(),
                )
            except Exception:
                pass
        return cls()
