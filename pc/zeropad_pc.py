#!/usr/bin/env python3
"""ZeroPad PC Companion Server (zero external dependencies!).

Features:
- Real Windows CPU% (GetSystemTimes) & RAM% (GlobalMemoryStatusEx)
- UDP LAN auto-discovery on port 8766 (no hardcoded IP needed on CardputerZero!)
- Enhanced Visual Web Key Editor at http://localhost:8765 (label, icon, color, action, test, reset)
- Windows media keys, volume, hotkeys, lock screen, screenshot & app launchers
"""

import ctypes
import http.server
import json
import os
import platform
import socket
import subprocess
import sys
import threading
import time

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
from zeropad.config import default_scenes

SCENES_FILE = os.path.join(BASE_DIR, "pc", "scenes.json")
HTTP_PORT = 8765
DISCOVER_PORT = 8766
IS_WIN = platform.system() == "Windows"

ICON_LIST = [
    "play", "stop", "prev", "next", "rew", "fwd", "vol_up", "vol_dn", "mute",
    "full", "shot", "copy", "paste", "undo", "save", "lock", "desk", "term",
    "code", "bug", "spark", "search", "hash", "cmd", "cpu", "gear", "folder",
    "globe", "calc", "swap",
]


def load_scenes():
    if os.path.exists(SCENES_FILE):
        try:
            return json.load(open(SCENES_FILE, "r", encoding="utf-8"))
        except Exception:
            pass
    return default_scenes()


def save_scenes(scenes):
    os.makedirs(os.path.dirname(SCENES_FILE), exist_ok=True)
    with open(SCENES_FILE, "w", encoding="utf-8") as f:
        json.dump(scenes, f, ensure_ascii=False, indent=2)


# Real CPU sampler using Windows GetSystemTimes (zero deps!)
_cpu_state = {"pct": 0, "prev_idle": 0, "prev_total": 0}


def _cpu_sampler_loop():
    if not IS_WIN:
        return

    class FILETIME(ctypes.Structure):
        _fields_ = [("dwLowDateTime", ctypes.c_ulong), ("dwHighDateTime", ctypes.c_ulong)]

    def _to_int(ft):
        return (ft.dwHighDateTime << 32) | ft.dwLowDateTime

    while True:
        idle, kernel, user = FILETIME(), FILETIME(), FILETIME()
        if ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)):
            i = _to_int(idle)
            t = _to_int(kernel) + _to_int(user)
            di = i - _cpu_state["prev_idle"]
            dt = t - _cpu_state["prev_total"]
            if _cpu_state["prev_total"] > 0 and dt > 0:
                _cpu_state["pct"] = max(0, min(100, int((dt - di) * 100 / dt)))
            _cpu_state["prev_idle"] = i
            _cpu_state["prev_total"] = t
        time.sleep(1.0)


def _udp_discover_loop():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    try:
        sock.bind(("0.0.0.0", DISCOVER_PORT))
    except Exception:
        return
    sock.settimeout(2.0)
    host = socket.gethostname()
    msg = f"ZEROPAD|{host}|{HTTP_PORT}".encode("utf-8")
    last_bcast = 0.0
    while True:
        now = time.time()
        if now - last_bcast >= 3.0:
            last_bcast = now
            try:
                sock.sendto(msg, ("255.255.255.255", DISCOVER_PORT))
            except Exception:
                pass
        try:
            data, addr = sock.recvfrom(256)
            if data.startswith(b"ZEROPAD_DISCOVER"):
                sock.sendto(msg, addr)
        except socket.timeout:
            pass
        except Exception:
            pass


VK = {
    "ctrl": 0x11, "shift": 0x10, "alt": 0x12, "win": 0x5B,
    "esc": 0x1B, "tab": 0x09, "enter": 0x0D, "space": 0x20,
    "left": 0x25, "up": 0x26, "right": 0x27, "down": 0x28,
    "pageup": 0x21, "pagedown": 0x22,
    "f5": 0x74, "/": 0xBF,
    "media_play_pause": 0xB3, "media_next": 0xB0, "media_prev": 0xB1,
    "vol_mute": 0xAD, "vol_down": 0xAE, "vol_up": 0xAF,
}


def _win_tap(vk: int):
    u = ctypes.windll.user32
    u.keybd_event(vk, 0, 0, 0)
    u.keybd_event(vk, 0, 2, 0)


def _win_hotkey(combo: str):
    u = ctypes.windll.user32
    parts = [p.strip().lower() for p in combo.split("+")]
    codes = [VK[p] if p in VK else ord(p.upper()) for p in parts if p in VK or len(p) == 1]
    for c in codes:
        u.keybd_event(c, 0, 0, 0)
    for c in reversed(codes):
        u.keybd_event(c, 0, 2, 0)


def exec_action(action: str, label: str = "") -> str:
    if IS_WIN:
        if action in VK:
            _win_tap(VK[action])
        elif action == "lock_screen":
            ctypes.windll.user32.LockWorkStation()
        elif action == "screenshot":
            _win_hotkey("win+shift+s")
        elif action.startswith("hotkey:"):
            _win_hotkey(action.split(":", 1)[1])
        elif action.startswith("open:"):
            target = action.split(":", 1)[1]
            cmds = {
                "terminal": ["wt"],
                "vscode": ["code"],
                "browser": ["cmd", "/c", "start", "https://github.com"],
                "calc": ["calc"],
            }
            if target in cmds:
                subprocess.Popen(cmds[target], shell=False)
    return f"已执行: {label or action}"


def get_pc_status():
    ram = 0
    if IS_WIN:
        try:
            class MEMSTAT(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]
            m = MEMSTAT()
            m.dwLength = ctypes.sizeof(MEMSTAT)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            ram = int(m.dwMemoryLoad)
        except Exception:
            pass
    return {
        "host": socket.gethostname(),
        "cpu": _cpu_state["pct"],
        "ram": ram,
        "os": platform.system(),
        "icons": ICON_LIST,
        "scenes": load_scenes(),
    }


HTML_UI = """<!doctype html><html lang="zh"><head><meta charset="utf-8"><title>ZeroPad 零控台配键器</title>
<style>
body{background:#080c11;color:#eef6f8;font-family:system-ui,sans-serif;max-width:860px;margin:26px auto;padding:0 16px}
.hdr{display:flex;justify-content:space-between;align-items:center}
h1{color:#20dac6;margin:0;font-size:24px} .stat{background:#101922;border:1px solid #223644;border-radius:8px;padding:6px 12px;font-size:12px;color:#40e098}
.sub{color:#88a0ac;font-size:13px;margin:6px 0 16px}
.tabs button{background:#101922;color:#88a0ac;border:1px solid #223644;border-radius:8px;padding:7px 14px;margin-right:6px;cursor:pointer;font-weight:600}
.tabs button.on{background:#182a36;color:#20dac6;border-color:#20dac6}
.grid{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin:16px 0}
.k{background:#101922;border:1px solid #223644;border-radius:10px;padding:10px}
.k-top{display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;font-size:12px}
.k input,.k select{width:100%;box-sizing:border-box;background:#080c11;color:#eef6f8;border:1px solid #223644;border-radius:6px;padding:4px 6px;margin:3px 0;font-size:12px}
.k input[type=color]{width:26px;height:20px;padding:0;border:none;background:none;cursor:pointer}
.test{background:#182a36;color:#20dac6;border:1px solid #223644;border-radius:5px;padding:2px 6px;font-size:11px;cursor:pointer;margin-top:4px;width:100%}
.actions{display:flex;gap:10px;align-items:center}
.save{background:#20dac6;color:#080c11;border:none;border-radius:8px;padding:10px 20px;font-weight:700;cursor:pointer}
.rst{background:#182a36;color:#f46070;border:1px solid #f46070;border-radius:8px;padding:10px 16px;font-weight:600;cursor:pointer}
#msg{color:#40e098;font-size:13px}
</style></head><body>
<div class="hdr"><h1>ZeroPad 零控台 · 可视化配键器</h1><div class="stat" id="stat">连接中…</div></div>
<div class="sub">修改文字、图标、颜色或快捷键后点击保存，CardputerZero 端 2 秒内自动同步刷新（已开启 UDP 局域网自动发现）。</div>
<div class="tabs" id="tabs"></div><div class="grid" id="grid"></div>
<div class="actions"><button class="save" onclick="save()">保存并同步到 Zero</button><button class="rst" onclick="resetDef()">恢复默认</button><span id="msg"></span></div>
<script>
let scenes=[], icons=[], cur=0;
const toHex=c=>'#'+c.map(v=>v.toString(16).padStart(2,'0')).join('');
const fromHex=h=>[parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)];
function load(){fetch('/api/status').then(r=>r.json()).then(d=>{scenes=d.scenes;icons=d.icons||[];stat.textContent=`${d.host} · CPU ${d.cpu}% · RAM ${d.ram}%`;render();});}
setInterval(()=>fetch('/api/status').then(r=>r.json()).then(d=>{stat.textContent=`${d.host} · CPU ${d.cpu}% · RAM ${d.ram}%`;}),2000);
function render(){
  tabs.innerHTML=scenes.map((s,i)=>`<button class="${i===cur?'on':''}" onclick="cur=${i};render()">${s.name}</button>`).join('');
  grid.innerHTML=scenes[cur].keys.map((k,i)=>{
    const opts=icons.map(ic=>`<option value="${ic}" ${ic===k.icon?'selected':''}>${ic}</option>`).join('');
    return `<div class="k" style="border-top:3px solid ${toHex(k.color)}">
      <div class="k-top"><b>键 ${i===9?0:i+1}</b><input type="color" value="${toHex(k.color)}" oninput="scenes[${cur}].keys[${i}].color=fromHex(this.value)"></div>
      <input value="${k.label}" oninput="scenes[${cur}].keys[${i}].label=this.value" placeholder="标签">
      <select onchange="scenes[${cur}].keys[${i}].icon=this.value">${opts}</select>
      <input value="${k.action}" oninput="scenes[${cur}].keys[${i}].action=this.value" placeholder="动作">
      <button class="test" onclick="testKey(${i})">▶ 测试触发</button></div>`;
  }).join('');
}
function testKey(i){const k=scenes[cur].keys[i];fetch('/api/trigger',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action:k.action,label:k.label})}).then(()=>{msg.textContent='已触发: '+k.label;setTimeout(()=>msg.textContent='',1500);});}
function save(){fetch('/api/scenes',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({scenes})}).then(()=>{msg.textContent='✅ 已保存！Zero 端即将同步';setTimeout(()=>msg.textContent='',2500);});}
function resetDef(){if(!confirm('确定恢复默认 4 套场景？'))return;fetch('/api/reset',{method:'POST'}).then(()=>load());}
load();
</script></body></html>"""


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _send(self, code: int, body: bytes, ctype: str = "application/json"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/status":
            self._send(200, json.dumps(get_pc_status(), ensure_ascii=False).encode("utf-8"))
        else:
            self._send(200, HTML_UI.encode("utf-8"), "text/html; charset=utf-8")

    def do_POST(self):
        ln = int(self.headers.get("Content-Length", "0"))
        data = json.loads(self.rfile.read(ln).decode("utf-8") or "{}")
        if self.path == "/api/trigger":
            msg = exec_action(data.get("action", ""), data.get("label", ""))
            self._send(200, json.dumps({"ok": True, "msg": msg}, ensure_ascii=False).encode("utf-8"))
        elif self.path == "/api/scenes":
            save_scenes(data.get("scenes", []))
            self._send(200, b'{"ok":true}')
        elif self.path == "/api/reset":
            save_scenes(default_scenes())
            self._send(200, b'{"ok":true}')
        else:
            self._send(404, b'{"ok":false}')


if __name__ == "__main__":
    threading.Thread(target=_cpu_sampler_loop, daemon=True).start()
    threading.Thread(target=_udp_discover_loop, daemon=True).start()
    print(f"ZeroPad PC Server listening on http://0.0.0.0:{HTTP_PORT} (UDP auto-discover :{DISCOVER_PORT})")
    print(f"Web Key Editor: http://localhost:{HTTP_PORT}")
    http.server.ThreadingHTTPServer(("0.0.0.0", HTTP_PORT), Handler).serve_forever()
