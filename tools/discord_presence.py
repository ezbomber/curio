"""Discord activity for the owner: "Building Solara", with what's actually going on, the logo, and buttons to the site.

Talks to the Discord app on this Mac over its local socket (Discord's Rich Presence IPC), standard library only.
Every 15 s it looks at what is open and updates the activity:

    Roblox Studio open   -> "in Roblox Studio"
    Blender open         -> "modelling in Blender"
    Command Centre busy  -> "with CURIO"
    otherwise            -> "planning the world"

Only these categories are shown, never file names or task titles: the activity is public on the owner's profile.

Setup (once): a Discord application (discord.com/developers/applications, New Application, named "Curio Studios";
its name becomes the activity's title), and in Rich Presence > Art Assets two images uploaded under the keys
`curio` (brand/icon512.png) and `solara` (brand/solara512.png). Then:

    echo APPLICATION_ID > ~/.curio/discord_app_id       # once; the login agent picks it up within 30 s
    python3 tools/discord_presence.py [CLIENT_ID]        # runs until stopped
    python3 tools/discord_presence.py CLIENT_ID --once   # set it once and print what was sent
"""
from __future__ import annotations

import json
import os
import socket
import struct
import subprocess
import sys
import time
import uuid
from pathlib import Path

SITE = "https://ezbomber.github.io/curio/"
ROBLOX = "https://www.roblox.com/users/11800063639/profile"
CC = "http://127.0.0.1:8795/cc"


def running(*names: str) -> bool:
    out = subprocess.run(["pgrep", "-ilf", "|".join(names)], capture_output=True, text=True).stdout
    return bool(out.strip())


def curio_busy() -> bool:
    try:
        import urllib.request
        with urllib.request.urlopen("http://127.0.0.1:8795/", timeout=2):
            pass
    except Exception:  # noqa: BLE001
        return False
    db = Path.home() / "night-shift" / "assets" / "production" / "_org" / "curio.db"
    if not db.exists():
        return False
    import sqlite3
    with sqlite3.connect(f"file:{db}?mode=ro", uri=True) as c:
        n = c.execute("SELECT count(*) FROM tasks WHERE state='running'").fetchone()[0]
    return n > 0


def doing() -> str:
    if running("RobloxStudio"):
        return "in Roblox Studio"
    if running("Blender.app/Contents/MacOS/Blender"):
        return "modelling in Blender"
    if curio_busy():
        return "with CURIO"
    return "planning the world"


class IPC:
    def __init__(self, client_id: str):
        self.client_id, self.sock = client_id, None

    def connect(self) -> None:
        base = os.environ.get("TMPDIR", "/tmp")
        for k in range(10):
            p = os.path.join(base, f"discord-ipc-{k}")
            if os.path.exists(p):
                s = socket.socket(socket.AF_UNIX); s.connect(p); self.sock = s
                self.send(0, {"v": 1, "client_id": self.client_id})
                return
        raise ConnectionError("the Discord app isn't running")

    def send(self, op: int, data: dict) -> dict:
        b = json.dumps(data).encode()
        self.sock.sendall(struct.pack("<II", op, len(b)) + b)
        op2, n = struct.unpack("<II", self._read(8))
        reply = json.loads(self._read(n))
        if reply.get("evt") == "ERROR":
            raise RuntimeError(reply.get("data", {}).get("message", "Discord refused"))
        return reply

    def _read(self, n: int) -> bytes:
        buf = b""
        while len(buf) < n:
            chunk = self.sock.recv(n - len(buf))
            if not chunk:
                raise ConnectionError("Discord closed the connection")
            buf += chunk
        return buf

    def activity(self, act: dict) -> dict:
        return self.send(1, {"cmd": "SET_ACTIVITY", "args": {"pid": os.getpid(), "activity": act}, "nonce": str(uuid.uuid4())})


ART = SITE + "brand/rp/"
MODES = {   # what's showing -> (small icon, its hover text)
    "in Roblox Studio": ("studio", "Roblox Studio"),
    "modelling in Blender": ("blender", "Blender"),
    "with CURIO": ("curio", "CURIO, the AI crew"),
    "planning the world": ("plan", "Planning Solara"),
}


def latest_log() -> str | None:
    """The newest devlog title on the site, so the activity carries the latest news."""
    import re
    try:
        m = re.search(r'<li class="lg[^"]*"[^>]*><time>[^<]*</time><b>([^<]+)</b>', (Path(__file__).resolve().parents[1] / "index.html").read_text())
        return m.group(1).replace("&#39;", "'").replace("&amp;", "&") if m else None
    except OSError:
        return None


def build(state: str, since: int, beat: int) -> dict:
    news = latest_log()
    lines = ["Building Solara", "Solara · 20 districts, one island"] + (["Latest: " + news] if news else [])
    icon, icon_text = MODES.get(state, MODES["planning the world"])
    return {
        "type": 0,
        "details": lines[beat % len(lines)][:128],
        "state": state,
        "timestamps": {"start": since},
        "assets": {"large_image": ART + "large.png", "large_text": "Curio Studios Interactive",
                   "small_image": ART + icon + ".png", "small_text": icon_text},
        "buttons": [{"label": "Enter Solara", "url": SITE}, {"label": "Roblox profile", "url": ROBLOX}],
    }


ID_FILE = Path.home() / ".curio" / "discord_app_id"


def client_id() -> str | None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args:
        return args[0]
    if ID_FILE.exists():
        v = ID_FILE.read_text().strip()
        return v if v.isdigit() else None
    return None


def main() -> None:
    once = "--once" in sys.argv
    cid = client_id()
    while cid is None:                      # installed before the Application ID was saved: wait for it
        if once:
            raise SystemExit("no Application ID yet: put it in ~/.curio/discord_app_id")
        time.sleep(30); cid = client_id()
    since, last, ipc, beat, turned = int(time.time()), None, None, 0, time.time()
    away = False
    while True:
        # the timer is this sitting's, not the whole week's (the owner, 26 dec: "63 hours"): 30 min away from the Mac
        # or a new day starts it again
        idle = idle_seconds()
        if idle > AWAY:
            away = True
        elif away or time.strftime("%Y-%m-%d", time.localtime(since)) != time.strftime("%Y-%m-%d"):
            away, since, last = False, int(time.time()) - int(idle), None

        try:
            if ipc is None:
                ipc = IPC(cid); ipc.connect()
            st = doing()
            rotate = time.time() - turned > 240          # the second line changes every 4 minutes
            if st != last or rotate:
                if st != last and last is not None:
                    since = int(time.time())             # the timer counts this task, not the whole day
                if rotate:
                    beat += 1; turned = time.time()
                act = build(st, since, beat)
                ipc.activity(act); last = st
                print(time.strftime("%H:%M"), "Discord activity:", act["details"], "·", st, flush=True)
            if once:
                return
        except (OSError, ConnectionError, RuntimeError) as e:
            print("waiting for Discord:", e, flush=True); ipc, last = None, None
            if once:
                raise SystemExit(1)
        time.sleep(15)


AWAY = 30 * 60


def idle_seconds() -> float:
    """how long since the last key or mouse movement on this Mac (IOHIDSystem's HIDIdleTime, nanoseconds); 0 if unknown"""
    import re, subprocess
    try:
        out = subprocess.run(["ioreg", "-c", "IOHIDSystem", "-d", "4"], capture_output=True, text=True, timeout=5).stdout
        m = re.search(r'"HIDIdleTime" = (\d+)', out)
        return int(m.group(1)) / 1e9 if m else 0.0
    except (OSError, subprocess.SubprocessError):
        return 0.0


if __name__ == "__main__":
    main()
