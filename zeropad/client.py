"""Non-blocking HTTP client with UDP LAN auto-discovery for ZeroPad."""

import json
import socket
import threading
import time
import urllib.request
from typing import Callable, Dict, Optional

DISCOVER_PORT = 8766


class PadClient:
    def __init__(self, server_url: str):
        self.server_url = server_url.rstrip("/")
        self.connected = False
        self.status: Dict = {
            "host": "PC-DEMO",
            "cpu": 0,
            "ram": 0,
            "muted": False,
            "os": "Windows",
        }
        self.last_ok = 0.0
        self.on_scenes_update: Optional[Callable[[list], None]] = None
        self._polling = False
        self._discovering = False

    def discover_async(self) -> None:
        if self._discovering:
            return
        self._discovering = True
        threading.Thread(target=self._discover_worker, daemon=True).start()

    def _discover_worker(self) -> None:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.settimeout(1.0)
        try:
            sock.sendto(b"ZEROPAD_DISCOVER", ("255.255.255.255", DISCOVER_PORT))
            data, addr = sock.recvfrom(256)
            parts = data.decode("utf-8", errors="ignore").split("|")
            if len(parts) >= 3 and parts[0] == "ZEROPAD":
                port = int(parts[2])
                self.server_url = f"http://{addr[0]}:{port}"
        except Exception:
            pass
        finally:
            sock.close()
            self._discovering = False

    def poll_async(self) -> None:
        if self._polling:
            return
        self._polling = True
        threading.Thread(target=self._poll_worker, daemon=True).start()

    def _poll_worker(self) -> None:
        try:
            req = urllib.request.Request(f"{self.server_url}/api/status", method="GET")
            with urllib.request.urlopen(req, timeout=1.2) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            self.status.update(data)
            self.connected = True
            self.last_ok = time.time()
            if data.get("scenes") and self.on_scenes_update:
                self.on_scenes_update(data["scenes"])
        except Exception:
            if time.time() - self.last_ok > 3.5:
                self.connected = False
                self.discover_async()
        finally:
            self._polling = False

    def trigger_async(self, action: str, label: str = "", callback: Optional[Callable[[bool, str], None]] = None) -> None:
        def _run():
            try:
                body = json.dumps({"action": action, "label": label}).encode("utf-8")
                req = urllib.request.Request(
                    f"{self.server_url}/api/trigger",
                    data=body,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=1.5) as resp:
                    res = json.loads(resp.read().decode("utf-8"))
                self.connected = True
                self.last_ok = time.time()
                if callback:
                    callback(True, res.get("msg", f"已发送: {label}"))
            except Exception:
                self.discover_async()
                if callback:
                    callback(False, f"演示触发: {label}")

        threading.Thread(target=_run, daemon=True).start()
