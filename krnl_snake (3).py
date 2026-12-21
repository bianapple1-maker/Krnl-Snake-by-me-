#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
krnl snake ─ a terminal-based snake game with an Arch Linux-inspired Nord theme.

Run :  python3 krnl_snake.py
Requirements   :  Python 3.8+, terminal UTF-8 (recommended 256 colors / truecolor, min 50x16)

Features    :  11 modes · 3 bot difficulty levels · 2 players · power-ups · 4 themes · customization
            snake/food/grid/border styles · leaderboard · saved settings

Save   :  ~/.config/krnl-snake/config.json
            ~/.local/share/krnl-snake/scores.json
"""
import curses
import json
import locale
import os
import random
import signal
import sys
import textwrap
import time
from collections import deque

APP_NAME = "krnl snake"
VERSION = "1.0.0"

# ═════════════════════════════════════════════════════════════════════════════
#  Nord palette
# ═════════════════════════════════════════════════════════════════════════════
N0, N1, N2, N3 = "2E3440", "3B4252", "434C5E", "4C566A"
N4, N5, N6 = "D8DEE9", "E5E9F0", "ECEFF4"
N7, N8, N9, N10 = "8FBCBB", "88C0D0", "81A1C1", "5E81AC"
N11, N12, N13, N14, N15 = "BF616A", "D08770", "EBCB8B", "A3BE8C", "B48EAD"

_DARK = dict(light=False, bright=N6, text=N4, dim="7B88A1", accent=N8, accent2=N10,
             good=N14, warn=N13, bad=N11, orange=N12, purple=N15, teal=N7,
             pill_fg=N0, wall="616E88")

THEMES = {
    "nord": dict(_DARK, label="Nord", bg=N0, board="292E39", board_alt="2D3340",
                 grid="3A4254", border=N10, bar_bg=N1, bar_fg=N4, sel_bg=N2),
    "deep": dict(_DARK, label="Nord Deep", bg="242933", board="1E222A",
                 board_alt="22272F", grid="2E3440", border=N10, bar_bg="2E3440",
                 bar_fg=N4, sel_bg=N1, pill_fg="242933"),
    "arch": dict(_DARK, label="Arch Blue", bg="12161C", board="0D1015",
                 board_alt="10141A", grid="1E252E", border="1793D1", accent="1793D1",
                 accent2="0F6FA3", dim="6F7D91", bar_bg="1A2028", bar_fg=N4,
                 sel_bg="1F2832", pill_fg="0D1015", wall="4A5668"),
    "light": dict(light=True, label="Nord Light", bg=N6, board=N5, board_alt="DFE5EE",
                  grid="C9D1DE", border=N10, text=N0, bright=N0, dim="6B7690",
                  accent=N10, accent2=N9, good="6F9255", warn="B58A2B", bad=N11,
                  orange="C4714F", purple="9C7498", teal="5C9A98", bar_bg=N4,
                  bar_fg=N0, pill_fg=N6, sel_bg=N4, wall="8E9AB4"),
}

SNAKE_BASE = {"cyan": N8, "teal": N7, "blue": N9, "green": N14,
              "purple": N15, "orange": N12, "yellow": N13, "red": N11}
OTHER_COLORS = ["orange", "purple", "yellow", "red", "green", "cyan", "teal", "blue"]

# ═════════════════════════════════════════════════════════════════════════════
#  Options & settings
# ═════════════════════════════════════════════════════════════════════════════
ONOFF = [("on", "On"), ("off", "Off")]

CHOICES = {
    "speed": [("slow", "Slow"), ("normal", "Normal"), ("fast", "Fast"), ("insane", "Insane")],
    "accel": [("off", "Off"), ("soft", "Pelan"), ("normal", "Normal"), ("hard", "Fast")],
    "board": [("auto", "Otodeads"), ("small", "Small"), ("medium", "Medium"), ("large", "Large")],
    "foods": [("1", "1"), ("2", "2"), ("3", "3"), ("5", "5")],
    "powerups": ONOFF,
    "bot": [("easy", "Easy"), ("normal", "Normal"), ("hard", "Hard")],
    "countdown": ONOFF,
    "theme": [(k, v["label"]) for k, v in THEMES.items()],
    "color": [("cyan", "Cyan"), ("teal", "Teal"), ("blue", "Blue"), ("green", "Green"),
              ("purple", "Purple"), ("orange", "Oranye"), ("yellow", "Yellow"),
              ("red", "Red"), ("frost", "Frost"), ("aurora", "Aurora")],
    "body": [("solid", "Solid"), ("stripe", "Striped"), ("soft", "Soft"), ("beads", "Beads")],
    "fade": ONOFF,
    "food": [("dot", "● Dot"), ("diamond", "◆ Diamond"), ("crystal", "❖ Crystal"),
             ("heart", "♥ Heart"), ("square", "■ Square"), ("ring", "◉ Ring")],
    "grid": [("dots", "Dots"), ("cross", "Cross"), ("checker", "Checkerboard"), ("none", "Plain")],
    "border": [("round", "Rounded"), ("square", "Kotak"), ("double", "Double"),
               ("heavy", "Heavy"), ("ascii", "ASCII")],
    "sidebar": ONOFF,
    "anim": ONOFF,
    "precise": [("auto", "Otodeads"), ("off", "Off")],
    "bell": [("off", "Off"), ("on", "On")],
}

DEFAULTS = {
    "name": "player", "last_mode": "classic",
    "speed": "normal", "accel": "normal", "board": "auto", "foods": "1",
    "powerups": "on", "bot": "normal", "countdown": "on",
    "theme": "nord", "color": "cyan", "body": "stripe", "fade": "on",
    "food": "dot", "grid": "dots", "border": "round", "sidebar": "on",
    "anim": "on", "precise": "auto", "bell": "off",
}

SETTINGS_UI = [
    ("sec", "PROFIL"),
    ("text", "name", "Player name"),
    ("sec", "GAMEPLAY"),
    ("choice", "speed", "Starting speed"),
    ("choice", "accel", "Acceleration"),
    ("choice", "board", "Board size"),
    ("choice", "foods", "Food count"),
    ("choice", "powerups", "Power-up"),
    ("choice", "bot", "Bot difficulty"),
    ("choice", "countdown", "Hitung mundur"),
    ("sec", "DISPLAY"),
    ("choice", "theme", "Tema"),
    ("choice", "color", "Snake color"),
    ("choice", "body", "Snake style"),
    ("choice", "fade", "Gradien ekor"),
    ("choice", "food", "Food style"),
    ("choice", "grid", "Gaya grid"),
    ("choice", "border", "Gaya border"),
    ("choice", "sidebar", "Sidebar info"),
    ("choice", "anim", "Animasi menu"),
    ("choice", "precise", "Precise colors"),
    ("sec", "SOUND"),
    ("choice", "bell", "Bunyi bel"),
    ("sec", "DATA"),
    ("action", "reset_scores", "Reset leaderboard"),
    ("action", "reset_cfg", "Reset settings"),
    ("action", "back", "Back"),
]

SPEEDS = {"slow": 150, "normal": 115, "fast": 85, "insane": 58}
ACCEL_STEP = {"off": 0, "soft": 2, "normal": 4, "hard": 6}
BOARD_PRESETS = {"small": (20, 12), "medium": (28, 16), "large": (36, 22)}
MIN_DELAY = 40
MIN_W, MIN_H = 12, 10
SIDEBAR_W = 26
MIN_COLS, MIN_ROWS = 50, 16

FOOD_GLYPH = {"dot": "●", "diamond": "◆", "crystal": "❖", "heart": "♥",
              "square": "■", "ring": "◉"}

BORDERS = {
    "round": ("╭", "╮", "╰", "╯", "─", "│"),
    "square": ("┌", "┐", "└", "┘", "─", "│"),
    "double": ("╔", "╗", "╚", "╝", "═", "║"),
    "heavy": ("┏", "┓", "┗", "┛", "━", "┃"),
    "ascii": ("+", "+", "+", "+", "-", "|"),
}
DASHED = {"round": ("╌", "╎"), "square": ("╌", "╎"), "double": ("╌", "╎"),
          "heavy": ("╍", "╏"), "ascii": ("~", ":")}

# ═════════════════════════════════════════════════════════════════════════════
#  Utilities
# ═════════════════════════════════════════════════════════════════════════════
UP, DOWN, LEFT, RIGHT = (0, -1), (0, 1), (-1, 0), (1, 0)
DIRS = (UP, RIGHT, DOWN, LEFT)


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def hex_rgb(h):
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_hex(r, g, b):
    return "%02X%02X%02X" % (clamp(int(round(r)), 0, 255),
                             clamp(int(round(g)), 0, 255),
                             clamp(int(round(b)), 0, 255))


def mix(a, b, t):
    ar, ag, ab = hex_rgb(a)
    br, bg, bb = hex_rgb(b)
    return rgb_hex(ar + (br - ar) * t, ag + (bg - ag) * t, ab + (bb - ab) * t)


_XT = []


def _xterm_table():
    if not _XT:
        _XT.extend([(0, 0, 0), (205, 0, 0), (0, 205, 0), (205, 205, 0),
                    (0, 0, 238), (205, 0, 205), (0, 205, 205), (229, 229, 229),
                    (127, 127, 127), (255, 0, 0), (0, 255, 0), (255, 255, 0),
                    (92, 92, 255), (255, 0, 255), (0, 255, 255), (255, 255, 255)])
        lv = (0, 95, 135, 175, 215, 255)
        _XT.extend((r, g, b) for r in lv for g in lv for b in lv)
        _XT.extend((8 + 10 * i,) * 3 for i in range(24))
    return _XT


_NEAR = {}


def nearest_color(h, ncolors):
    key = (h, ncolors)
    hit = _NEAR.get(key)
    if hit is not None:
        return hit
    r, g, b = hex_rgb(h)
    tbl = _xterm_table()
    if ncolors >= 256:
        rng = range(16, 256)
    elif ncolors >= 16:
        rng = range(0, 16)
    else:
        rng = range(0, 8)
    best = min(rng, key=lambda i: (tbl[i][0] - r) ** 2 + (tbl[i][1] - g) ** 2
               + (tbl[i][2] - b) ** 2)
    _NEAR[key] = best
    return best


def clean_name(s, default="player"):
    if not isinstance(s, str):
        return default
    s = "".join(ch for ch in s if 32 <= ord(ch) < 127).strip()[:12].strip()
    return s or default


def fmt_time(sec):
    sec = max(0, int(sec))
    return "%d:%02d" % (sec // 60, sec % 60)


def fmt_long(sec):
    sec = max(0, int(sec))
    h, m, s = sec // 3600, (sec % 3600) // 60, sec % 60
    if h:
        return "%dj %dm" % (h, m)
    return "%dm %dd" % (m, s)


def fmt_num(n):
    return "{:,}".format(int(n)).replace(",", ".")


def trunc(s, n):
    return s if len(s) <= n else s[:max(0, n - 1)] + "…"


def save_json(path, data):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp, path)
        return True
    except OSError:
        return False


def _xdg(env, fallback, *parts):
    base = os.environ.get(env) or os.path.expanduser(fallback)
    return os.path.join(base, "krnl-snake", *parts)


def config_path():
    return _xdg("XDG_CONFIG_HOME", "~/.config", "config.json")


def scores_path():
    return _xdg("XDG_DATA_HOME", "~/.local/share", "scores.json")


# ═════════════════════════════════════════════════════════════════════════════
#  Game modes
# ═════════════════════════════════════════════════════════════════════════════
class Mode:
    def __init__(self, key, name, desc, players, wrap=False, obstacles=0.0, timer=0,
                 poison=False, lethal=True, scored=True, grow_obs=False, accel=True,
                 powerups=True, players_label=""):
        self.key, self.name, self.desc = key, name, desc
        self.players = tuple(players)
        self.wrap, self.obstacles, self.timer = wrap, obstacles, timer
        self.poison, self.lethal, self.scored = poison, lethal, scored
        self.grow_obs, self.accel, self.powerups = grow_obs, accel, powerups
        self.players_label = players_label
        self.versus = len(self.players) > 1
        self.has_human = any(p != "bot" for p in self.players)

    @property
    def tag(self):
        n = len(self.players)
        if not self.has_human:
            return "BOT"
        if self.players == ("p1", "p2"):
            return "2P"
        return "1P" if n == 1 else "VS"


MODES = [
    Mode("classic", "Classic",
         "Deadly walls. Eat, grow, and avoid crashing into anything. Pure and simple.",
         ("p1",), players_label="1 player"),
    Mode("portal", "Portal",
         "Walls wrap around to the opposite side. Your own body is still deadly, so don't get cocky.",
         ("p1",), wrap=True, players_label="1 player"),
    Mode("maze", "Maze",
         "Random obstacles fill the board and increase with each level. There is always a passable route.",
         ("p1",), obstacles=0.045, grow_obs=True, players_label="1 player"),
    Mode("time", "Time Attack",
         "Score as many points as possible in 90 seconds. The game ends when time runs out.",
         ("p1",), timer=90, players_label="1 player"),
    Mode("poison", "Poison",
         "Poisoned food is disguised on the board: score -10 and your tail shrinks. Choose carefully.",
         ("p1",), poison=True, players_label="1 player"),
    Mode("zen", "Zen",
         "No walls, no deaths, no pressure. Just relax with Nord.",
         ("p1",), wrap=True, lethal=False, scored=False, accel=False, players_label="1 player"),
    Mode("vs_bot", "Vs. Bot",
         "Outsmart the bot. The last one standing wins. Bot difficulty can be changed in Settings.",
         ("p1", "bot"), players_label="you + 1 bot"),
    Mode("arena", "Bot Arena",
         "You face 3 bots in a wall-free arena. Only one survives.",
         ("p1", "bot", "bot", "bot"), wrap=True, players_label="you + 3 bots"),
    Mode("duel", "2-Player Duel",
         "Two players, one keyboard. P1 uses the arrow keys; P2 uses W A S D. The last one alive wins.",
         ("p1", "p2"), players_label="2 players"),
    Mode("bot_watch", "Watch Bots",
         "Sit back and watch the bots play. Adjust playback speed with + and -.",
         ("bot",), scored=False, players_label="1 bot"),
    Mode("bot_duel", "Bot vs Bot",
         "Dua bot saling serang. Boleh taruhan, tapi tidak ada hadiahnya.",
         ("bot", "bot"), scored=False, players_label="2 bot"),
]
MODE_MAP = {m.key: m for m in MODES}
DEMO_MODE = Mode("demo", "Demo", "", ("bot",), scored=False, accel=False, powerups=False)

# ═════════════════════════════════════════════════════════════════════════════
#  Config & scores
# ═════════════════════════════════════════════════════════════════════════════
class Config:
    def __init__(self):
        self.v = dict(DEFAULTS)
        self.load()

    def __getitem__(self, k):
        return self.v[k]

    def load(self):
        try:
            with open(config_path(), "r", encoding="utf-8") as f:
                raw = json.load(f)
        except (OSError, ValueError):
            return
        if not isinstance(raw, dict):
            return
        for k, ch in CHOICES.items():
            val = raw.get(k)
            if isinstance(val, str) and val in [c[0] for c in ch]:
                self.v[k] = val
        self.v["name"] = clean_name(raw.get("name"))
        lm = raw.get("last_mode")
        if isinstance(lm, str) and lm in MODE_MAP:
            self.v["last_mode"] = lm

    def save(self):
        return save_json(config_path(), self.v)

    def set(self, k, val, save=True):
        self.v[k] = val
        if save:
            self.save()

    def reset(self):
        self.v = dict(DEFAULTS)
        self.save()


class Scores:
    def __init__(self):
        self.modes = {}
        self.stats = {"games": 0, "food": 0, "seconds": 0}
        self.load()

    def load(self):
        try:
            with open(scores_path(), "r", encoding="utf-8") as f:
                raw = json.load(f)
        except (OSError, ValueError):
            return
        if not isinstance(raw, dict):
            return
        modes = raw.get("modes")
        if isinstance(modes, dict):
            for k, lst in modes.items():
                if k not in MODE_MAP or not isinstance(lst, list):
                    continue
                out = []
                for e in lst:
                    if not isinstance(e, dict):
                        continue
                    try:
                        out.append({"name": clean_name(e.get("name")),
                                    "score": int(e.get("score", 0)),
                                    "length": int(e.get("length", 0)),
                                    "date": str(e.get("date", ""))[:10]})
                    except (TypeError, ValueError):
                        continue
                out.sort(key=lambda r: -r["score"])
                self.modes[k] = out[:10]
        st = raw.get("stats")
        if isinstance(st, dict):
            for k in self.stats:
                try:
                    self.stats[k] = max(0, int(st.get(k, 0)))
                except (TypeError, ValueError):
                    pass

    def save(self):
        return save_json(scores_path(), {"version": 1, "modes": self.modes, "stats": self.stats})

    def top(self, key):
        return self.modes.get(key, [])

    def best(self, key):
        t = self.top(key)
        return t[0]["score"] if t else 0

    def add(self, key, name, score, length):
        e = {"name": name, "score": int(score), "length": int(length),
             "date": time.strftime("%Y-%m-%d")}
        lst = self.modes.setdefault(key, [])
        lst.append(e)
        lst.sort(key=lambda r: -r["score"])
        del lst[10:]
        for i, r in enumerate(lst):
            if r is e:
                return i + 1
        return None

    def reset(self):
        self.modes = {}
        self.stats = {"games": 0, "food": 0, "seconds": 0}
        self.save()


# ═════════════════════════════════════════════════════════════════════════════
#  Game logic (independent of curses and testable headlessly)
# ═════════════════════════════════════════════════════════════════════════════
GROW_KINDS = ("food", "bonus")
POWER_KINDS = ("slow", "x2", "shrink", "ghost")
GOOD_KINDS = GROW_KINDS + POWER_KINDS
ITEM_WEIGHT = {"food": 1.0, "bonus": 1.7, "slow": 1.1, "x2": 1.2, "shrink": 1.0, "ghost": 1.0}
BONUS_TTL, POWER_TTL, POISON_TTL = 55, 70, 110
BOT_NAMES = ["arch-bot", "nord-bot", "krnl-bot"]
CAUSE_TEXT = {"wall": "hit a wall", "self": "bit itself",
              "obstacle": "hit an obstacle", "snake": "hit another snake",
              "head": "tabrakan kepala"}


class Item:
    __slots__ = ("kind", "pos", "ttl")

    def __init__(self, kind, pos, ttl=None):
        self.kind, self.pos, self.ttl = kind, pos, ttl


class Snake:
    def __init__(self, sid, name, ctrl, color, cells, direction):
        self.sid, self.name, self.ctrl, self.color = sid, name, ctrl, color
        self.body = deque(cells)
        self.dir = direction
        self.queue = deque()
        self.alive = True
        self.score = 0
        self.eaten = 0
        self.grow = 0
        self.effects = {}
        self.cause = None
        self.killer = None
        self.dead_ttl = 0.0
        self.keep_dead = False
        self.bot_level = "normal"


def assign_colors(first, n):
    out = [first]
    pool = [c for c in OTHER_COLORS if c != first]
    for i in range(n - 1):
        out.append(pool[i % len(pool)])
    return out


class Game:
    def __init__(self, mode, w, h, opts, rng=None):
        self.mode, self.w, self.h, self.opts = mode, w, h, opts
        self.rng = rng or random.Random()
        self.wrap = mode.wrap
        self.obstacles = set()
        self.items = []
        self.snakes = []
        self.events = []
        self.tick = 0
        self.total_eaten = 0
        self.next_bonus = 5
        self.next_obs = 5
        self.slow_ticks = 0
        self.elapsed = 0.0
        self.time_left = float(mode.timer) if mode.timer else None
        self.over = False
        self.result = None
        self.level_shown = 1
        self._died_now = []
        self._build_snakes()
        self._build_obstacles()
        for _ in range(max(1, opts["foods"])):
            self.spawn("food")
        if mode.poison:
            for _ in range(2):
                self.spawn("poison", POISON_TTL)

    # ── setup ────────────────────────────────────────────────────────────────
    def _starts(self, n):
        w, h = self.w, self.h
        if n == 1:
            return [((w // 3 + 2, h // 2), RIGHT)]
        out = []
        for i in range(n):
            y = (i + 1) * h // (n + 1)
            if i % 2 == 0:
                out.append(((w // 4 + 2, y), RIGHT))
            else:
                out.append(((w - 1 - (w // 4 + 2), y), LEFT))
        return out

    def _build_snakes(self):
        players = self.mode.players
        starts = self._starts(len(players))
        colors = assign_colors(self.opts["color"], len(players))
        bots = 0
        for i, ctrl in enumerate(players):
            head, d = starts[i]
            body = [(head[0] - d[0] * k, head[1] - d[1] * k) for k in range(3)]
            if ctrl == "p1":
                name = self.opts["name"]
            elif ctrl == "p2":
                name = "Player 2"
            else:
                name = BOT_NAMES[bots % len(BOT_NAMES)]
                bots += 1
            s = Snake(i, name, ctrl, colors[i], body, d)
            s.bot_level = self.opts["bot"]
            self.snakes.append(s)

    def nbrs(self, x, y):
        out = []
        for d in DIRS:
            nx, ny = x + d[0], y + d[1]
            if self.wrap:
                nx %= self.w
                ny %= self.h
            elif not (0 <= nx < self.w and 0 <= ny < self.h):
                continue
            out.append((d, (nx, ny)))
        return out

    def _flood(self, start, blocked):
        seen = {start}
        dq = deque([start])
        while dq:
            cur = dq.popleft()
            for _, nb in self.nbrs(*cur):
                if nb not in seen and nb not in blocked:
                    seen.add(nb)
                    dq.append(nb)
        return seen

    def _build_obstacles(self):
        dens = self.mode.obstacles
        if dens <= 0:
            return
        w, h = self.w, self.h
        reserved = set()
        for s in self.snakes:
            hx, hy = s.body[0]
            dx, dy = s.dir
            for k in range(-4, 10):
                for off in (-2, -1, 0, 1, 2):
                    if dx != 0:
                        c = (hx + dx * k, hy + off)
                    else:
                        c = (hx + off, hy + dy * k)
                    reserved.add(c)
        target = int(w * h * dens)
        cells = set()
        attempts = 0
        while len(cells) < target and attempts < target * 30:
            attempts += 1
            length = self.rng.choice((1, 2, 2, 3))
            horiz = self.rng.random() < 0.5
            x, y = self.rng.randrange(w), self.rng.randrange(h)
            seg = [(x + i, y) if horiz else (x, y + i) for i in range(length)]
            if any(not (0 <= c[0] < w and 0 <= c[1] < h) for c in seg):
                continue
            if any(c in reserved or c in cells for c in seg):
                continue
            cells.update(seg)
        self.obstacles = cells
        self._fill_pockets()

    def _fill_pockets(self):
        start = self.snakes[0].body[0]
        seen = self._flood(start, self.obstacles)
        for y in range(self.h):
            for x in range(self.w):
                if (x, y) not in seen:
                    self.obstacles.add((x, y))

    def _stays_connected(self, cell):
        obs = self.obstacles | {cell}
        free = self.w * self.h - len(obs)
        if free <= 0:
            return False
        start = self.snakes[0].body[0]
        if start in obs:
            return False
        return len(self._flood(start, obs)) == free

    def _add_obstacles(self, n):
        heads = [s.body[0] for s in self.snakes if s.alive]
        for _ in range(n):
            cells = self.free_cells()
            self.rng.shuffle(cells)
            for c in cells[:60]:
                if any(abs(c[0] - hd[0]) + abs(c[1] - hd[1]) < 6 for hd in heads):
                    continue
                if self._stays_connected(c):
                    self.obstacles.add(c)
                    break

    # ── item ─────────────────────────────────────────────────────────────────
    def free_cells(self):
        taken = set(self.obstacles)
        for s in self.snakes:
            if s.alive:
                taken.update(s.body)
        for it in self.items:
            taken.add(it.pos)
        return [(x, y) for y in range(self.h) for x in range(self.w) if (x, y) not in taken]

    def spawn(self, kind, ttl=None):
        cells = self.free_cells()
        if not cells:
            return None
        heads = [s.body[0] for s in self.snakes if s.alive]
        far = [c for c in cells
               if all(abs(c[0] - hd[0]) + abs(c[1] - hd[1]) > 2 for hd in heads)]
        pos = self.rng.choice(far or cells)
        it = Item(kind, pos, ttl)
        self.items.append(it)
        return it

    @property
    def level(self):
        return min(20, 1 + self.total_eaten // 5)

    def delay_ms(self):
        base = SPEEDS[self.opts["speed"]]
        step = ACCEL_STEP[self.opts["accel"]] if self.mode.accel else 0
        d = max(MIN_DELAY, base - (self.level - 1) * step)
        if self.slow_ticks > 0:
            d *= 1.7
        return d

    # ── input ────────────────────────────────────────────────────────────────
    def turn(self, s, d):
        if not s.alive or self.over:
            return
        last = s.queue[-1] if s.queue else s.dir
        if d == last or (d[0] == -last[0] and d[1] == -last[1]):
            return
        if len(s.queue) < 3:
            s.queue.append(d)

    # ── step ──────────────────────────────────────────────────────────────
    def step(self):
        if self.over:
            return
        self.tick += 1
        w, h = self.w, self.h
        alive = [s for s in self.snakes if s.alive]
        for s in alive:
            if s.ctrl == "bot":
                s.dir = bot_choose(self, s)
            elif s.queue:
                s.dir = s.queue.popleft()

        new = {}
        for s in alive:
            hx, hy = s.body[0]
            nx, ny = hx + s.dir[0], hy + s.dir[1]
            out = False
            if self.wrap:
                nx %= w
                ny %= h
            elif not (0 <= nx < w and 0 <= ny < h):
                out = True
            new[s.sid] = (nx, ny, out)

        item_at = {it.pos: it for it in self.items}
        grows, after = {}, {}
        for s in alive:
            nx, ny, out = new[s.sid]
            it = None if out else item_at.get((nx, ny))
            grows[s.sid] = s.grow > 0 or (it is not None and it.kind in GROW_KINDS)
            cells = list(s.body) if grows[s.sid] else list(s.body)[:-1]
            after[s.sid] = set(cells)

        dead = {}
        for s in alive:
            nx, ny, out = new[s.sid]
            cell = (nx, ny)
            cause = killer = None
            if out:
                cause = "wall"
            elif cell in self.obstacles:
                cause = "obstacle"
            elif self.mode.lethal and "ghost" not in s.effects and cell in after[s.sid]:
                cause = "self"
            else:
                for t in alive:
                    if t is s:
                        continue
                    if cell in after[t.sid]:
                        cause, killer = "snake", t
                        break
                    tn = new[t.sid]
                    if not tn[2] and cell == (tn[0], tn[1]):
                        cause, killer = "head", t
                        break
            if cause:
                dead[s.sid] = (cause, killer)

        self._died_now = []
        for s in alive:
            if s.sid in dead:
                s.alive = False
                s.cause, s.killer = dead[s.sid]
                s.dead_ttl = 0.9
                self._died_now.append(s)
                self.events.append(("death", s))
        survivors = [s for s in alive if s.alive]

        ate = {}
        for s in survivors:
            nx, ny, _ = new[s.sid]
            it = item_at.get((nx, ny))
            if it is not None:
                ate[s.sid] = it
                if it.kind == "food":
                    s.grow += 1
                elif it.kind == "bonus":
                    s.grow += 3
        for s in survivors:
            nx, ny, _ = new[s.sid]
            s.body.appendleft((nx, ny))
            if s.grow > 0:
                s.grow -= 1
            else:
                s.body.pop()
        for s in survivors:
            it = ate.get(s.sid)
            if it is not None and it in self.items:
                self._consume(s, it)

        for s in survivors:
            for k in list(s.effects):
                s.effects[k] -= 1
                if s.effects[k] <= 0:
                    del s.effects[k]
        if self.slow_ticks > 0:
            self.slow_ticks -= 1
        for it in list(self.items):
            if it.ttl is not None:
                it.ttl -= 1
                if it.ttl <= 0:
                    self.items.remove(it)
        if self.mode.poison and not self.over:
            n = sum(1 for i in self.items if i.kind == "poison")
            for _ in range(2 - n):
                self.spawn("poison", POISON_TTL)

        if self.over:
            return
        self._check_end()

    def _consume(self, s, it):
        mult = 2 if "x2" in s.effects else 1
        k = it.kind
        self.items.remove(it)
        if k == "food":
            pts = 10 * mult
            s.score += pts
            s.eaten += 1
            self.total_eaten += 1
            self.events.append(("eat", s, it.pos, "+%d" % pts, k))
            self._after_food()
        elif k == "bonus":
            pts = 50 * mult
            s.score += pts
            self.events.append(("eat", s, it.pos, "+%d" % pts, k))
        elif k == "poison":
            s.score = max(0, s.score - 10)
            for _ in range(2):
                if len(s.body) > 3:
                    s.body.pop()
            self.events.append(("eat", s, it.pos, "-10", k))
        elif k == "slow":
            self.slow_ticks = 40
            self.events.append(("eat", s, it.pos, "SLOW", k))
        elif k == "x2":
            s.effects["x2"] = 50
            self.events.append(("eat", s, it.pos, "x2", k))
        elif k == "shrink":
            for _ in range(3):
                if len(s.body) > 3:
                    s.body.pop()
            pts = 15 * mult
            s.score += pts
            self.events.append(("eat", s, it.pos, "+%d" % pts, k))
        elif k == "ghost":
            s.effects["ghost"] = 35
            self.events.append(("eat", s, it.pos, "GHOST", k))

    def _after_food(self):
        target = max(1, self.opts["foods"])
        foods = [i for i in self.items if i.kind == "food"]
        while len(foods) < target:
            it = self.spawn("food")
            if it is None:
                break
            foods.append(it)
        if not foods:
            self._end("full", None)
            return
        if self.total_eaten >= self.next_bonus:
            self.next_bonus += 5
            if not any(i.kind == "bonus" for i in self.items):
                it = self.spawn("bonus", BONUS_TTL)
                if it:
                    self.events.append(("bonus", it.pos))
        if (self.opts["powerups"] and self.mode.powerups and self.rng.random() < 0.22
                and sum(1 for i in self.items if i.kind in POWER_KINDS) < 2):
            self.spawn(self.rng.choice(POWER_KINDS), POWER_TTL)
        if self.mode.grow_obs and self.total_eaten >= self.next_obs:
            self.next_obs += 5
            self._add_obstacles(2)
        if self.level > self.level_shown:
            self.level_shown = self.level
            self.events.append(("level", self.level))

    def _check_end(self):
        alive_now = [s for s in self.snakes if s.alive]
        if len(self.snakes) == 1:
            if not alive_now:
                self._end("dead", None)
            return
        humans = [s for s in self.snakes if s.ctrl != "bot"]
        humans_out = bool(humans) and not any(s.alive for s in humans)
        if len(alive_now) <= 1 or humans_out:
            pool = alive_now or self._died_now
            winner = None
            if pool:
                top = max(s.score for s in pool)
                best = [s for s in pool if s.score == top]
                if len(best) == 1:
                    winner = best[0]
            if len(alive_now) == 1:
                winner = alive_now[0]
            self._end("win" if winner else "draw", winner)

    def _end(self, kind, winner):
        if self.over:
            return
        self.over = True
        for s in self._died_now:
            s.keep_dead = True
        self.result = {"kind": kind, "winner": winner.sid if winner else None}
        self.events.append(("over", kind))

    def update_clock(self, dt):
        if self.over:
            return
        self.elapsed += dt
        if self.time_left is not None:
            self.time_left -= dt
            if self.time_left <= 0:
                self.time_left = 0
                self._end("time", None)

    def drain_events(self):
        ev, self.events = self.events, []
        return ev


# ═════════════════════════════════════════════════════════════════════════════
#  Bot AI
# ═════════════════════════════════════════════════════════════════════════════
def _bot_blocked(g, me):
    b = set(g.obstacles)
    for t in g.snakes:
        if not t.alive:
            continue
        cells = list(t.body)
        if t is me and me.grow == 0 and len(cells) > 1:
            cells = cells[:-1]
        b.update(cells)
    for it in g.items:
        if it.kind == "poison":
            b.add(it.pos)
    return b


def _bfs(g, start, blocked):
    prev = {start: None}
    dist = {start: 0}
    dq = deque([start])
    while dq:
        cur = dq.popleft()
        for _, nb in g.nbrs(*cur):
            if nb in prev or nb in blocked:
                continue
            prev[nb] = cur
            dist[nb] = dist[cur] + 1
            dq.append(nb)
    return prev, dist


def _path(prev, start, goal):
    if goal not in prev or goal == start:
        return None
    out = []
    cur = goal
    while cur != start:
        out.append(cur)
        cur = prev[cur]
    out.reverse()
    return out


def _area(g, start, blocked):
    if start in blocked:
        return 0
    return len(g._flood(start, blocked))


def _dist(g, a, b):
    dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
    if g.wrap:
        dx = min(dx, g.w - dx)
        dy = min(dy, g.h - dy)
    return dx + dy


GROW_AMOUNT = {"food": 1, "bonus": 3}


def _safe_after(g, s, path, grow_amount):
    k = len(path)
    extra = min(s.grow, k) + grow_amount
    body = (list(reversed(path)) + list(s.body))[:len(s.body) + extra]
    if len(body) < 2:
        return True
    head, tail = body[0], body[-1]
    blk = set(g.obstacles)
    for t in g.snakes:
        if t is not s and t.alive:
            blk.update(t.body)
    for it in g.items:
        if it.kind == "poison":
            blk.add(it.pos)
    blk.update(body[:-1])
    seen = {head}
    dq = deque([head])
    while dq:
        cur = dq.popleft()
        for _, nb in g.nbrs(*cur):
            if nb == tail:
                return True
            if nb in seen or nb in blk:
                continue
            seen.add(nb)
            dq.append(nb)
    return False


def bot_choose(g, s):
    level, rng = s.bot_level, g.rng
    head = s.body[0]
    blocked = _bot_blocked(g, s)
    neck = s.body[1] if len(s.body) > 1 else None
    cands = [(d, nb) for d, nb in g.nbrs(*head) if nb not in blocked and nb != neck]
    if not cands:
        return s.dir

    if level == "easy":
        if rng.random() < 0.2:
            return rng.choice(cands)[0]
        goods = [i for i in g.items if i.kind in GOOD_KINDS]
        if not goods:
            return rng.choice(cands)[0]
        goal = min(goods, key=lambda i: _dist(g, head, i.pos)).pos
        return min(cands, key=lambda c: (_dist(g, c[1], goal), rng.random()))[0]

    danger = set()
    for t in g.snakes:
        if t is not s and t.alive:
            for _, nb in g.nbrs(*t.body[0]):
                danger.add(nb)
    safe = [c for c in cands if c[1] not in danger] or cands
    sdir = {nb: d for d, nb in safe}

    if level == "normal" and rng.random() < 0.03:
        return rng.choice(cands)[0]

    prev, dist = _bfs(g, head, blocked)
    targets = []
    for it in g.items:
        if it.kind not in GOOD_KINDS:
            continue
        d = dist.get(it.pos)
        if d is None or d == 0:
            continue
        if it.ttl is not None and d >= it.ttl:
            continue
        targets.append((d / ITEM_WEIGHT[it.kind], it))
    targets.sort(key=lambda t: t[0])

    for _, it in targets[: 4 if level == "hard" else 1]:
        path = _path(prev, head, it.pos)
        if not path or path[0] not in sdir:
            continue
        if level == "hard":
            if _safe_after(g, s, path, GROW_AMOUNT.get(it.kind, 0)):
                return sdir[path[0]]
        elif _area(g, path[0], blocked) >= len(s.body):
            return sdir[path[0]]

    tail = s.body[-1]
    if level == "hard" and s.grow == 0 and tail != head:
        path = _path(prev, head, tail)
        if path and path[0] in sdir:
            return sdir[path[0]]

    def key(c):
        d, nb = c
        return (_area(g, nb, blocked), d == s.dir, -_dist(g, nb, tail), rng.random())

    if level == "hard":
        keep = [c for c in safe if _safe_after(g, s, [c[1]], 0)]
        if keep:
            return max(keep, key=key)[0]
    return max(safe, key=key)[0]


# ═════════════════════════════════════════════════════════════════════════════
#  Pixel font (logo & countdown)
# ═════════════════════════════════════════════════════════════════════════════
FONT = {
    "K": ["#   #", "#  # ", "###  ", "#  # ", "#   #"],
    "R": ["#### ", "#   #", "#### ", "#  # ", "#   #"],
    "N": ["#   #", "##  #", "# # #", "#  ##", "#   #"],
    "L": ["#    ", "#    ", "#    ", "#    ", "#####"],
    "S": [" ####", "#    ", " ### ", "    #", "#### "],
    "A": [" ### ", "#   #", "#####", "#   #", "#   #"],
    "E": ["#####", "#    ", "#### ", "#    ", "#####"],
    "G": [" ####", "#    ", "#  ##", "#   #", " ### "],
    "O": [" ### ", "#   #", "#   #", "#   #", " ### "],
    "1": ["  #  ", " ##  ", "  #  ", "  #  ", " ### "],
    "2": [" ### ", "#   #", "  ## ", " #   ", "#####"],
    "3": ["#### ", "    #", " ### ", "    #", "#### "],
}


def big_text(text):
    rows = [""] * 5
    for i, ch in enumerate(text):
        g = FONT[ch]
        for r in range(5):
            rows[r] += (" " if i else "") + g[r]
    return [r.replace("#", "█") for r in rows]


# ═════════════════════════════════════════════════════════════════════════════
#  Color manager
# ═════════════════════════════════════════════════════════════════════════════
class Colors:
    def __init__(self):
        self.ncolors = curses.COLORS
        self.cap_pairs = max(2, min(curses.COLOR_PAIRS, 256))
        self.remap = False
        self.orig = {}
        self.overflow = False
        self.reset()

    def configure(self, precise):
        want = bool(precise == "auto" and self.ncolors >= 256
                    and not os.environ.get("KRNL_NO_REMAP")
                    and curses.can_change_color())
        if self.remap and not want:
            self.restore()
        self.remap = want
        self.reset()

    def reset(self):
        self.slots = {}
        self.pairs = {}
        self.next_slot = 16
        self.next_pair = 1
        self.overflow = False

    def color(self, h):
        c = self.slots.get(h)
        if c is not None:
            return c
        c = None
        if self.remap and self.next_slot < min(self.ncolors, 256):
            slot = self.next_slot
            self.next_slot += 1
            if slot not in self.orig:
                try:
                    self.orig[slot] = curses.color_content(slot)
                except curses.error:
                    pass
            r, g, b = hex_rgb(h)
            try:
                curses.init_color(slot, r * 1000 // 255, g * 1000 // 255, b * 1000 // 255)
                c = slot
            except curses.error:
                c = None
        if c is None:
            c = nearest_color(h, self.ncolors)
        self.slots[h] = c
        return c

    def pair(self, fg, bg):
        key = (fg, bg)
        p = self.pairs.get(key)
        if p is not None:
            return p
        if self.next_pair >= self.cap_pairs:
            self.overflow = True
            return curses.color_pair(0)
        n = self.next_pair
        try:
            curses.init_pair(n, self.color(fg), self.color(bg))
        except curses.error:
            return curses.color_pair(0)
        self.next_pair += 1
        p = curses.color_pair(n)
        self.pairs[key] = p
        return p

    def restore(self):
        for slot, rgb in self.orig.items():
            try:
                curses.init_color(slot, *rgb)
            except curses.error:
                pass


# ═════════════════════════════════════════════════════════════════════════════
#  Input
# ═════════════════════════════════════════════════════════════════════════════
ARROWS = {curses.KEY_UP: UP, curses.KEY_DOWN: DOWN, curses.KEY_LEFT: LEFT,
          curses.KEY_RIGHT: RIGHT}
WASD = {ord("w"): UP, ord("W"): UP, ord("s"): DOWN, ord("S"): DOWN,
        ord("a"): LEFT, ord("A"): LEFT, ord("d"): RIGHT, ord("D"): RIGHT}
VIM = {ord("k"): UP, ord("K"): UP, ord("j"): DOWN, ord("J"): DOWN,
       ord("h"): LEFT, ord("H"): LEFT, ord("l"): RIGHT, ord("L"): RIGHT}
KEYS_SOLO = {**ARROWS, **WASD, **VIM}
KEYS_P1_DUEL = ARROWS
KEYS_P2 = WASD
BACKSPACES = (curses.KEY_BACKSPACE, 127, 8)


def nav(k):
    if k in (curses.KEY_UP, ord("k"), ord("K"), ord("w"), ord("W")):
        return "up"
    if k in (curses.KEY_DOWN, ord("j"), ord("J"), ord("s"), ord("S")):
        return "down"
    if k in (curses.KEY_LEFT, ord("h"), ord("H"), ord("a"), ord("A")):
        return "left"
    if k in (curses.KEY_RIGHT, ord("l"), ord("L"), ord("d"), ord("D")):
        return "right"
    if k in (10, 13, curses.KEY_ENTER, ord(" ")):
        return "ok"
    if k in (27, ord("q"), ord("Q")) or k in BACKSPACES:
        return "back"
    return None


# ═════════════════════════════════════════════════════════════════════════════
#  App & drawing helpers
# ═════════════════════════════════════════════════════════════════════════════
class Popup:
    __slots__ = ("cx", "cy", "text", "color", "age", "ttl")

    def __init__(self, cx, cy, text, color, ttl=0.9):
        self.cx, self.cy, self.text, self.color = cx, cy, text, color
        self.age, self.ttl = 0.0, ttl


class Screen:
    frame_ms = 33

    def __init__(self, app):
        self.app = app

    def on_key(self, k):
        pass

    def update(self, dt):
        pass

    def draw(self):
        pass


class App:
    def __init__(self, win):
        self.win = win
        self.cfg = Config()
        self.scores = Scores()
        self.colors = Colors()
        self.stack = []
        self.running = True
        self.t = 0.0
        self._style_cache = {}
        self.rows, self.cols = win.getmaxyx()
        self.theme = THEMES[self.cfg["theme"]]
        self.apply_theme()

    # ── theme & colors ─────────────────────────────────────────────────────────
    def apply_theme(self):
        self.theme = THEMES[self.cfg["theme"]]
        self._style_cache = {}
        self.colors.configure(self.cfg["precise"])
        self._set_bkgd()
        self.win.clear()

    def _set_bkgd(self):
        self.win.bkgd(" ", self.attr("text", "bg"))

    def attr(self, fg, bg="bg", bold=False, rev=False, dim=False):
        th = self.theme
        a = self.colors.pair(th.get(fg, fg), th.get(bg, bg))
        if bold:
            a |= curses.A_BOLD
        if rev:
            a |= curses.A_REVERSE
        if dim:
            a |= curses.A_DIM
        return a

    def tone(self, h):
        return mix(h, N0, 0.28) if self.theme["light"] else h

    def snake_style(self, color, dead=False):
        key = (color, dead, self.cfg["fade"])
        st = self._style_cache.get(key)
        if st is not None:
            return st
        th = self.theme
        n = 8
        if dead:
            base = th["bad"]
            st = (mix(base, th["bright"], 0.15),
                  [mix(base, th["board"], 0.55 * i / (n - 1)) for i in range(n)], False)
        elif color == "aurora":
            cols = [self.tone(c) for c in (N11, N12, N13, N14, N7, N9, N15)]
            st = (mix(cols[0], th["bright"], 0.2), cols, True)
        elif color == "frost":
            a = [self.tone(c) for c in (N7, N8, N9, N10)]
            body = []
            for i in range(n):
                p = i / (n - 1) * (len(a) - 1)
                j = min(int(p), len(a) - 2)
                body.append(mix(a[j], a[j + 1], p - j))
            st = (mix(a[0], th["bright"], 0.25), body, False)
        else:
            base = self.tone(SNAKE_BASE.get(color, N8))
            head = mix(base, th["bright"], 0.28)
            if self.cfg["fade"] == "on":
                body = [mix(base, th["board"], 0.62 * i / (n - 1)) for i in range(n)]
            else:
                body = [base] * n
            st = (head, body, False)
        self._style_cache[key] = st
        return st

    # ── drawing primitives ──────────────────────────────────────────────────────
    def put(self, y, x, text, attr=0):
        if not text or y < 0 or y >= self.rows or x >= self.cols:
            return
        if x < 0:
            text = text[-x:]
            x = 0
        if x + len(text) > self.cols:
            text = text[:self.cols - x]
        if not text:
            return
        try:
            self.win.addstr(y, x, text, attr)
        except curses.error:
            pass

    def centered(self, y, text, attr):
        self.put(y, (self.cols - len(text)) // 2, text, attr)

    def box(self, y, x, h, w, battr, fill=None, style="round", title=None,
            tattr=None, dashed=False):
        if h < 2 or w < 2:
            return
        tl, tr, bl, br, hz, vt = BORDERS[style]
        if dashed:
            hz, vt = DASHED[style]
        for i in range(1, h - 1):
            if fill is not None:
                self.put(y + i, x + 1, " " * (w - 2), fill)
            self.put(y + i, x, vt, battr)
            self.put(y + i, x + w - 1, vt, battr)
        self.put(y, x, tl + hz * (w - 2) + tr, battr)
        self.put(y + h - 1, x, bl + hz * (w - 2) + br, battr)
        if title:
            self.put(y, x + 2, " " + title + " ", tattr if tattr is not None else battr)

    def overlay(self, cx, cy, lines, sel=None, min_w=20):
        """lines: list of (teks, fg, bold). Baris terselect ditandai › ‹."""
        w = max(min_w, max(len(t) for t, _, _ in lines) + 8)
        h = len(lines) + 2
        x, y = cx - w // 2, cy - h // 2
        fill = self.attr("text", "board")
        self.box(y, x, h, w, self.attr("accent", "board", bold=True), fill=fill)
        for i, (t, fg, bold) in enumerate(lines):
            if sel is not None and i == sel:
                t = "› " + t + " ‹"
                a = self.attr("bright", "board", bold=True)
            else:
                a = self.attr(fg, "board", bold=bold)
            self.put(y + 1 + i, x + (w - len(t)) // 2, t, a)

    def draw_header(self, section):
        self.put(0, 2, "▲", self.attr("accent", "bg", bold=True))
        self.put(0, 4, APP_NAME, self.attr("bright", "bg", bold=True))
        self.put(0, 5 + len(APP_NAME), "› " + section, self.attr("dim", "bg"))
        v = "v" + VERSION
        self.put(0, self.cols - len(v) - 2, v, self.attr("dim", "bg"))

    def draw_status(self, pills, mid="", hints=()):
        y = self.rows - 1
        base = self.attr("bar_fg", "bar_bg")
        self.put(y, 0, " " * self.cols, base)
        x = 0
        for text, col in pills:
            s = " %s " % text
            self.put(y, x, s, self.attr("pill_fg", col, bold=True))
            x += len(s)
        if mid:
            self.put(y, x + 1, mid, base)
            x += len(mid) + 1
        hints = list(hints)
        while hints:
            total = sum(len(k) + 1 + len(lab) + 3 for k, lab in hints)
            if self.cols - total > x + 3:
                break
            hints.pop()
        hx = self.cols - sum(len(k) + 1 + len(lab) + 3 for k, lab in hints)
        for k, lab in hints:
            self.put(y, hx, k, self.attr("accent", "bar_bg", bold=True))
            self.put(y, hx + len(k), " " + lab, base)
            hx += len(k) + 1 + len(lab) + 3

    def draw_too_small(self, need_cols, need_rows):
        self.draw_header("too small")
        a = self.attr("warn", "bg", bold=True)
        msgs = ["terminal too small",
                "need %dx%d, sekarang %dx%d" % (need_cols, need_rows, self.cols, self.rows)]
        y = max(1, self.rows // 2 - 1)
        for i, m in enumerate(msgs):
            self.centered(y + i, m, a if i == 0 else self.attr("dim", "bg"))

    def beep(self):
        if self.cfg["bell"] == "on":
            try:
                curses.beep()
            except curses.error:
                pass

    def game_opts(self):
        c = self.cfg
        return {"speed": c["speed"], "accel": c["accel"], "foods": int(c["foods"]),
                "powerups": c["powerups"] == "on", "bot": c["bot"],
                "name": c["name"], "color": c["color"]}

    # ── screen stack ──────────────────────────────────────────────────────────
    def push(self, screen):
        self.stack.append(screen)

    def pop(self):
        if self.stack:
            self.stack.pop()

    def quit(self):
        self.running = False

    def read_keys(self, ms):
        self.win.timeout(ms)
        keys = []
        k = self.win.getch()
        if k != -1:
            keys.append(k)
            self.win.timeout(0)
            for _ in range(64):
                k = self.win.getch()
                if k == -1:
                    break
                keys.append(k)
        return keys

    def run(self):
        self.push(MainMenu(self))
        last = time.monotonic()
        while self.running and self.stack:
            keys = self.read_keys(self.stack[-1].frame_ms)
            now = time.monotonic()
            dt = min(0.1, max(0.0, now - last))
            last = now
            self.t += dt
            self.rows, self.cols = self.win.getmaxyx()
            for k in keys:
                if not (self.running and self.stack):
                    break
                if k == curses.KEY_RESIZE:
                    self.rows, self.cols = self.win.getmaxyx()
                    self.win.clear()
                    continue
                self.stack[-1].on_key(k)
            if not (self.running and self.stack):
                break
            self.stack[-1].update(dt)
            if not (self.running and self.stack):
                break
            if self.colors.overflow:
                self.colors.reset()
                self._set_bkgd()
                self.win.clear()
            self.rows, self.cols = self.win.getmaxyx()
            self.win.erase()
            self.stack[-1].draw()
            self.win.noutrefresh()
            curses.doupdate()


# ═════════════════════════════════════════════════════════════════════════════
#  Board renderer
# ═════════════════════════════════════════════════════════════════════════════
def item_style(app, it):
    th = app.theme
    k = it.kind
    if k == "food":
        return FOOD_GLYPH[app.cfg["food"]] + " ", th["bad"], False
    if k == "bonus":
        return "★ ", th["warn"], False
    if k == "poison":
        return "✕ ", th["purple"], False
    return {"slow": ("SL", app.tone(N9), True), "x2": ("x2", app.tone(N13), True),
            "shrink": ("-3", app.tone(N14), True), "ghost": ("GH", app.tone(N15), True)}[k]


def draw_item(app, text, color, chip, bgname, y, x, bold=True, dim=False):
    if chip:
        app.put(y, x, text, app.attr("board", color, bold=True, dim=dim))
    else:
        app.put(y, x, text, app.attr(color, bgname, bold=bold, dim=dim))


def draw_board(app, g, x, y, now=0.0, popups=()):
    cfg, th = app.cfg, app.theme
    bw = g.w * 2
    app.box(y, x, g.h + 2, bw + 2, app.attr("border", "bg"), style=cfg["border"],
            dashed=g.wrap)
    grid = cfg["grid"]
    checker = grid == "checker"

    def cbg(cx, cy):
        return "board_alt" if checker and (cx + cy) % 2 else "board"

    for r in range(g.h):
        yy = y + 1 + r
        if grid == "dots":
            app.put(yy, x + 1, "· " * g.w, app.attr("grid", "board"))
        elif grid == "cross":
            app.put(yy, x + 1, "+ " * g.w, app.attr("grid", "board"))
        elif checker:
            a0, a1 = app.attr("text", "board"), app.attr("text", "board_alt")
            for c in range(g.w):
                app.put(yy, x + 1 + c * 2, "  ", a1 if (c + r) % 2 else a0)
        else:
            app.put(yy, x + 1, " " * bw, app.attr("text", "board"))

    wall = app.attr("wall", "board")
    for (cx, cy) in g.obstacles:
        app.put(y + 1 + cy, x + 1 + cx * 2, "██", wall)

    for it in g.items:
        if it.ttl is not None and it.ttl <= 12 and int(now * 6) % 2:
            continue
        text, color, chip = item_style(app, it)
        cx, cy = it.pos
        draw_item(app, text, color, chip, cbg(cx, cy), y + 1 + cy, x + 1 + cx * 2)

    body_style = cfg["body"]
    for s in g.snakes:
        dead = not s.alive
        if dead and not (s.keep_dead or s.dead_ttl > 0):
            continue
        blink_off = dead and s.dead_ttl > 0 and int(now * 10) % 2
        head_c, shades, cyc = app.snake_style(s.color, dead=dead)
        n = len(shades)
        L = len(s.body)
        ghost = (not dead) and "ghost" in s.effects and int(now * 8) % 2
        cells = list(s.body)
        for i in range(L - 1, -1, -1):
            cx, cy = cells[i]
            if i == 0:
                col = head_c
                glyph = "◉ " if body_style == "beads" else "██"
            else:
                col = shades[(i - 1) % n] if cyc else shades[min(n - 1, (i * (n - 1)) // max(1, L - 1))]
                if body_style == "beads":
                    glyph = "● "
                elif body_style == "soft":
                    glyph = "▓▓"
                elif body_style == "stripe":
                    glyph = "██" if i % 2 else "▓▓"
                else:
                    glyph = "██"
            if blink_off:
                col = mix(col, th["board"], 0.5)
            a = app.attr(col, cbg(cx, cy), bold=(i == 0), dim=bool(ghost))
            app.put(y + 1 + cy, x + 1 + cx * 2, glyph, a)

    for p in popups:
        px = x + 1 + p.cx * 2 + 1 - len(p.text) // 2
        px = clamp(px, x + 1, x + bw - len(p.text))
        py = max(y + 1, y + 1 + p.cy - int(p.age * 3))
        app.put(py, px, p.text, app.attr(p.color, "board", bold=True))


def board_dims(rows, cols, cfg):
    side = cfg["sidebar"] == "on" and (cols - 7 - SIDEBAR_W) // 2 >= 14
    max_w = (cols - 7 - SIDEBAR_W) // 2 if side else (cols - 6) // 2
    max_w = max(MIN_W, max_w)
    max_h = max(MIN_H, rows - 6)
    pref = cfg["board"]
    if pref == "auto":
        w, h = min(40, max_w), min(24, max_h)
    else:
        pw, ph = BOARD_PRESETS[pref]
        w, h = min(pw, max_w), min(ph, max_h)
    return max(MIN_W, w), max(MIN_H, h), side


def make_preview(app):
    g = Game(MODE_MAP["classic"], 12, 7, app.game_opts(), rng=random.Random(7))
    g.items = [Item("food", (10, 2)), Item("bonus", (2, 1), 99),
               Item("poison", (10, 5), 99), Item("x2", (1, 3), 99)]
    g.obstacles = {(5, 1), (5, 2)}
    s = g.snakes[0]
    s.body = deque([(8, 3), (7, 3), (6, 3), (6, 4), (5, 4), (4, 4), (4, 5), (3, 5), (2, 5)])
    s.dir = RIGHT
    return g


# ═════════════════════════════════════════════════════════════════════════════
#  Screen: Main menu
# ═════════════════════════════════════════════════════════════════════════════
class Demo:
    def __init__(self, app, w=16, h=10):
        self.app, self.w, self.h = app, w, h
        self.acc = 0.0
        self.wait = 0.0
        self.reset()

    def reset(self):
        opts = dict(self.app.game_opts())
        opts.update(foods=2, powerups=False, bot="hard")
        self.g = Game(DEMO_MODE, self.w, self.h, opts)
        self.acc = self.wait = 0.0

    def update(self, dt):
        g = self.g
        g.events.clear()
        if g.over:
            self.wait += dt
            if self.wait > 1.3:
                self.reset()
            return
        self.acc += dt
        n = 0
        while self.acc >= 0.085 and n < 4:
            g.step()
            self.acc -= 0.085
            n += 1
        if n == 4:
            self.acc = 0.0
        g.events.clear()
        for s in g.snakes:
            if not s.alive:
                s.dead_ttl = max(0.0, s.dead_ttl - dt)


def draw_logo(app, y):
    k, s = big_text("KRNL"), big_text("SNAKE")
    gap = 4
    w1, w2 = len(k[0]), len(s[0])
    total = w1 + gap + w2
    x0 = (app.cols - total) // 2
    th = app.theme
    anim = app.cfg["anim"] == "on"
    sweep = (app.t * 24) % (total + 36) - 12 if anim else -99
    for r in range(5):
        c1 = mix(th["accent"], th["accent2"], r / 4)
        c2 = mix(th["good"], th["teal"], r / 4)
        for text, col, ox in ((k[r], c1, 0), (s[r], c2, w1 + gap)):
            i = 0
            while i < len(text):
                hl = abs(ox + i - sweep) <= 2
                j = i
                while j < len(text) and (abs(ox + j - sweep) <= 2) == hl:
                    j += 1
                chunk = text[i:j]
                if chunk.strip():
                    app.put(y + r, x0 + ox + i, chunk,
                            app.attr(th["bright"] if hl else col, "bg", bold=True))
                i = j


class MainMenu(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.sel = 0
        self.demo = None

    @property
    def frame_ms(self):
        return 33 if self.app.cfg["anim"] == "on" else 250

    def items(self):
        last = MODE_MAP[self.app.cfg["last_mode"]]
        return [("Start Game", "select a mode"), ("Quick Play", last.name),
                ("Watch Bots", "bot berplay"), ("Leaderboard", ""),
                ("Settings", ""), ("Bantuan", ""), ("Quit", "")]

    def activate(self, i):
        app = self.app
        if i == 0:
            app.push(ModeSelect(app))
        elif i == 1:
            app.push(GameScreen(app, MODE_MAP[app.cfg["last_mode"]]))
        elif i == 2:
            app.push(GameScreen(app, MODE_MAP["bot_watch"]))
        elif i == 3:
            app.push(ScoresScreen(app))
        elif i == 4:
            app.push(SettingsScreen(app))
        elif i == 5:
            app.push(HelpScreen(app))
        else:
            app.quit()

    def on_key(self, k):
        n = len(self.items())
        if ord("1") <= k <= ord("0") + n:
            self.sel = k - ord("1")
            self.activate(self.sel)
            return
        a = nav(k)
        if a == "up":
            self.sel = (self.sel - 1) % n
        elif a == "down":
            self.sel = (self.sel + 1) % n
        elif a == "ok":
            self.activate(self.sel)
        elif a == "back":
            self.app.quit()

    def demo_visible(self):
        a = self.app
        return a.cols >= 78 and a.rows >= 24 and a.cfg["anim"] == "on"

    def update(self, dt):
        if self.demo_visible():
            if self.demo is None:
                self.demo = Demo(self.app)
            self.demo.update(dt)
        else:
            self.demo = None

    def draw(self):
        app = self.app
        rows, cols = app.rows, app.cols
        if cols < MIN_COLS or rows < MIN_ROWS:
            app.draw_too_small(MIN_COLS, MIN_ROWS)
            return
        app.draw_header("menu")
        big = cols >= 62 and rows >= 22
        demo = big and self.demo_visible() and self.demo is not None
        if big:
            ly = 3 if rows < 28 else 4
            draw_logo(app, ly)
            app.centered(ly + 6, "terminal snake · nord edition", app.attr("dim", "bg"))
            my = ly + 9
        else:
            app.centered(2, "▲ " + APP_NAME, app.attr("accent", "bg", bold=True))
            app.centered(3, "terminal snake · nord edition", app.attr("dim", "bg"))
            my = 5
        mw = min(34, cols - 4)
        total = mw + (6 + self.demo.w * 2 + 2 if demo else 0)
        x0 = (cols - total) // 2
        items = self.items()
        for i, (label, hint) in enumerate(items):
            yy = my + i
            if i == self.sel:
                bgn = "sel_bg"
                app.put(yy, x0, " " * mw, app.attr("text", bgn))
                app.put(yy, x0, "▌", app.attr("accent", bgn, bold=True))
                app.put(yy, x0 + 2, str(i + 1), app.attr("accent", bgn, bold=True))
                app.put(yy, x0 + 5, label, app.attr("bright", bgn, bold=True))
                if hint:
                    app.put(yy, x0 + mw - len(hint) - 1, hint, app.attr("accent", bgn))
            else:
                app.put(yy, x0 + 2, str(i + 1), app.attr("dim", "bg"))
                app.put(yy, x0 + 5, label, app.attr("text", "bg"))
                if hint:
                    app.put(yy, x0 + mw - len(hint) - 1, hint, app.attr("dim", "bg"))
        best = app.scores.best("classic")
        foot = "halo, %s" % app.cfg["name"]
        if best:
            foot += "  ·  classic best %s" % fmt_num(best)
        app.put(my + len(items) + 1, x0 + 2, trunc(foot, mw - 2), app.attr("dim", "bg"))
        if demo:
            dx = x0 + mw + 6
            dy = my - 1
            if dy + self.demo.h + 2 <= rows - 1:
                draw_board(app, self.demo.g, dx, dy, app.t)
        app.draw_status([(APP_NAME, "accent")], "",
                        [("↑↓", "select"), ("enter", "buka"), ("1-7", "fast"), ("q", "quit")])


# ═════════════════════════════════════════════════════════════════════════════
#  Screen: Mode selection
# ═════════════════════════════════════════════════════════════════════════════
class ModeSelect(Screen):
    frame_ms = 200

    def __init__(self, app):
        super().__init__(app)
        self.sel = MODES.index(MODE_MAP[app.cfg["last_mode"]])

    def on_key(self, k):
        a = nav(k)
        n = len(MODES)
        if a == "up":
            self.sel = (self.sel - 1) % n
        elif a == "down":
            self.sel = (self.sel + 1) % n
        elif a == "ok":
            m = MODES[self.sel]
            self.app.cfg.set("last_mode", m.key)
            self.app.push(GameScreen(self.app, m))
        elif a == "back":
            self.app.pop()

    def rules(self, m):
        out = [("walls", "wrap-around" if m.wrap else "medeadkan")]
        if m.obstacles:
            out.append(("obstacles", "increase each level" if m.grow_obs else "ada"))
        if m.timer:
            out.append(("time", "%d detik" % m.timer))
        if m.poison:
            out.append(("poison", "ada di papan"))
        if not m.lethal:
            out.append(("dead", "unavailable"))
        out.append(("score", "tersave" if m.scored else "tidak dicatat"))
        return out

    def draw(self):
        app = self.app
        rows, cols = app.rows, app.cols
        if cols < MIN_COLS or rows < MIN_ROWS:
            app.draw_too_small(MIN_COLS, MIN_ROWS)
            return
        app.draw_header("select a mode")
        app.put(2, 3, "SELECT MODE", app.attr("bright", "bg", bold=True))
        wide = cols >= 70
        lw = 30 if wide else min(cols - 6, 44)
        x0 = 3 if wide else (cols - lw) // 2
        vis = max(3, rows - 7)
        top = clamp(self.sel - vis // 2, 0, max(0, len(MODES) - vis))
        for row, i in enumerate(range(top, min(len(MODES), top + vis))):
            m = MODES[i]
            yy = 4 + row
            if i == self.sel:
                app.put(yy, x0, " " * lw, app.attr("text", "sel_bg"))
                app.put(yy, x0, "▌", app.attr("accent", "sel_bg", bold=True))
                app.put(yy, x0 + 2, m.name, app.attr("bright", "sel_bg", bold=True))
                app.put(yy, x0 + lw - len(m.tag) - 1, m.tag, app.attr("accent", "sel_bg", bold=True))
            else:
                app.put(yy, x0 + 2, m.name, app.attr("text", "bg"))
                app.put(yy, x0 + lw - len(m.tag) - 1, m.tag, app.attr("dim", "bg"))
        if len(MODES) > vis:
            if top > 0:
                app.put(3, x0 + lw - 2, "▲", app.attr("dim", "bg"))
            if top + vis < len(MODES):
                app.put(4 + vis, x0 + lw - 2, "▼", app.attr("dim", "bg"))
        m = MODES[self.sel]
        if wide:
            px = x0 + lw + 3
            pw = cols - px - 3
            ph = min(rows - 6, 16)
            app.box(3, px, ph, pw, app.attr("border", "bg"), title=m.name,
                    tattr=app.attr("accent", "bg", bold=True))
            yy = 5
            for line in textwrap.wrap(m.desc, pw - 4):
                app.put(yy, px + 2, line, app.attr("text", "bg"))
                yy += 1
            yy += 1
            app.put(yy, px + 2, "PLAYERS  ", app.attr("dim", "bg"))
            app.put(yy, px + 10, m.players_label, app.attr("bright", "bg", bold=True))
            yy += 1
            for k, v in self.rules(m):
                if yy >= 3 + ph - 3:
                    break
                app.put(yy, px + 2, k.upper().ljust(8), app.attr("dim", "bg"))
                app.put(yy, px + 10, v, app.attr("text", "bg"))
                yy += 1
            if m.scored and yy < 3 + ph - 2:
                yy += 1
                best = app.scores.best(m.key)
                app.put(yy, px + 2, "BEST    ", app.attr("dim", "bg"))
                app.put(yy, px + 10, fmt_num(best) if best else "—",
                        app.attr("good", "bg", bold=True))
        else:
            for i, line in enumerate(textwrap.wrap(m.desc, cols - 6)[:2]):
                app.put(rows - 4 + i, 3, line, app.attr("dim", "bg"))
        app.draw_status([(APP_NAME, "accent"), ("MODE", "good")], "",
                        [("↑↓", "select"), ("enter", "play"), ("esc", "back")])


# ═════════════════════════════════════════════════════════════════════════════
#  Screen: Settings
# ═════════════════════════════════════════════════════════════════════════════
class SettingsScreen(Screen):
    frame_ms = 100

    def __init__(self, app):
        super().__init__(app)
        self.sel = self._next(-1, 1)
        self.top = 0
        self.editing = False
        self.buf = ""
        self.confirm = None
        self.prev = None
        self.msg = ""
        self.msg_ttl = 0.0

    def _next(self, i, step):
        n = len(SETTINGS_UI)
        for _ in range(n):
            i = (i + step) % n
            if SETTINGS_UI[i][0] != "sec":
                return i
        return 0

    def update(self, dt):
        if self.msg_ttl > 0:
            self.msg_ttl -= dt

    def flash(self, text):
        self.msg, self.msg_ttl = text, 2.0

    def change(self, step):
        item = SETTINGS_UI[self.sel]
        if item[0] != "choice":
            return
        key = item[1]
        opts = [c[0] for c in CHOICES[key]]
        cur = opts.index(self.app.cfg[key]) if self.app.cfg[key] in opts else 0
        val = opts[(cur + step) % len(opts)]
        self.app.cfg.set(key, val)
        if key in ("theme", "precise"):
            self.app.apply_theme()
        self.prev = None

    def on_key(self, k):
        app = self.app
        if self.confirm:
            if k in (ord("y"), ord("Y")):
                if self.confirm == "scores":
                    app.scores.reset()
                    self.flash("leaderboard direset")
                else:
                    app.cfg.reset()
                    app.apply_theme()
                    self.prev = None
                    self.flash("settings reset")
            self.confirm = None
            return
        if self.editing:
            if k in (10, 13, curses.KEY_ENTER):
                app.cfg.set("name", clean_name(self.buf, app.cfg["name"]))
                self.editing = False
                self.prev = None
            elif k == 27:
                self.editing = False
            elif k in BACKSPACES:
                self.buf = self.buf[:-1]
            elif 32 <= k < 127 and len(self.buf) < 12:
                self.buf += chr(k)
            return
        a = nav(k)
        if a == "up":
            self.sel = self._next(self.sel, -1)
        elif a == "down":
            self.sel = self._next(self.sel, 1)
        elif a == "left":
            self.change(-1)
        elif a == "right":
            self.change(1)
        elif a == "ok":
            item = SETTINGS_UI[self.sel]
            if item[0] == "choice":
                self.change(1)
            elif item[0] == "text":
                self.editing, self.buf = True, app.cfg["name"]
            elif item[0] == "action":
                if item[1] == "back":
                    app.pop()
                elif item[1] == "reset_scores":
                    self.confirm = "scores"
                else:
                    self.confirm = "cfg"
        elif a == "back":
            app.pop()

    def draw(self):
        app = self.app
        rows, cols = app.rows, app.cols
        if cols < MIN_COLS or rows < MIN_ROWS:
            app.draw_too_small(MIN_COLS, MIN_ROWS)
            return
        app.draw_header("settings")
        app.put(2, 3, "SETTINGS", app.attr("bright", "bg", bold=True))
        pv = cols >= 82 and rows >= 22
        lw = 46 if pv else min(52, cols - 6)
        x0 = 3 if pv else (cols - lw) // 2
        vis = max(3, rows - 8)
        n = len(SETTINGS_UI)
        if self.sel < self.top:
            self.top = self.sel
        if self.sel >= self.top + vis:
            self.top = self.sel - vis + 1
        self.top = clamp(self.top, 0, max(0, n - vis))
        for row, i in enumerate(range(self.top, min(n, self.top + vis))):
            item = SETTINGS_UI[i]
            yy = 4 + row
            if item[0] == "sec":
                app.put(yy, x0, "── " + item[1] + " " + "─" * max(0, lw - len(item[1]) - 4),
                        app.attr("dim", "bg", bold=True))
                continue
            sel = i == self.sel
            bgn = "sel_bg" if sel else "bg"
            if sel:
                app.put(yy, x0, " " * lw, app.attr("text", bgn))
                app.put(yy, x0, "▌", app.attr("accent", bgn, bold=True))
            label = item[2]
            app.put(yy, x0 + 2, label, app.attr("bright" if sel else "text", bgn, bold=sel))
            if item[0] == "choice":
                key = item[1]
                cur = app.cfg[key]
                text = dict(CHOICES[key]).get(cur, cur)
                shown = "‹ %s ›" % text if sel else text
                vx = x0 + lw - len(shown) - 2
                if key == "color":
                    head_c, shades, _ = app.snake_style(cur)
                    app.put(yy, vx - 3, "██", app.attr(head_c, bgn, bold=True))
                app.put(yy, vx, shown, app.attr("accent" if sel else "dim", bgn, bold=sel))
            elif item[0] == "text":
                if self.editing and sel:
                    shown = "[ %s%s ]" % (self.buf, "▏" if int(app.t * 2) % 2 == 0 else " ")
                    col = "warn"
                else:
                    shown = app.cfg["name"]
                    col = "accent" if sel else "dim"
                app.put(yy, x0 + lw - len(shown) - 2, shown, app.attr(col, bgn, bold=sel))
            elif item[0] == "action":
                hint = "›" if sel else ""
                app.put(yy, x0 + lw - len(hint) - 2, hint, app.attr("accent", bgn, bold=True))
        if self.top > 0:
            app.put(3, x0 + lw - 2, "▲", app.attr("dim", "bg"))
        if self.top + vis < n:
            app.put(4 + vis, x0 + lw - 2, "▼", app.attr("dim", "bg"))

        if pv:
            if self.prev is None:
                self.prev = make_preview(app)
            px = x0 + lw + 5
            app.put(3, px, "PRATINJAU", app.attr("dim", "bg", bold=True))
            draw_board(app, self.prev, px, 4, app.t)
            ly = 4 + self.prev.h + 3
            legend = [("food", "food +10"), ("bonus", "bonus +50"),
                      ("poison", "poison -10"), ("x2", "double score")]
            for i, (kind, label) in enumerate(legend):
                text, color, chip = item_style(app, Item(kind, (0, 0)))
                draw_item(app, text, color, chip, "bg", ly + i, px + 1)
                app.put(ly + i, px + 5, label, app.attr("text", "bg"))

        if self.confirm:
            what = "leaderboard" if self.confirm == "scores" else "settings"
            app.overlay(cols // 2, rows // 2,
                        [("Reset %s?" % what, "warn", True), ("", "text", False),
                         ("y ya     n tidak", "dim", False)], min_w=30)
        if self.msg_ttl > 0 and self.msg:
            app.centered(rows - 3, " %s " % self.msg, app.attr("pill_fg", "good", bold=True))
        hints = [("←→", "change"), ("↑↓", "select"), ("esc", "back")]
        if self.editing:
            hints = [("enter", "save"), ("esc", "cancel")]
        app.draw_status([(APP_NAME, "accent"), ("SETELAN", "warn")], "", hints)


# ═════════════════════════════════════════════════════════════════════════════
#  Screen: Leaderboard & help
# ═════════════════════════════════════════════════════════════════════════════
class ScoresScreen(Screen):
    frame_ms = 200

    def __init__(self, app):
        super().__init__(app)
        self.tabs = [m for m in MODES if m.scored]
        self.i = 0

    def on_key(self, k):
        a = nav(k)
        n = len(self.tabs)
        if a in ("left", "up"):
            self.i = (self.i - 1) % n
        elif a in ("right", "down", "ok"):
            self.i = (self.i + 1) % n
        elif a == "back":
            self.app.pop()

    def draw(self):
        app = self.app
        rows, cols = app.rows, app.cols
        if cols < MIN_COLS or rows < MIN_ROWS:
            app.draw_too_small(MIN_COLS, MIN_ROWS)
            return
        app.draw_header("leaderboard")
        app.centered(2, "LEADERBOARD", app.attr("bright", "bg", bold=True))
        m = self.tabs[self.i]
        app.centered(4, "‹  %s  ›" % m.name, app.attr("accent", "bg", bold=True))
        dots = " ".join("●" if i == self.i else "○" for i in range(len(self.tabs)))
        app.centered(5, dots, app.attr("dim", "bg"))
        w = min(56, cols - 6)
        x0 = (cols - w) // 2
        head = "%-3s %-13s %8s %5s  %-10s" % ("#", "NAME", "SCORE", "PJG", "TANGGAL")
        app.put(7, x0, head[:w], app.attr("dim", "bg", bold=True))
        app.put(8, x0, "─" * w, app.attr("border", "bg"))
        top = app.scores.top(m.key)
        if not top:
            app.centered(10, "belum ada score — ayo play!", app.attr("dim", "bg"))
        for r, e in enumerate(top[:max(0, rows - 14)]):
            row = "%-3d %-13s %8s %5d  %-10s" % (r + 1, trunc(e["name"], 13),
                                                 fmt_num(e["score"]), e["length"], e["date"])
            fg = ("warn", "text", "orange")[r] if r < 3 else "text"
            app.put(9 + r, x0, row[:w], app.attr(fg, "bg", bold=r < 3))
        st = app.scores.stats
        foot = "total game %s  ·  makanan %s  ·  time play %s" % (
            fmt_num(st["games"]), fmt_num(st["food"]), fmt_long(st["seconds"]))
        app.centered(rows - 3, trunc(foot, cols - 4), app.attr("dim", "bg"))
        app.draw_status([(APP_NAME, "accent"), ("SCORE", "warn")], "",
                        [("←→", "mode"), ("esc", "back")])


class HelpScreen(Screen):
    frame_ms = 200

    def __init__(self, app):
        super().__init__(app)
        self.scroll = 0

    def lines(self):
        app = self.app
        fglyph = FOOD_GLYPH[app.cfg["food"]]
        home = os.path.expanduser("~")
        return [
            [("h", "KONTROL")],
            [("k", "↑ ↓ ← →"), ("t", "  "), ("k", "W A S D"), ("t", "  "), ("k", "H J K L"),
             ("d", "   move snake")],
            [("t", "2-player duel:  "), ("k", "P1 panah"), ("t", "  ·  "), ("k", "P2 W A S D")],
            [("k", "P"), ("t", " / "), ("k", "Esc"), ("t", "  pause & menu     "),
             ("k", "R"), ("t", "  play lagi")],
            [("k", "+"), ("t", " / "), ("k", "-"), ("t", "  kefastan tontonan (Watch Bots)")],
            [("t", "")],
            [("h", "ITEM")],
            [("food", fglyph + " "), ("t", " food  +10, snake grows")],
            [("bonus", "★ "), ("t", " bonus  +50, disappears over time")],
            [("poison", "✕ "), ("t", " poison  -10 score, ekor memendek")],
            [("x2", "x2"), ("t", " double  "), ("slow", "SL"), ("t", " slow-mo  "),
             ("shrink", "-3"), ("t", " pangkas  "), ("ghost", "GH"), ("t", " hantu")],
            [("t", "")],
            [("h", "TIPS")],
            [("t", "Level increases every 5 foods, and the game gets faster.")],
            [("t", "Portal: exit one side and enter from the opposite side.")],
            [("t", "Bot difficulty and appearance can be changed in Settings.")],
            [("t", "")],
            [("d", "%s v%s · %s" % (APP_NAME, VERSION,
                                    os.path.dirname(config_path()).replace(home, "~")))],
        ]

    def on_key(self, k):
        a = nav(k)
        if a == "up":
            self.scroll = max(0, self.scroll - 1)
        elif a == "down":
            self.scroll += 1
        elif a in ("back", "ok", "left", "right"):
            self.app.pop()

    def draw(self):
        app = self.app
        rows, cols = app.rows, app.cols
        if cols < MIN_COLS or rows < MIN_ROWS:
            app.draw_too_small(MIN_COLS, MIN_ROWS)
            return
        app.draw_header("bantuan")
        app.put(2, 3, "HELP", app.attr("bright", "bg", bold=True))
        lines = self.lines()
        vis = max(3, rows - 6)
        self.scroll = clamp(self.scroll, 0, max(0, len(lines) - vis))
        x0 = max(3, (cols - 58) // 2)
        for r, line in enumerate(lines[self.scroll:self.scroll + vis]):
            x = x0
            for style, text in line:
                if style == "h":
                    a = app.attr("accent", "bg", bold=True)
                elif style == "k":
                    a = app.attr("bright", "sel_bg", bold=True)
                elif style == "d":
                    a = app.attr("dim", "bg")
                elif style == "t":
                    a = app.attr("text", "bg")
                else:
                    t, color, chip = item_style(app, Item(style, (0, 0)))
                    if chip:
                        a = app.attr("board", color, bold=True)
                    else:
                        a = app.attr(color, "bg", bold=True)
                app.put(4 + r, x, text, a)
                x += len(text)
        if self.scroll > 0:
            app.put(3, cols - 4, "▲", app.attr("dim", "bg"))
        if self.scroll + vis < len(lines):
            app.put(4 + vis, cols - 4, "▼", app.attr("dim", "bg"))
        app.draw_status([(APP_NAME, "accent"), ("HELP", "good")], "",
                        [("↑↓", "gulir"), ("esc", "back")])


# ═════════════════════════════════════════════════════════════════════════════
#  Screen: Game
# ═════════════════════════════════════════════════════════════════════════════
COUNT_STEP = 0.55


class GameScreen(Screen):
    @property
    def frame_ms(self):
        return 25 if self.phase in ("play", "count", "dying") else 100

    def __init__(self, app, mode, wins=None):
        super().__init__(app)
        self.mode = mode
        self.wins = wins if wins is not None else {}
        self.mults = [0.5, 1, 2, 4, 8]
        self.mult_i = 1
        self.new_round()

    def new_round(self):
        app = self.app
        w, h, self.side = board_dims(app.rows, app.cols, app.cfg)
        self.g = Game(self.mode, w, h, app.game_opts())
        self.phase = "ready"
        self.acc = 0.0
        self.t_phase = 0.0
        self.popups = []
        self.menu_idx = 0
        self.saved = False
        self.records = {}
        self.prev_best = app.scores.best(self.mode.key)
        if not self.mode.has_human:
            self.start()

    def start(self):
        self.t_phase = 0.0
        self.acc = 0.0
        self.phase = "count" if self.app.cfg["countdown"] == "on" else "play"

    # ── layout ───────────────────────────────────────────────────────────────
    def layout(self):
        app, g = self.app, self.g
        bw, bh = g.w * 2 + 2, g.h + 2
        total = bw + (3 + SIDEBAR_W if self.side else 0)
        fits = app.cols >= total + 2 and app.rows >= bh + 4
        x0 = max(1, (app.cols - total) // 2)
        y0 = 2 + max(0, (app.rows - 4 - bh) // 2)
        return {"fits": fits, "x": x0, "y": y0, "bw": bw, "bh": bh,
                "need_cols": total + 2, "need_rows": bh + 4}

    # ── input ────────────────────────────────────────────────────────────────
    def human_keys(self):
        """-> list (snake, keymap)"""
        out = []
        duel = self.mode.players == ("p1", "p2")
        for s in self.g.snakes:
            if s.ctrl == "p1":
                out.append((s, KEYS_P1_DUEL if duel else KEYS_SOLO))
            elif s.ctrl == "p2":
                out.append((s, KEYS_P2))
        return out

    def on_key(self, k):
        ph = self.phase
        a = nav(k)
        if ph in ("ready", "count", "play"):
            if ph == "play" and (k in (ord("p"), ord("P"), 27, ord(" "), ord("q"), ord("Q"))):
                self.phase, self.menu_idx = "pause", 0
                return
            if ph in ("ready", "count") and k in (27, ord("q"), ord("Q")):
                self.app.pop()
                return
            if self.mode.key == "bot_watch" and ph == "play":
                if k in (ord("+"), ord("=")):
                    self.mult_i = min(len(self.mults) - 1, self.mult_i + 1)
                elif k in (ord("-"), ord("_")):
                    self.mult_i = max(0, self.mult_i - 1)
            moved = False
            for s, km in self.human_keys():
                d = km.get(k)
                if d is not None:
                    self.g.turn(s, d)
                    moved = True
            if ph == "ready" and (moved or k in (10, 13, curses.KEY_ENTER, ord(" "))):
                self.start()
        elif ph == "pause":
            if a == "up":
                self.menu_idx = (self.menu_idx - 1) % 3
            elif a == "down":
                self.menu_idx = (self.menu_idx + 1) % 3
            elif k in (ord("p"), ord("P"), 27):
                self.resume()
            elif a == "ok":
                self.pause_choose(self.menu_idx)
            elif k in (ord("r"), ord("R")):
                self.new_round()
            elif k in (ord("m"), ord("M"), ord("q"), ord("Q")):
                self.app.pop()
        elif ph == "over":
            if k in (ord("r"), ord("R")) or (a == "ok" and self.menu_idx == 0):
                self.new_round()
            elif k in (ord("m"), ord("M"), 27, ord("q"), ord("Q")) or (a == "ok" and self.menu_idx == 1):
                self.app.pop()
            elif a in ("up", "down"):
                self.menu_idx = 1 - self.menu_idx

    def resume(self):
        self.phase = "play"
        self.acc = 0.0

    def pause_choose(self, i):
        if i == 0:
            self.resume()
        elif i == 1:
            self.new_round()
        else:
            self.app.pop()

    # ── update ───────────────────────────────────────────────────────────────
    def update(self, dt):
        app, g = self.app, self.g
        lay = self.layout()
        for p in self.popups:
            p.age += dt
        self.popups = [p for p in self.popups if p.age < p.ttl]
        for s in g.snakes:
            if not s.alive and s.dead_ttl > 0:
                s.dead_ttl = max(0.0, s.dead_ttl - dt)
        if not lay["fits"]:
            if self.phase in ("play", "count"):
                self.phase, self.menu_idx = "pause", 0
            return
        if self.phase == "count":
            self.t_phase += dt
            if self.t_phase >= COUNT_STEP * 4:
                self.phase = "play"
                self.acc = 0.0
        elif self.phase == "play":
            mult = self.mults[self.mult_i] if self.mode.key == "bot_watch" else 1
            g.update_clock(dt)
            self.acc += dt * mult
            n = 0
            while not g.over and self.acc >= g.delay_ms() / 1000.0 and n < 5:
                self.acc -= g.delay_ms() / 1000.0
                g.step()
                n += 1
            if n == 5:
                self.acc = 0.0
            self.process_events()
            if g.over:
                self.phase = "dying"
                self.t_phase = 0.0
                self.finish()
        elif self.phase == "dying":
            self.t_phase += dt
            self.process_events()
            if self.t_phase >= 0.9:
                self.phase = "over"
                self.menu_idx = 0

    def process_events(self):
        app, g = self.app, self.g
        th = app.theme
        for ev in g.drain_events():
            kind = ev[0]
            if kind == "eat":
                _, s, pos, text, k = ev
                col = {"food": th["good"], "bonus": th["warn"], "poison": th["purple"]}.get(
                    k, th["accent"])
                self.popups.append(Popup(pos[0], pos[1], text, col))
                if s.ctrl != "bot":
                    app.beep()
            elif kind == "death":
                if ev[1].ctrl != "bot":
                    app.beep()
            elif kind == "level":
                self.popups.append(Popup(g.w // 2, g.h // 2, "LEVEL %d" % ev[1],
                                         th["accent"], ttl=1.2))
            elif kind == "bonus":
                self.popups.append(Popup(ev[1][0], ev[1][1], "★", th["warn"], ttl=0.8))

    def finish(self):
        if self.saved:
            return
        self.saved = True
        app, g = self.app, self.g
        humans = [s for s in g.snakes if s.ctrl != "bot"]
        if humans:
            st = app.scores.stats
            st["games"] += 1
            st["food"] += sum(s.eaten for s in g.snakes if s.ctrl != "bot")
            st["seconds"] += int(g.elapsed)
        for s in humans:
            if self.mode.scored and s.score > 0:
                rank = app.scores.add(self.mode.key, s.name, s.score, len(s.body))
                self.records[s.sid] = (rank, s.score > self.prev_best and rank == 1)
        r = g.result or {}
        if r.get("winner") is not None:
            self.wins[r["winner"]] = self.wins.get(r["winner"], 0) + 1
        app.scores.save()

    # ── draw ─────────────────────────────────────────────────────────────────
    def draw(self):
        app, g = self.app, self.g
        lay = self.layout()
        app.draw_header(self.mode.name.lower())
        if not lay["fits"]:
            app.draw_too_small(lay["need_cols"], lay["need_rows"])
            return
        x, y, bw, bh = lay["x"], lay["y"], lay["bw"], lay["bh"]
        now = app.t
        draw_board(app, g, x, y, now, self.popups)
        if self.side:
            self.draw_sidebar(x + bw + 3, y, bh)
        else:
            self.draw_hud()
        cx, cy = x + bw // 2, y + bh // 2
        ph = self.phase
        if ph == "ready":
            app.overlay(cx, cy, [(self.mode.name.upper(), "accent", True), ("", "text", False),
                                 ("Ready?", "bright", True),
                                 ("press an arrow key", "dim", False),
                                 ("or press Enter to start", "dim", False)], min_w=24)
        elif ph == "count":
            idx = int(self.t_phase / COUNT_STEP)
            label = ("3", "2", "1", "GO")[min(idx, 3)]
            art = ["".join(ch * 2 for ch in line) for line in big_text(label)]
            ax = cx - len(art[0]) // 2
            for r, line in enumerate(art):
                app.put(cy - 2 + r, ax, line, app.attr("accent" if label != "GO" else "good",
                                                       "board", bold=True))
        elif ph == "pause":
            items = ["Resume", "Restart", "Main Menu"]
            lines = [("PAUSED", "warn", True), ("", "text", False)]
            lines += [(t, "text", False) for t in items]
            app.overlay(cx, cy, lines, sel=self.menu_idx + 2, min_w=24)
        elif ph == "over":
            self.draw_over(cx, cy)
        self.draw_status_bar()

    def result_lines(self):
        g, m = self.g, self.mode
        r = g.result or {}
        kind = r.get("kind")
        lines = []
        if m.versus:
            w = r.get("winner")
            if w is None:
                lines.append(("DRAW", "warn", True))
            else:
                ws = g.snakes[w]
                lines.append(("%s WINS" % trunc(ws.name.upper(), 12), "good", True))
            lines.append(("", "text", False))
            for s in g.snakes:
                tag = "%s  %s" % (trunc(s.name, 10), fmt_num(s.score))
                lines.append((tag, "text", False))
            if self.wins and len(g.snakes) <= 4:
                tally = "  ".join("%d" % self.wins.get(s.sid, 0) for s in g.snakes)
                lines.append(("rounds  " + tally, "dim", False))
            return lines
        s = g.snakes[0]
        if kind == "time":
            lines.append(("TIME'S UP", "warn", True))
        elif kind == "full":
            lines.append(("BOARD FULL!", "good", True))
        else:
            lines.append(("GAME OVER", "bad", True))
            lines.append((CAUSE_TEXT.get(s.cause, ""), "dim", False))
        lines.append(("", "text", False))
        lines.append(("score    %s" % fmt_num(s.score), "bright", True))
        lines.append(("length  %d" % len(s.body), "text", False))
        rec = self.records.get(s.sid)
        if rec and rec[1]:
            lines.append(("★ NEW RECORD ★", "warn", True))
        elif m.scored:
            lines.append(("best    %s" % fmt_num(max(self.prev_best, 0)), "dim", False))
        return lines

    def draw_over(self, cx, cy):
        lines = self.result_lines()
        base = len(lines)
        lines += [("", "text", False), ("Play Again", "text", False), ("Main Menu", "text", False)]
        self.app.overlay(cx, cy, lines, sel=base + 1 + self.menu_idx, min_w=26)

    def draw_hud(self):
        app, g = self.app, self.g
        parts = []
        for s in g.snakes:
            if g.mode.versus:
                parts.append("%s %d" % (trunc(s.name, 8), s.score))
            else:
                parts.append("score %d" % s.score)
        if not g.mode.versus:
            best = max(app.scores.best(self.mode.key), g.snakes[0].score)
            parts.append("best %d" % best)
            parts.append("lv %d" % g.level)
            parts.append("len %d" % len(g.snakes[0].body))
        if g.time_left is not None:
            parts.append("time " + fmt_time(g.time_left))
        text = "  ·  ".join(parts)
        app.centered(1, trunc(text, app.cols - 4), app.attr("text", "bg"))

    def draw_sidebar(self, sx, sy, bh):
        app, g = self.app, self.g
        sw = SIDEBAR_W
        app.box(sy, sx, bh, sw, app.attr("border", "bg"), title=self.mode.name.lower(),
                tattr=app.attr("accent", "bg", bold=True))
        y = sy + 1
        end = sy + bh - 1
        dim = app.attr("dim", "bg")

        def kv(label, value, fg="bright"):
            nonlocal y
            if y >= end:
                return
            app.put(y, sx + 2, label, dim)
            app.put(y, sx + sw - 2 - len(value), value, app.attr(fg, "bg", bold=True))
            y += 1

        def gap():
            nonlocal y
            y += 1

        def chips(snake):
            nonlocal y
            if y >= end:
                return
            x = sx + 2
            for k, t in snake.effects.items():
                text, color, _ = item_style(app, Item(k, (0, 0)))
                secs = "%ds" % max(1, int(t * g.delay_ms() / 1000))
                s = " %s %s " % (text, secs)
                app.put(y, x, s, app.attr("board", color, bold=True))
                x += len(s) + 1
            y += 1

        if not g.mode.versus:
            s = g.snakes[0]
            kv("SCORE", fmt_num(s.score))
            if g.mode.scored:
                kv("BEST", fmt_num(max(app.scores.best(self.mode.key), s.score)), "good")
            kv("LEVEL", str(g.level), "warn")
            kv("LENGTH", str(len(s.body)))
            if g.time_left is not None:
                kv("TIME", fmt_time(g.time_left + 0.99),
                   "bad" if g.time_left <= 10 else "accent")
            else:
                kv("DURATION", fmt_time(g.elapsed), "accent")
            mult = self.mults[self.mult_i] if self.mode.key == "bot_watch" else 1
            ratio = clamp((150 - g.delay_ms() / mult) / (150 - MIN_DELAY), 0, 1)
            bars = max(1, int(round(ratio * 10)))
            if y < end:
                app.put(y, sx + 2, "SPEED", dim)
                app.put(y, sx + sw - 12, "▰" * bars + "▱" * (10 - bars), app.attr("accent", "bg"))
                y += 1
            if s.effects and y + 2 < end:
                gap()
                chips(s)
            top = app.scores.top(self.mode.key)[:3] if g.mode.scored else []
            if top and y + 2 + len(top) + 1 < end:
                gap()
                app.put(y, sx + 2, "TOP SCORE", app.attr("dim", "bg", bold=True))
                y += 1
                for i, e in enumerate(top):
                    sc = fmt_num(e["score"])
                    col = ("warn", "text", "orange")[i]
                    app.put(y, sx + 2, str(i + 1), app.attr(col, "bg", bold=True))
                    app.put(y, sx + 4, trunc(e["name"], 11), app.attr("text", "bg"))
                    app.put(y, sx + sw - 2 - len(sc), sc, app.attr(col, "bg", bold=True))
                    y += 1
        else:
            for s in g.snakes:
                if y + 3 > end:
                    break
                head_c, _, _ = app.snake_style(s.color, dead=not s.alive)
                app.put(y, sx + 2, "██", app.attr(head_c, "bg", bold=True))
                name = trunc(s.name, 12)
                app.put(y, sx + 5, name, app.attr("bright" if s.alive else "dim", "bg", bold=True))
                w = self.wins.get(s.sid, 0)
                if w:
                    app.put(y, sx + sw - 6, "×%d" % w, app.attr("warn", "bg", bold=True))
                y += 1
                state = fmt_num(s.score) + "  len %d" % len(s.body)
                if not s.alive:
                    state = CAUSE_TEXT.get(s.cause, "dead")
                app.put(y, sx + 5, trunc(state, sw - 7), dim)
                y += 1
                if s.alive and s.effects:
                    chips(s)
                if y < end:
                    y += 1
            if g.time_left is not None:
                kv("TIME", fmt_time(g.time_left))
            if y + 2 < end and g.mode.has_human:
                gap()
                if g.mode.players == ("p1", "p2"):
                    app.put(y, sx + 2, "P1  ↑ ↓ ← →", dim)
                    app.put(y + 1, sx + 2, "P2  W A S D", dim)
                    y += 2
                else:
                    app.put(y, sx + 2, "↑↓←→ / WASD / HJKL", dim)
                    y += 1
        if self.mode.key == "bot_watch" and y < end:
            kv("WATCH", "x%g" % self.mults[self.mult_i], "accent")
        # legenda item di bagian bawah
        legend = [("food", "+10"), ("bonus", "+50")]
        if g.mode.poison:
            legend.append(("poison", "-10"))
        if y + 2 <= end:
            y = max(y + 1, end - 1)
            x = sx + 2
            for kind, label in legend:
                text, color, chip = item_style(app, Item(kind, (0, 0)))
                draw_item(app, text.strip().ljust(1), color, chip, "bg", y, x)
                app.put(y, x + 2, label, dim)
                x += 2 + len(label) + 2

    def draw_status_bar(self):
        app, g = self.app, self.g
        ph = self.phase
        pills = [(APP_NAME, "accent")]
        state = {"ready": ("SIAP", "accent"), "count": ("BERSIAP", "warn"),
                 "play": ("PLAY", "good"), "pause": ("PAUSED", "warn"),
                 "dying": ("TAMAT", "bad"), "over": ("TAMAT", "bad")}[ph]
        pills.append(state)
        mid = "lv %d  ·  %dx%d" % (g.level, g.w, g.h)
        if ph == "play":
            hints = [("↑↓←→", "gerak"), ("p", "pause")]
            if self.mode.key == "bot_watch":
                hints.append(("+/-", "kefastan"))
        elif ph == "ready":
            hints = [("↑↓←→", "start"), ("esc", "back")]
        elif ph in ("pause", "over"):
            hints = [("↑↓", "select"), ("enter", "ok"), ("r", "ulang")]
        else:
            hints = []
        app.draw_status(pills, mid, hints)


# ═════════════════════════════════════════════════════════════════════════════
#  Entry point
# ═════════════════════════════════════════════════════════════════════════════
def _run(win):
    try:
        curses.curs_set(0)
    except curses.error:
        pass
    win.keypad(True)
    app = App(win)
    try:
        app.run()
    finally:
        app.cfg.save()
        app.scores.save()
        app.colors.restore()


def play(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--version" in argv or "-V" in argv:
        print("%s %s" % (APP_NAME, VERSION))
        return 0
    if "--help" in argv or "-h" in argv:
        print(__doc__.strip())
        print("\nOpsi    :  --no-remap   jangan change palet terminal (warna jadi aproksimasi 256)")
        print("           --version    show version")
        return 0
    if "--no-remap" in argv:
        os.environ["KRNL_NO_REMAP"] = "1"
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        print("%s must be run in an interactive terminal." % APP_NAME, file=sys.stderr)
        return 1
    try:
        locale.setlocale(locale.LC_ALL, "")
    except locale.Error:
        for name in ("C.UTF-8", "en_US.UTF-8"):
            try:
                locale.setlocale(locale.LC_ALL, name)
                break
            except locale.Error:
                continue
    enc = (locale.getpreferredencoding(False) or "").lower()
    if "utf" not in enc:
        print("Terminal must use UTF-8. Try: LANG=en_US.UTF-8 python3 krnl_snake.py",
              file=sys.stderr)
        return 1
    os.environ.setdefault("ESCDELAY", "25")
    for sig in (signal.SIGTERM, signal.SIGHUP):
        try:
            signal.signal(sig, lambda *_: sys.exit(0))
        except (ValueError, OSError):
            pass
    term = os.environ.get("TERM", "")
    title = term not in ("", "linux", "dumb")
    if title:
        sys.stdout.write("\033[22;0t\033]0;%s\007" % APP_NAME)
        sys.stdout.flush()
    try:
        curses.wrapper(_start)
    except KeyboardInterrupt:
        pass
    finally:
        if title:
            sys.stdout.write("\033[23;0t")
            sys.stdout.flush()
    return 0


def _start(win):
    if not curses.has_colors():
        raise SystemExit("Your terminal does not support colors.")
    _run(win)


if __name__ == "__play__":
    sys.exit(play())
