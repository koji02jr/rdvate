#!/usr/bin/env python3
"""
My Remote Desktop — a small personal app that lets you see and control
your own computer from a browser (phone, tablet or another computer).

Run it on the computer you want to reach:

    python server.py

The first run creates a password and prints it. Open the printed address in
any browser, sign in, and you'll see your screen live.

To reach it from outside your home network, see README.md (Tailscale is the
recommended, secure way). Never port-forward this app directly to the
internet.
"""

import argparse
import asyncio
import base64
import hashlib
import hmac
import io
import json
import os
import platform
import secrets
import socket
import sys
import threading
import time
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

try:
    from aiohttp import web, WSMsgType
    import mss
    from PIL import Image
except ImportError as exc:  # pragma: no cover - friendly message for first run
    print(f"Missing dependency: {exc.name}. Run:  pip install -r requirements.txt")
    sys.exit(1)

def new_screen_grabber():
    """mss renamed its entry point; support old and new versions."""
    return mss.MSS() if hasattr(mss, "MSS") else mss.mss()


APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"
CONFIG_PATH = APP_DIR / "config.json"

SESSION_COOKIE = "rd_session"
SESSION_TTL = 12 * 60 * 60          # sign-in lasts 12 hours
MAX_FAILS = 5                       # failed logins before a lockout
LOCKOUT_SECONDS = 5 * 60


# --------------------------------------------------------------------------
# Password storage (PBKDF2 hash, never the plain password)
# --------------------------------------------------------------------------

def hash_password(password: str, salt: bytes | None = None) -> dict:
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 300_000)
    return {
        "salt": base64.b64encode(salt).decode(),
        "hash": base64.b64encode(digest).decode(),
        "iterations": 300_000,
    }


def check_password(password: str, stored: dict) -> bool:
    salt = base64.b64decode(stored["salt"])
    expected = base64.b64decode(stored["hash"])
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt, int(stored.get("iterations", 300_000))
    )
    return hmac.compare_digest(digest, expected)


def load_config() -> dict:
    if CONFIG_PATH.exists():
        return json.loads(CONFIG_PATH.read_text())
    return {}


def save_config(cfg: dict) -> None:
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2))
    try:
        os.chmod(CONFIG_PATH, 0o600)
    except OSError:
        pass


def ensure_password(cfg: dict) -> str | None:
    """Create a random password on first run. Returns it so it can be shown once."""
    if "password" in cfg:
        return None
    words = secrets.token_urlsafe(9)
    cfg["password"] = hash_password(words)
    save_config(cfg)
    return words


# --------------------------------------------------------------------------
# Keep the computer awake while the app runs
# --------------------------------------------------------------------------

def keep_awake() -> None:
    system = platform.system()
    try:
        if system == "Windows":
            import ctypes
            ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
            ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
        elif system == "Darwin":
            import subprocess
            subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])
    except Exception as exc:  # not fatal
        print(f"(Could not enable keep-awake: {exc})")


# --------------------------------------------------------------------------
# Input control (mouse + keyboard) — loaded lazily so view-only still works
# --------------------------------------------------------------------------

class InputController:
    def __init__(self) -> None:
        self.available = False
        self.error = ""
        try:
            from pynput.mouse import Controller as Mouse, Button
            from pynput.keyboard import Controller as Keyboard, Key
            self.mouse = Mouse()
            self.keyboard = Keyboard()
            self.Button = Button
            self.Key = Key
            self.available = True
            self.special = self._special_keys()
        except Exception as exc:
            self.error = str(exc)

    def _special_keys(self) -> dict:
        K = self.Key
        table = {
            "Enter": "enter", "Backspace": "backspace", "Tab": "tab",
            "Escape": "esc", "Delete": "delete", "Insert": "insert",
            "Home": "home", "End": "end", "PageUp": "page_up", "PageDown": "page_down",
            "ArrowUp": "up", "ArrowDown": "down", "ArrowLeft": "left", "ArrowRight": "right",
            "Shift": "shift", "Control": "ctrl", "Alt": "alt", "AltGraph": "alt_gr",
            "Meta": "cmd", "OS": "cmd", "CapsLock": "caps_lock", " ": "space",
            "ContextMenu": "menu", "PrintScreen": "print_screen",
            "AudioVolumeMute": "media_volume_mute", "AudioVolumeUp": "media_volume_up",
            "AudioVolumeDown": "media_volume_down", "MediaPlayPause": "media_play_pause",
        }
        for i in range(1, 13):
            table[f"F{i}"] = f"f{i}"
        out = {}
        for js_name, attr in table.items():
            key = getattr(K, attr, None)
            if key is not None:
                out[js_name] = key
        return out

    def resolve_key(self, name: str):
        if name in self.special:
            return self.special[name]
        if len(name) == 1:
            return name
        return None

    def move(self, x: int, y: int) -> None:
        self.mouse.position = (x, y)

    def button(self, which: str, down: bool) -> None:
        btn = {"left": self.Button.left, "right": self.Button.right,
               "middle": self.Button.middle}.get(which, self.Button.left)
        (self.mouse.press if down else self.mouse.release)(btn)

    def click(self, which: str, count: int = 1) -> None:
        btn = {"left": self.Button.left, "right": self.Button.right,
               "middle": self.Button.middle}.get(which, self.Button.left)
        self.mouse.click(btn, count)

    def scroll(self, dx: int, dy: int) -> None:
        self.mouse.scroll(dx, dy)

    def key(self, name: str, down: bool) -> object | None:
        k = self.resolve_key(name)
        if k is None:
            return None
        (self.keyboard.press if down else self.keyboard.release)(k)
        return k

    def type_text(self, text: str) -> None:
        self.keyboard.type(text)

    def release(self, k) -> None:
        try:
            self.keyboard.release(k)
        except Exception:
            pass


# --------------------------------------------------------------------------
# The web app
# --------------------------------------------------------------------------

class RemoteDesktop:
    def __init__(self, cfg: dict, allow_control: bool) -> None:
        self.cfg = cfg
        self.allow_control = allow_control
        self.sessions: dict[str, float] = {}
        self.fails: dict[str, list] = {}
        self.input = InputController() if allow_control else None
        # one thread for all mouse/keyboard actions so they happen in order
        self.input_thread = ThreadPoolExecutor(max_workers=1)
        if self.input and not self.input.available:
            print(f"(Mouse/keyboard control unavailable: {self.input.error})")
        self.monitors = self._list_monitors()
        self.pointer = None  # used to read where the mouse cursor is
        try:
            from pynput.mouse import Controller as Mouse
            self.pointer = self.input.mouse if (self.input and self.input.available) else Mouse()
        except Exception:
            pass

    # ---- helpers -------------------------------------------------------
    @staticmethod
    def _list_monitors() -> list[dict]:
        with new_screen_grabber() as sct:
            # index 0 is "all monitors combined"; 1..n are the real screens
            return [dict(m) for m in sct.monitors]

    def _client_ip(self, request: web.Request) -> str:
        return request.remote or "?"

    def _valid_session(self, request: web.Request) -> bool:
        token = request.cookies.get(SESSION_COOKIE)
        if not token:
            return False
        expires = self.sessions.get(token)
        if not expires or expires < time.time():
            self.sessions.pop(token, None)
            return False
        return True

    def _same_origin(self, request: web.Request) -> bool:
        origin = request.headers.get("Origin")
        if not origin:
            return True
        host = request.headers.get("X-Forwarded-Host") or request.host
        return origin.split("://", 1)[-1] == host

    # ---- routes --------------------------------------------------------
    async def index(self, request: web.Request) -> web.StreamResponse:
        page = "app.html" if self._valid_session(request) else "login.html"
        resp = web.FileResponse(STATIC_DIR / page)
        resp.headers["Cache-Control"] = "no-store"
        return resp

    async def login(self, request: web.Request) -> web.Response:
        ip = self._client_ip(request)
        now = time.time()
        recent = [t for t in self.fails.get(ip, []) if now - t < LOCKOUT_SECONDS]
        self.fails[ip] = recent
        if len(recent) >= MAX_FAILS:
            wait = int(LOCKOUT_SECONDS - (now - recent[0]))
            return web.json_response(
                {"ok": False, "error": f"Too many attempts. Try again in {wait // 60 + 1} min."},
                status=429)

        if not self._same_origin(request):
            return web.json_response({"ok": False, "error": "Bad origin"}, status=403)

        try:
            data = await request.json()
            password = str(data.get("password", ""))
        except Exception:
            password = ""

        if not check_password(password, self.cfg["password"]):
            self.fails[ip].append(now)
            await asyncio.sleep(1.0)  # slow down guessing
            left = MAX_FAILS - len(self.fails[ip])
            print(f"[login] failed attempt from {ip} ({left} left before lockout)")
            return web.json_response({"ok": False, "error": "Wrong password"}, status=401)

        self.fails.pop(ip, None)
        token = secrets.token_urlsafe(32)
        self.sessions[token] = now + SESSION_TTL
        print(f"[login] signed in from {ip}")
        resp = web.json_response({"ok": True})
        secure = request.secure or request.headers.get("X-Forwarded-Proto") == "https"
        resp.set_cookie(SESSION_COOKIE, token, max_age=SESSION_TTL, httponly=True,
                        samesite="Strict", secure=secure, path="/")
        return resp

    async def logout(self, request: web.Request) -> web.Response:
        token = request.cookies.get(SESSION_COOKIE)
        if token:
            self.sessions.pop(token, None)
        resp = web.json_response({"ok": True})
        resp.del_cookie(SESSION_COOKIE, path="/")
        return resp

    async def info(self, request: web.Request) -> web.Response:
        if not self._valid_session(request):
            return web.json_response({"error": "unauthorized"}, status=401)
        screens = [
            {"index": i, "width": m["width"], "height": m["height"]}
            for i, m in enumerate(self.monitors) if i > 0
        ]
        return web.json_response({
            "name": socket.gethostname(),
            "os": f"{platform.system()} {platform.release()}",
            "screens": screens,
            "control": bool(self.input and self.input.available),
        })

    async def ws(self, request: web.Request) -> web.StreamResponse:
        if not self._valid_session(request) or not self._same_origin(request):
            raise web.HTTPUnauthorized()

        ws = web.WebSocketResponse(heartbeat=20, max_msg_size=1 << 20)
        await ws.prepare(request)
        ip = self._client_ip(request)
        print(f"[stream] {ip} connected")

        state = {
            "monitor": 1 if len(self.monitors) > 1 else 0,
            "quality": 60,
            "scale": 1.0,       # 1.0 = full resolution
            "fps": 15,
            "in_flight": 0,
            "force": True,
            "last_crc": None,
        }
        held_keys: set = set()
        held_buttons: set = set()
        executor = ThreadPoolExecutor(max_workers=1)  # keeps one mss per connection
        local = threading.local()
        loop = asyncio.get_running_loop()
        wake = asyncio.Event()

        def grab_frame():
            if not hasattr(local, "sct"):
                local.sct = new_screen_grabber()
            mon = local.sct.monitors[state["monitor"]]
            shot = local.sct.grab(mon)
            crc = zlib.crc32(shot.bgra)
            if crc == state["last_crc"] and not state["force"]:
                return None
            state["last_crc"] = crc
            state["force"] = False
            img = Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")
            scale = state["scale"]
            if scale < 0.999:
                img = img.resize((max(1, int(img.width * scale)),
                                  max(1, int(img.height * scale))), Image.BILINEAR)
            buf = io.BytesIO()
            img.save(buf, "JPEG", quality=int(state["quality"]), optimize=False)
            return buf.getvalue()

        async def sender():
            while not ws.closed:
                started = time.monotonic()
                if state["in_flight"] < 2:
                    try:
                        frame = await loop.run_in_executor(executor, grab_frame)
                    except Exception as exc:
                        await ws.send_json({"t": "error", "msg": f"Screen capture failed: {exc}"})
                        await asyncio.sleep(2)
                        continue
                    if frame is not None and not ws.closed:
                        state["in_flight"] += 1
                        await ws.send_bytes(frame)
                    cur = cursor_position()
                    if cur != state.get("cursor") and not ws.closed:
                        state["cursor"] = cur
                        await ws.send_json({"t": "cursor", "x": cur[0], "y": cur[1]}
                                           if cur else {"t": "cursor"})
                delay = max(0.0, 1.0 / state["fps"] - (time.monotonic() - started))
                wake.clear()
                try:
                    await asyncio.wait_for(wake.wait(), timeout=delay or 0.001)
                except asyncio.TimeoutError:
                    pass

        def cursor_position():
            """Mouse position as 0..1 within the shown screen, or None if off it."""
            if self.pointer is None:
                return None
            try:
                px, py = self.pointer.position
            except Exception:
                return None
            mon = self.monitors[state["monitor"]]
            nx = (px - mon["left"]) / max(1, mon["width"])
            ny = (py - mon["top"]) / max(1, mon["height"])
            if not (0 <= nx <= 1 and 0 <= ny <= 1):
                return None
            return (round(nx, 4), round(ny, 4))

        def to_screen(nx: float, ny: float) -> tuple[int, int]:
            mon = self.monitors[state["monitor"]]
            nx = min(max(nx, 0.0), 1.0)
            ny = min(max(ny, 0.0), 1.0)
            return (int(mon["left"] + nx * (mon["width"] - 1)),
                    int(mon["top"] + ny * (mon["height"] - 1)))

        def handle_input(msg: dict) -> None:
            ctl = self.input
            if not ctl or not ctl.available:
                return
            t = msg.get("t")
            if t in ("move", "down", "up", "click") and "x" in msg:
                ctl.move(*to_screen(float(msg["x"]), float(msg["y"])))
            if t == "down":
                ctl.button(msg.get("b", "left"), True)
                held_buttons.add(msg.get("b", "left"))
            elif t == "up":
                ctl.button(msg.get("b", "left"), False)
                held_buttons.discard(msg.get("b", "left"))
            elif t == "click":
                ctl.click(msg.get("b", "left"), int(msg.get("n", 1)))
            elif t == "scroll":
                ctl.scroll(int(msg.get("dx", 0)), int(msg.get("dy", 0)))
            elif t == "kd":
                k = ctl.key(str(msg.get("k", "")), True)
                if k is not None:
                    held_keys.add(k)
            elif t == "ku":
                k = ctl.key(str(msg.get("k", "")), False)
                held_keys.discard(k)
            elif t == "text":
                ctl.type_text(str(msg.get("s", ""))[:500])
            elif t == "combo":
                keys = [ctl.resolve_key(str(k)) for k in msg.get("keys", [])]
                keys = [k for k in keys if k is not None]
                for k in keys:
                    ctl.keyboard.press(k)
                for k in reversed(keys):
                    ctl.keyboard.release(k)

        send_task = asyncio.create_task(sender())
        try:
            async for raw in ws:
                if raw.type != WSMsgType.TEXT:
                    continue
                try:
                    msg = json.loads(raw.data)
                except ValueError:
                    continue
                t = msg.get("t")
                if t == "ack":
                    state["in_flight"] = max(0, state["in_flight"] - 1)
                    wake.set()
                elif t == "settings":
                    mon = int(msg.get("monitor", state["monitor"]))
                    if 0 < mon < len(self.monitors):
                        state["monitor"] = mon
                    state["quality"] = min(95, max(10, int(msg.get("quality", state["quality"]))))
                    state["scale"] = min(1.0, max(0.2, float(msg.get("scale", state["scale"]))))
                    state["fps"] = min(30, max(1, int(msg.get("fps", state["fps"]))))
                    state["force"] = True
                    wake.set()
                elif t == "refresh":
                    state["force"] = True
                    state["in_flight"] = 0
                    wake.set()
                elif t == "ping":
                    await ws.send_json({"t": "pong", "ts": msg.get("ts")})
                else:
                    if not self._valid_session(request):
                        break
                    try:
                        await loop.run_in_executor(self.input_thread, handle_input, msg)
                    except Exception as exc:
                        print(f"[input] {exc}")
                    wake.set()  # show the result quickly
        finally:
            send_task.cancel()
            # never leave a key or mouse button stuck down on the computer
            if self.input and self.input.available:
                for k in list(held_keys):
                    self.input.release(k)
                for b in list(held_buttons):
                    try:
                        self.input.button(b, False)
                    except Exception:
                        pass
            executor.shutdown(wait=False)
            print(f"[stream] {ip} disconnected")
        return ws

    @web.middleware
    async def security_headers(self, request, handler):
        resp = await handler(request)
        resp.headers.setdefault("X-Frame-Options", "DENY")
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("Referrer-Policy", "no-referrer")
        return resp

    def build(self) -> web.Application:
        app = web.Application(middlewares=[self.security_headers])
        app.router.add_get("/", self.index)
        app.router.add_post("/login", self.login)
        app.router.add_post("/logout", self.logout)
        app.router.add_get("/info", self.info)
        app.router.add_get("/ws", self.ws)
        app.router.add_get("/manifest.webmanifest",
                           lambda r: web.FileResponse(STATIC_DIR / "manifest.webmanifest"))
        app.router.add_get("/icon.svg", lambda r: web.FileResponse(STATIC_DIR / "icon.svg"))
        return app


def local_addresses() -> list[str]:
    addrs = set()
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))
        addrs.add(s.getsockname()[0])
        s.close()
    except OSError:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            addrs.add(info[4][0])
    except OSError:
        pass
    addrs.discard("127.0.0.1")
    return sorted(addrs)


def main() -> None:
    parser = argparse.ArgumentParser(description="My Remote Desktop")
    parser.add_argument("--host", default="0.0.0.0",
                        help="address to listen on (default: all interfaces)")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--view-only", action="store_true",
                        help="only show the screen; disable mouse/keyboard control")
    parser.add_argument("--set-password", action="store_true",
                        help="choose a new password and exit")
    parser.add_argument("--no-keep-awake", action="store_true",
                        help="let the computer sleep as usual")
    args = parser.parse_args()

    cfg = load_config()

    if args.set_password:
        import getpass
        pw = getpass.getpass("New password (8+ characters): ")
        if len(pw) < 8:
            print("Too short — use at least 8 characters.")
            sys.exit(1)
        if getpass.getpass("Repeat it: ") != pw:
            print("Passwords didn't match.")
            sys.exit(1)
        cfg["password"] = hash_password(pw)
        save_config(cfg)
        print("Password saved. Start the app with:  python server.py")
        return

    new_pw = ensure_password(cfg)
    if not args.no_keep_awake:
        keep_awake()

    rd = RemoteDesktop(cfg, allow_control=not args.view_only)

    line = "=" * 60
    print(line)
    print(" My Remote Desktop is running")
    print(line)
    print(f"  On this computer:  http://localhost:{args.port}")
    for a in local_addresses():
        print(f"  On your network:   http://{a}:{args.port}")
    print("  From anywhere:     use Tailscale (see README.md)")
    if new_pw:
        print()
        print(f"  Your password:     {new_pw}")
        print("  (shown only once — change it any time with --set-password)")
    print()
    print(f"  Mouse & keyboard control: {'OFF (view only)' if args.view_only else 'ON'}")
    print("  Press Ctrl+C to stop.")
    print(line)

    web.run_app(rd.build(), host=args.host, port=args.port, print=None)


if __name__ == "__main__":
    main()
