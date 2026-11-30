#!/usr/bin/env python3
"""news-image-20261129-v2: one-day world news poster, Sunday 29 November 2026.

Draws a 1024x1024 PNG deterministically with Python 3.13 stdlib only:
no network, no clock, no randomness. Own 5x7 bitmap font, own PNG
encoder (zlib + struct), own vector drawing (rects, lines, circles,
filled polygons). Run: MAKEFUN_OUTPUT_DIR=out python3 main.py
Writes entry.png to $MAKEFUN_OUTPUT_DIR or /output.
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font: 5x7
# Each glyph: 7 strings of 5 chars, '#' = ink. All-caps rendering.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '~': ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    '^': ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    '\\': ("10000", "01000", "01000", "00100", "00010", "00010", "00001"),
    '`': ("00100", "01000", "00000", "00000", "00000", "00000", "00000"),
    # bullet (middle dot) and em dash, used as separators
    '\u2022': ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
    '\u2014': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '\u2019': ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '\u00d7': ("00000", "10001", "01010", "00100", "01010", "10001", "00000"),
    '\u2192': ("00000", "00100", "00010", "11111", "00010", "00100", "00000"),
}

UNKNOWN = FONT['?']


def text_width(s, scale):
    """Pixel width of s at scale (6 px per char cell)."""
    return len(s) * 6 * scale


def wrap_text(s, scale, max_w):
    """Greedy word wrap; returns list of lines, each <= max_w px."""
    max_chars = max(1, max_w // (6 * scale))
    words = s.split(' ')
    lines = []
    cur = ''
    for w in words:
        if len(w) > max_chars:
            # hard-split a very long word
            if cur:
                lines.append(cur)
                cur = ''
            while len(w) > max_chars:
                lines.append(w[:max_chars])
                w = w[max_chars:]
            cur = w
            continue
        cand = w if not cur else cur + ' ' + w
        if len(cand) <= max_chars:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = c

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:(x1 - x0) * 3 + i] = c * (x1 - x0)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, c)
                else:
                    if r * r - 2 * r <= d2 <= r * r:
                        self.set(xx, yy, c)

    def ring(self, cx, cy, r, c):
        self.circle(cx, cy, r, c, fill=False)

    def poly(self, pts, c):
        """Filled polygon (scanline). pts: list of (x, y)."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = int(round(xs[j]))
                xb = int(round(xs[j + 1]))
                self.rect(xa, y, xb - xa + 1, 1, c)

    def text(self, x, y, s, scale, c):
        """Draw uppercase text; returns width drawn."""
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, UNKNOWN)
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx - x

    def text_center(self, cx, y, s, scale, c):
        w = text_width(s, scale)
        return self.text(cx - w // 2, y, s, scale, c)

    def text_right(self, x, y, s, scale, c):
        w = text_width(s, scale)
        return self.text(x - w, y, s, scale, c)

    def paragraph(self, x, y, s, scale, c, max_w, leading=None):
        """Wrapped paragraph; returns y after last line."""
        lh = leading if leading is not None else 8 * scale
        for ln in wrap_text(s, scale, max_w):
            self.text(x, y, ln, scale, c)
            y += lh
        return y


# ---------------------------------------------------------------- PNG encoder
def _chunk(typ, data):
    out = struct.pack('>I', len(data)) + typ + data
    out += struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    png = b'\x89PNG\r\n\x1a\n'
    png += _chunk(b'IHDR', struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0))
    png += _chunk(b'IDAT', zlib.compress(bytes(raw), 6))
    png += _chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------- palette
NAVY = bytes((11, 31, 58))
NAVY2 = bytes((16, 44, 82))
INK = bytes((18, 22, 30))
PAPER = bytes((247, 243, 234))
WHITE = bytes((255, 255, 255))
GOLD = bytes((212, 160, 32))
GOLD_LT = bytes((245, 214, 110))
RED = bytes((198, 40, 40))
GREEN = bytes((27, 120, 70))
TEAL = bytes((14, 110, 110))
SKY = bytes((173, 216, 235))
SEA = bytes((120, 170, 205))
LAND = bytes((96, 150, 96))
LAND2 = bytes((120, 165, 110))
GREY = bytes((90, 96, 106))
LGREY = bytes((200, 204, 210))
DARK_CARD = bytes((24, 34, 52))
FIRE = bytes((224, 92, 20))

# ---------------------------------------------------------------- content
# All 36 stories happened (or were first reported) on Sunday 29 Nov 2026 (UTC).
# label: CONFIRMED = verified from a primary source; CLAIM = one party's
# claim, not independently confirmed. head = short list headline.
# V2 order: space + sport + disaster + culture first, then the rest.
STORIES = [
    (1, "SHENZHOU-23 UNDOCKS FROM TIANGONG, HEADS HOME", "CONFIRMED"),
    (2, "SPACEX LAUNCHES NASA CRS-25 CARGO TO THE ISS", "CONFIRMED"),
    (3, "FRANCE BEAT SOUTH AFRICA 40-34, WIN NATIONS TITLE", "CONFIRMED"),
    (4, "TSING YI WAREHOUSE FIRE BESIDE HONG KONG OIL DEPOT", "CONFIRMED"),
    (5, "ITALY WIN FOURTH STRAIGHT DAVIS CUP, BEAT SPAIN 2-1", "CONFIRMED"),
    (6, "ALBANIA PROTESTS TURN VIOLENT ON DAY TWO, 12 HURT", "CONFIRMED"),
    (7, "ANTONELLI WINS QATAR GP, OFFERS WIN TO RUSSELL", "CONFIRMED"),
    (8, "ARSENAL 2-2 MAN CITY AS TIMBER RESCUES A POINT", "CONFIRMED"),
    (9, "BRENTFORD ROUT MAN UNITED 4-0; FOREST BEAT CHELSEA", "CONFIRMED"),
    (10, "LOS ANGELES AFTERSHOCKS PASS 100 AFTER M5.0 QUAKE", "CONFIRMED"),
    (11, "DELAYED MACY'S THANKSGIVING PARADE FINALLY STAGED", "CONFIRMED"),
    (12, "THANKSGIVING TRAVEL WEEKEND ENDS IN BAD WEATHER", "CONFIRMED"),
    (13, "HARRY STYLES FAN HURT IN BALCONY FALL AT CONCERT", "CONFIRMED"),
    (14, "GOOGLE HALTS 'ILLEGAL' BUILD OF BELGIUM AI CENTRE", "CONFIRMED"),
    (15, "NEVIS EYES BITCOIN TYCOON; ICC FAULTED ON VETTING", "CONFIRMED"),
    (16, "SWISS VOTERS BACK LOOSER ARMS EXPORT RULES", "CONFIRMED"),
    (17, "SPAIN: PP + VOX WIN MAJORITY, SANCHEZ CONCEDES", "CONFIRMED"),
    (18, "NETANYAHU-EISENKOT UNITY TALKS END WITH NO DEAL", "CONFIRMED"),
    (19, "US CONGRESS RETURNS TO FACE 11 DEC FUNDING DEADLINE", "CONFIRMED"),
    (20, "ISRAEL APPROVES PILOT INTL FORCE FOR GAZA", "CONFIRMED"),
    (21, "PAKISTAN SENDS TROOPS TO SAUDI ARABIA", "CONFIRMED"),
    (22, "HOUTHIS CLAIM STRIKES ON SAUDI GAS SITES, JEDDAH", "CLAIM"),
    (23, "HOUTHIS OFFER CEASEFIRE VIA OMAN", "CLAIM"),
    (24, "JORDAN UPHOLDS DEATH SENTENCES IN CHURCH ATTACK", "CONFIRMED"),
    (25, "RUSSIA FIRES 140 DRONES AT UKRAINE; 4 KILLED", "CONFIRMED"),
    (26, "RUSSIA CLAIMS 1,017 UKRAINIAN DRONES INTERCEPTED", "CLAIM"),
    (27, "UKRAINE HITS RUSSIA'S ELITE 'RUBICON' DRONE UNIT", "CLAIM"),
    (28, "ZELENSKY OPEN TO CEASEFIRE ON THE CONTACT LINE", "CONFIRMED"),
    (29, "KREMLIN: EUROPE IS BLOCKING UKRAINE PEACE", "CONFIRMED"),
    (30, "KYIV WARNED OF POWER AND WATER CUTS AFTER STRIKES", "CONFIRMED"),
    (31, "OPEC+ FAILS TO AGREE 2027 QUOTAS, DEFERS TO JUNE", "CONFIRMED"),
    (32, "TRUMP BACKS NVIDIA CHIEF HUANG BEFORE HEARINGS", "CONFIRMED"),
    (33, "TRUMP DISMISSES IRAN STARLINK USE IN WAR", "CONFIRMED"),
    (34, "ABOUT 2,000 MIGRANTS REACH CRETE BY BOAT SINCE FRI", "CONFIRMED"),
    (35, "CANARY CROSSING SURVIVOR: 'I WILL NOT GO BACK'", "CONFIRMED"),
    (36, "CHILE HOLDS 14 FRENCH ATHLETES OVER ATACAMA SITE", "CONFIRMED"),
]

# Feature-band cards: (num, kicker, headline, detail, time, label)
LEAD1 = (1, "SPACE  •  CHINA",
         "SHENZHOU-23 UNDOCKS FROM TIANGONG",
         "Three astronauts head home after five days in orbit, incl. Zeeshan Ali, the first Pakistani in orbit and the first foreign visitor to Tiangong.",
         "15:42 UTC", "CONFIRMED")
LEAD2 = (2, "SPACE  •  USA",
         "SPACEX FLIES NASA CRS-25 TO THE ISS",
         "Falcon 9 lifts Northrop Grumman's Cygnus XL with about 11,000 lb of cargo from Cape Canaveral; booster lands back at Zone 40.",
         "15:47 UTC", "CONFIRMED")

# 2x2 grid cards: (num, kicker, headline, detail, time, label, art)
GRID = [
    (3, "RUGBY  •  LONDON", "FRANCE 40-34 SOUTH AFRICA",
     "Attissogbe's last-play try wins the first Nations Championship at Twickenham.",
     "18:55 UTC", "CONFIRMED", "ball"),
    (4, "FIRE  •  HONG KONG", "WAREHOUSE BLAZE BY OIL DEPOT",
     "No. 3 alarm fire at a Tsing Yi warehouse, 19 engines cooling the depot beside it. No casualties.",
     "09:36 UTC", "CONFIRMED", "flame"),
    (5, "TENNIS  •  BOLOGNA", "ITALY WIN 4TH DAVIS CUP",
     "Musetti stars as Italy beat Spain 2-1 for a fourth straight title; the doubles decider goes 6-2, 7-5 over Alcaraz.",
     "17:53 UTC", "CONFIRMED", "tennis"),
    (6, "PROTEST  •  TIRANA", "ALBANIA: DAY TWO TURNS VIOLENT",
     "Thousands demand PM Rama resign; stones and firecrackers meet tear gas and rubber bullets. 12 hurt.",
     "15:35 UTC", "CONFIRMED", "crowd"),
]

# UTC timeline (time, event)
TIMELINE = [
    ("07:30", "RUSSIA FIRES 140 DRONES AT UKRAINE"),
    ("09:36", "TSING YI WAREHOUSE FIRE ERUPTS"),
    ("11:36", "2,000 MIGRANTS REACH CRETE"),
    ("15:42", "SHENZHOU-23 UNDOCKS"),
    ("15:47", "CRS-25 LIFTS OFF FOR THE ISS"),
    ("17:53", "ITALY LIFT THE DAVIS CUP"),
    ("18:55", "FRANCE WIN RUGBY FINAL 40-34"),
    ("21:00", "SANCHEZ CONCEDES SPAIN ELECTION"),
]

# World map pins: (lon, lat, story num)
PINS = [
    (-118.0, 34.0, 10), (-80.3, 28.4, 2), (-70.0, -23.0, 36),
    (-3.7, 40.4, 17), (-0.4, 51.5, 3), (7.4, 46.9, 16),
    (11.3, 44.5, 5), (19.8, 41.3, 6), (30.5, 50.4, 25),
    (34.5, 31.5, 20), (46.7, 24.6, 21), (51.5, 25.4, 7),
    (114.2, 22.3, 4), (116.4, 39.9, 1), (25.0, 35.3, 34),
]

# Simplified continent outlines (lon, lat), equirectangular.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-75, 62), (-65, 60), (-55, 52), (-60, 47), (-70, 42),
     (-75, 35), (-80, 32), (-81, 26), (-90, 21), (-97, 16), (-105, 20),
     (-110, 23), (-117, 33), (-125, 40), (-125, 49), (-135, 58),
     (-150, 60), (-165, 60)],
    [(-80, 9), (-75, 11), (-62, 9), (-52, 5), (-50, 0), (-40, -5),
     (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45),
     (-68, -52), (-73, -54), (-73, -40), (-72, -20), (-80, -5), (-81, 0)],
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (3, 53), (8, 57),
     (10, 59), (5, 60), (12, 62), (18, 69), (25, 71), (30, 70), (40, 68),
     (45, 66), (40, 60), (30, 60), (28, 56), (24, 58), (20, 54),
     (18, 56), (12, 54), (8, 54), (0, 50), (-2, 44), (-9, 38)],
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31),
     (35, 28), (37, 22), (40, 15), (43, 11), (48, 11), (51, 10), (44, 0),
     (40, -10), (35, -18), (32, -26), (26, -34), (20, -35), (16, -28),
     (12, -18), (9, -1), (9, 4), (-8, 4), (-13, 8), (-17, 15),
     (-16, 20), (-15, 27), (-10, 31)],
    [(40, 68), (50, 69), (60, 70), (70, 72), (80, 73), (90, 75), (100, 77),
     (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (160, 66),
     (170, 66), (178, 65), (170, 60), (162, 56), (158, 52), (150, 59),
     (142, 50), (140, 40), (135, 35), (130, 33), (127, 35), (122, 38),
     (120, 32), (115, 23), (110, 20), (108, 12), (105, 9), (100, 8),
     (98, 12), (95, 16), (92, 21), (88, 22), (85, 19), (80, 15),
     (77, 8), (75, 12), (72, 20), (68, 23), (62, 25), (58, 26),
     (55, 26), (52, 28), (50, 29), (48, 30), (44, 29), (40, 30),
     (36, 36), (35, 36), (30, 36), (28, 38), (26, 40), (23, 40),
     (22, 37), (26, 38), (30, 42), (28, 45), (30, 46), (35, 48),
     (40, 52), (45, 55), (50, 60), (45, 65)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32),
     (130, -32), (135, -35), (140, -38), (145, -38), (150, -37),
     (153, -27), (150, -22), (146, -19), (142, -15), (142, -11),
     (137, -12), (135, -12), (132, -11), (130, -13), (126, -14),
     (122, -17), (118, -20)],
]

# DATE CHECK: big stories deliberately left out because they happened
# on another day (short label + true date).
DATECHECK = [
    ("LA MAIN QUAKE M5.0", "28 NOV"),
    ("TAIWAN LOCAL ELECTIONS", "28 NOV"),
    ("MIKE LOVE DIES, 85", "28 NOV"),
    ("BLACK FRIDAY $13.1BN SALES", "27 NOV"),
    ("UNITED FIDELITY BANK SEIZED", "27 NOV"),
    ("DUTERTE ICC TRIAL OPENS", "30 NOV"),
    ("ZELENSKY MEDIA DECREE", "28 NOV"),
    ("SAUDI 'WAR COULD END' TALK", "27 NOV"),
    ("TRUMP NEW CHINA TARIFFS", "25 NOV"),
    ("HUANG RESTORED AS NVIDIA CEO", "23 NOV"),
    ("TUEN MUN WAREHOUSE FIRE", "28 NOV"),
    ("CHILE ATHLETES ARRESTED", "28 NOV"),
    ("SANCHEZ QUITS AS PSOE LEADER", "30 NOV"),
    ("KIM CHINA VISIT / ALASKA QUAKE", "30 NOV"),
    ("MACY'S PARADE POSTPONED", "27 NOV"),
]

# Fixed star field for the space feature band (x, y) in band coords.
STARS = [(30, 18), (90, 40), (150, 12), (210, 34), (260, 14), (320, 42),
         (380, 16), (440, 36), (480, 10), (60, 120), (130, 140), (200, 118),
         (290, 138), (360, 122), (430, 142), (470, 118), (20, 70), (470, 70),
         (250, 70), (340, 80), (110, 84), (400, 60), (180, 150), (310, 152)]

# ---------------------------------------------------------------- art helpers
def draw_rocket(cv, x, y, s, c_body, c_flame):
    # simple upright rocket, height ~ 44*s
    w = 10 * s
    cv.rect(x + 3 * s, y + 8 * s, 4 * s, 20 * s, c_body)
    cv.poly([(x + 3 * s, y + 8 * s), (x + 5 * s, y), (x + 7 * s, y + 8 * s)],
            c_body)
    cv.poly([(x + 3 * s, y + 24 * s), (x + s, y + 32 * s), (x + 3 * s, y + 28 * s)],
            c_body)
    cv.poly([(x + 7 * s, y + 24 * s), (x + 9 * s, y + 32 * s), (x + 7 * s, y + 28 * s)],
            c_body)
    cv.circle(x + 5 * s, y + 14 * s, 2 * s, GOLD_LT)
    cv.poly([(x + 4 * s, y + 28 * s), (x + 5 * s, y + 38 * s),
             (x + 6 * s, y + 28 * s)], c_flame)
    cv.poly([(x + 2 * s, y + 28 * s), (x + 3 * s, y + 34 * s),
             (x + 4 * s, y + 28 * s)], c_flame)
    cv.poly([(x + 6 * s, y + 28 * s), (x + 7 * s, y + 34 * s),
             (x + 8 * s, y + 28 * s)], c_flame)


def draw_ball(cv, cx, cy, r, c):
    cv.circle(cx, cy, r, c)
    cv.line(cx - r, cy, cx + r, cy, WHITE)
    cv.line(cx, cy - r, cx, cy + r, WHITE)
    cv.line(cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2, WHITE)


def draw_flame(cv, x, y, s):
    cv.poly([(x + 5 * s, y), (x + 9 * s, y + 8 * s), (x + 7 * s, y + 14 * s),
             (x + 9 * s, y + 18 * s), (x + 5 * s, y + 20 * s),
             (x + 1 * s, y + 18 * s), (x + 3 * s, y + 14 * s),
             (x + 1 * s, y + 8 * s)], FIRE)
    cv.poly([(x + 5 * s, y + 8 * s), (x + 7 * s, y + 13 * s),
             (x + 5 * s, y + 17 * s), (x + 3 * s, y + 13 * s)], GOLD_LT)


def draw_tennis(cv, cx, cy, r):
    cv.circle(cx, cy, r, bytes((150, 200, 60)))
    cv.line(cx - r + 2, cy - r + 3, cx - r + 5, cy + r - 3, WHITE)
    cv.line(cx + r - 2, cy - r + 3, cx + r - 5, cy + r - 3, WHITE)


def draw_crowd(cv, x, y, s):
    for i in range(3):
        hx = x + i * 9 * s
        cv.circle(hx + 3 * s, y + 3 * s, 3 * s, GOLD_LT)
        cv.rect(hx, y + 7 * s, 7 * s, 7 * s, RED if i != 1 else TEAL)


def label_pill(cv, x, y, label, scale=1):
    c = GREEN if label == "CONFIRMED" else RED
    w = text_width(label, scale) + 8 * scale
    h = 9 * scale + 4
    cv.rect(x, y, w, h, c)
    cv.text(x + 4 * scale, y + 2, label, scale, WHITE)
    return w


# ---------------------------------------------------------------- sections
def draw_masthead(cv):
    cv.rect(0, 0, W, 104, NAVY)
    cv.rect(0, 100, W, 4, GOLD)
    cv.text_center(W // 2, 14, "SUNDAY 29 NOVEMBER 2026", 4, WHITE)
    cv.text_center(W // 2, 52, "THE WORLD IN ONE DAY", 2, GOLD_LT)
    cv.text_center(W // 2, 78,
                   "36 STORIES  •  6 REGIONS  •  EVERY EVENT DATED 29 NOV 2026 (UTC)",
                   1, WHITE)
    cv.text_right(W - 14, 8, "V2", 1, GOLD_LT)


def draw_banner(cv):
    cv.rect(0, 104, W, 24, GOLD)
    cv.text_center(W // 2, 108,
                   "SPACE DAY: TWO LAUNCHES FIVE MINUTES APART  •  SPORT'S BIG SUNDAY  •  FIRE, PROTEST AND A NEW CHAMPION",
                   1, NAVY)


def draw_feature(cv, x, y, w, h, lead, art):
    num, kicker, head, detail, when, label = lead
    cv.rect(x, y, w, h, DARK_CARD)
    cv.rect(x, y, w, 3, GOLD)
    # stars
    for sx, sy in STARS:
        if sx < w - 8:
            cv.set(x + sx, y + 10 + sy % (h - 20), WHITE)
    # number badge
    cv.circle(x + 22, y + 24, 14, GOLD)
    cv.text_center(x + 22, y + 21, str(num), 1, NAVY)
    cv.text(x + 44, y + 12, kicker, 1, GOLD_LT)
    cv.text(x + 44, y + 24, when, 1, WHITE)
    # headline + detail on the left, art on the right
    tx = x + 16
    tw = w - 130
    yy = cv.paragraph(tx, y + 48, head, 2, WHITE, tw, leading=16)
    cv.paragraph(tx, yy + 4, detail, 1, bytes((210, 216, 226)), tw, leading=10)
    label_pill(cv, tx, y + h - 24, label)
    ax = x + w - 96
    if art == "capsule":
        cv.circle(ax + 30, y + 62, 26, WHITE)
        cv.circle(ax + 30, y + 62, 20, TEAL)
        cv.circle(ax + 22, y + 56, 5, WHITE)
        cv.circle(ax + 38, y + 56, 5, WHITE)
        cv.rect(ax + 8, y + 88, 44, 6, WHITE)
        cv.rect(ax + 14, y + 96, 32, 5, GOLD)
    else:
        draw_rocket(cv, ax + 18, y + 52, 2, WHITE, FIRE)


def draw_grid_card(cv, x, y, w, h, card):
    num, kicker, head, detail, when, label, art = card
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, 3, TEAL)
    cv.rect(x, y, 3, h, TEAL)
    cv.circle(x + 22, y + 24, 14, NAVY)
    cv.text_center(x + 22, y + 21, str(num), 1, WHITE)
    cv.text(x + 44, y + 12, kicker, 1, TEAL)
    cv.text(x + 44, y + 24, when, 1, GREY)
    tw = w - 120
    yy = cv.paragraph(x + 16, y + 46, head, 2, INK, tw, leading=16)
    cv.paragraph(x + 16, yy + 2, detail, 1, GREY, tw, leading=10)
    label_pill(cv, x + 16, y + h - 22, label)
    ax = x + w - 92
    ay = y + 56
    if art == "ball":
        draw_ball(cv, ax + 36, ay + 22, 26, bytes((120, 70, 20)))
    elif art == "flame":
        draw_flame(cv, ax + 14, ay, 3)
    elif art == "tennis":
        draw_tennis(cv, ax + 36, ay + 22, 26)
    else:
        draw_crowd(cv, ax + 6, ay + 6, 3)


def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, 3, NAVY2)
    cv.text(x + 12, y + 10, "WHERE IT HAPPENED - WORLD MAP", 1, NAVY)
    mx, my, mw, mh = x + 6, y + 26, w - 12, h - 32
    cv.rect(mx, my, mw, mh, SKY)
    for cont in CONTINENTS:
        pts = []
        for lon, lat in cont:
            px = mx + int((lon + 180.0) / 360.0 * mw)
            py = my + int((90.0 - lat) / 180.0 * mh)
            pts.append((px, py))
        cv.poly(pts, LAND)
    for k, (lon, lat, num) in enumerate(PINS):
        px = mx + int((lon + 180.0) / 360.0 * mw)
        py = my + int((90.0 - lat) / 180.0 * mh)
        cv.circle(px, py, 5, RED)
        # stagger the number label so clustered pins stay readable
        dx, dy = [(8, -3), (8, 6), (-16, -3), (-16, 6)][k % 4]
        cv.text(px + dx, py + dy, str(num), 1, RED)


def draw_timeline(cv, x, y, w, h):
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, 3, NAVY2)
    cv.text(x + 12, y + 10, "THE DAY IN UTC - HOUR BY HOUR", 1, NAVY)
    yy = y + 30
    for t, ev in TIMELINE:
        cv.text(x + 12, yy, t, 1, GOLD)
        cv.rect(x + 66, yy + 2, 2, 2, NAVY)
        cv.text(x + 76, yy, ev, 1, INK)
        yy += 19
    cv.text(x + 12, y + h - 16,
            "ALL TIMES UTC. FULL STORY NUMBERS BELOW.", 1, GREY)


def draw_list(cv, y):
    cv.text(12, y, "ALL 36 STORIES - SUNDAY 29 NOVEMBER 2026", 2, NAVY)
    cv.text_right(W - 12, y + 3, "CONFIRMED = VERIFIED  •  CLAIM = ONE SIDE'S CLAIM",
                  1, GREY)
    cv.rect(12, y + 20, W - 24, 2, GOLD)
    rows = STORIES[6:]
    pitch = 11
    for i, (num, head, label) in enumerate(rows):
        col = 0 if i < 15 else 1
        r = i if i < 15 else i - 15
        rx = 12 if col == 0 else 516
        ry = y + 28 + r * pitch
        lc = GREEN if label == "CONFIRMED" else RED
        cv.text(rx, ry, "%d. %s" % (num, head), 1, INK)
        cv.text(rx + text_width("%d. %s " % (num, head), 1), ry,
                label, 1, lc)


def draw_datecheck(cv, y):
    cv.rect(0, y, W, H - y, NAVY)
    cv.rect(0, y, W, 3, GOLD)
    cv.text(12, y + 9,
            "DATE CHECK - LEFT OUT ON PURPOSE: THESE BIG STORIES HAPPENED ON ANOTHER DAY, NOT 29 NOV",
            1, GOLD_LT)
    for i, (item, day) in enumerate(DATECHECK):
        col = i // 5
        r = i % 5
        cx = 12 + col * 340
        cy = y + 26 + r * 9
        cv.text(cx, cy, "\u2022 " + item, 1, WHITE)
        cv.text_right(cx + 328, cy, day, 1, GOLD_LT)


def build():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_banner(cv)
    draw_feature(cv, 12, 128, 496, 164, LEAD1, "capsule")
    draw_feature(cv, 516, 128, 496, 164, LEAD2, "rocket")
    gx, gy = 12, 298
    gw, gh = 496, 126
    for i, card in enumerate(GRID):
        draw_grid_card(cv, gx + (i % 2) * 504, gy + (i // 2) * 132,
                       gw, gh, card)
    draw_map(cv, 12, 562, 496, 186)
    draw_timeline(cv, 516, 562, 496, 186)
    draw_list(cv, 754)
    draw_datecheck(cv, 952)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(build(), path)
    print("wrote %s (%d bytes, 1024x1024)" % (path, size))


if __name__ == "__main__":
    main()
