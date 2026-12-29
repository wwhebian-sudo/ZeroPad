"""Built-in LAN setup webpage & one-click PC companion ZIP download server.

Allows any CardputerZero user who installs ZeroPad from the AppStore to download
the Windows/PC companion directly from the device over WiFi (no GitHub/VPN needed!).
"""

import http.server
import io
import os
import socket
import threading
import zipfile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETUP_PORT = 8888


def get_local_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def build_pc_zip() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        files = [
            ("pc/zeropad_pc.py", "ZeroPad-PC/pc/zeropad_pc.py"),
            ("pc/Start_ZeroPad.bat", "ZeroPad-PC/Start_ZeroPad.bat"),
            ("zeropad/__init__.py", "ZeroPad-PC/zeropad/__init__.py"),
            ("zeropad/config.py", "ZeroPad-PC/zeropad/config.py"),
        ]
        for rel, arc in files:
            full = os.path.join(BASE_DIR, rel)
            if os.path.exists(full):
                zf.write(full, arc)
        readme = (
            "ZeroPad 零控台 - PC 伴侣使用说明\n"
            "================================\n"
            "1. 确保电脑与 CardputerZero 连接在同一个 WiFi。\n"
            "2. 双击 Start_ZeroPad.bat（需要电脑已安装 Python 3）。\n"
            "3. 浏览器会自动打开 http://localhost:8765 可视化配键器。\n"
            "4. CardputerZero 端无需填写 IP，会自动发现并连接本机！\n"
        )
        zf.writestr("ZeroPad-PC/使用说明.txt", readme.encode("utf-8"))
    return buf.getvalue()


HTML_PAGE = """<!doctype html><html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ZeroPad 零控台 · PC 伴侣下载</title>
<style>
body{background:#080c11;color:#eef6f8;font-family:system-ui,sans-serif;max-width:560px;margin:48px auto;padding:0 20px}
.card{background:#101922;border:1px solid #223644;border-radius:14px;padding:28px;text-align:center}
h1{color:#20dac6;margin:0 0 8px;font-size:26px}
p{color:#88a0ac;font-size:14px;line-height:1.6}
.btn{display:inline-block;margin:18px 0;background:#20dac6;color:#080c11;text-decoration:none;font-weight:700;padding:12px 26px;border-radius:10px;font-size:15px}
.steps{text-align:left;background:#080c11;border:1px solid #223644;border-radius:10px;padding:14px 18px;margin-top:12px;font-size:13px;color:#cde0e6;line-height:1.8}
</style></head><body><div class="card">
<h1>ZeroPad 零控台</h1>
<p>直接从你的 CardputerZero 局域网下载电脑端伴侣（无需翻墙）</p>
<a class="btn" href="/download/zeropad-pc.zip">⬇ 下载 PC 伴侣包 (.zip)</a>
<div class="steps">
<b>3 步极速上手：</b><br>
1. 解压下载的 <code>zeropad-pc.zip</code><br>
2. 双击 <code>Start_ZeroPad.bat</code>（需 Python 3）<br>
3. CardputerZero 会自动发现电脑并亮起绿灯 🎉
</div></div></body></html>"""


class _SetupHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        if self.path.startswith("/download/zeropad-pc.zip"):
            data = build_pc_zip()
            self.send_response(200)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Disposition", 'attachment; filename="zeropad-pc.zip"')
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        else:
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)


def start_setup_server(port: int = SETUP_PORT) -> None:
    def _serve():
        try:
            srv = http.server.ThreadingHTTPServer(("0.0.0.0", port), _SetupHandler)
            srv.serve_forever()
        except Exception:
            pass

    threading.Thread(target=_serve, daemon=True).start()
