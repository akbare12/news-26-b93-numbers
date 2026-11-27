#!/usr/bin/env python3
"""Render entry.png for make.fun news-image-20261126 (trial b93, V91 layout).

Layout V91: masthead -> DATE CHECK -> timeline strip full-width ->
LEFT 50%: tall world map + PIN INDEX + ALSO 2-col (37 items) ->
RIGHT 50%: Macy's TALL hero (140px art on top) + Hormuz band + tariff
band + 10 cards 2 cols x 5 rows -> full-width footer.
50 stories exactly: 3 heroes + 10 cards + 37 ALSO. Pins and timeline
are NOT stories. All strings are measured with PIL font metrics and
asserted to fit; nothing is silently truncated.
"""
import hashlib
import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (17, 17, 17)
RED = (179, 39, 30)
NAVY = (27, 58, 92)
MUTED = (90, 90, 82)
GOLD = (201, 162, 39)
SEA = (38, 68, 96)
LAND = (216, 208, 182)
LAND_EDGE = (120, 110, 88)
CARD_BG = (255, 255, 255)
BAND_BG = (255, 255, 255)

REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

_font_cache = {}


def F(size, bold=False):
    key = (size, bold)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(BOLD if bold else REG, size)
    return _font_cache[key]


# ---------------------------------------------------------------- geometry
LEFT_X, LEFT_W = 8, 488
RIGHT_X, RIGHT_W = 504, 512
RIGHT_END = RIGHT_X + RIGHT_W
MID_TOP, MID_BOT = 148, 962
MAP_X, MAP_Y, MAP_W, MAP_H = LEFT_X, 170, LEFT_W, 300
PINIDX_Y0, PINIDX_ROWS = 488, 4
ALSO_HEAD_Y = 584
ALSO_Y0 = 606
ALSO_ROWS = 19
ALSO_ROW_H = 18
CARDS_HEAD_Y = 616
CARDS_Y0 = 636
CARD_ROWS = 5
CARD_PITCH = 65
CARD_H = 61
CARD_W = (RIGHT_W - 8) // 2

DIVIDERS_Y = [62, 106, 148, 962]
DIVIDERS_X = [500]

# ---------------------------------------------------------------- data
# Heroes: (tag, kicker, headline, deck, why, stat)
HERO_MACYS = (
    "[C]",
    "NEW YORK  |  THANKSGIVING DAY",
    "MACY'S 100TH PARADE POSTPONED \u2014 FIRST TIME EVER OVER WEATHER",
    "Thanksgiving parade in New York moved to Saturday 28 Nov as a storm "
    "brings 60 mph gusts and a high-wind warning from 10:00.",
    "WHY IT MATTERS: The centenary parade had never before been postponed "
    "for weather in 100 years.",
    "100TH PARADE  \u00b7  GUSTS 60 MPH  \u00b7  SAT 28 NOV 08:30 ET",
)
HERO_HORMUZ = (
    "[CL]",
    "STRAIT OF HORMUZ  |  IRAN WAR DAY 272",
    "IRGC CLAIMS 2 TANKERS HIT MINES IN HORMUZ",
    "Supertanker with 2M barrels hit; claim unverified.",
    "WHY IT MATTERS: A mine war in Hormuz threatens world oil flows.",
    "2M BARRELS  \u00b7  2 TANKERS  \u00b7  CLAIM UNVERIFIED",
)
HERO_TARIFF = (
    "[C]",
    "GLOBAL MARKETS  |  TARIFF FALLOUT",
    "TARIFF SHOCK FADES \u2014 MARKETS REBOUND",
    "STOXX +1.6% as levies won't stack; China 20%, EU 15%.",
    "WHY IT MATTERS: Traders judged the salvo milder than feared.",
    "14 PARTNERS  \u00b7  STOXX +1.6%  \u00b7  MSCI +0.4%",
)

# Cards: (tag, region, headline, deck) — deck 1 line, headline <= 2 lines.
CARDS = [
    ("[C]", "GAZA",
     "Israel strike kills Hamas education deputy Abu Nada and wife",
     "9 dead overnight despite year-old ceasefire."),
    ("[C]", "KYIV",
     "Russian ballistic missiles hit Kyiv mall; 7 hurt, 2 serious",
     "Mall among 3 sites hit; 113 drones that night."),
    ("[C]", "BOGOR",
     "Illegal gold mine floods in Bogor; 13 dead, 13 missing",
     "Miners trapped 100m underground after heavy rain."),
    ("[C]", "NETANYAHU",
     "Judge urges prosecutors to drop Case 4000 bribery charge",
     "The only bribery count against the PM."),
    ("[C]", "N. KOREA",
     "Kim tours nuclear-material plant, pushes tactical nukes",
     "State media: wider tactical nuclear use."),
    ("[CL]", "STARMIND  \u00b7  25 NOV",
     "FCC approves SpaceX plan for 1M orbital data satellites",
     "First US nod for space-based data centres."),
    ("[C]", "UK MIGRATION",
     "Net migration falls to 77,000, lowest since 1997",
     "ONS year to June 2026, outside Covid."),
    ("[C]", "MOSCOW BUDGET",
     "Russia approves record post-Soviet military budget",
     "Biggest defence spending since the Soviet era."),
    ("[C]", "BANGKOK",
     "Bangkok oil depot blast hurts 7; evacuation alert",
     "Fire out in 30 minutes; units shut down."),
    ("[C]", "COLOGNE",
     "Germany arrests 2 Iraqi suspects over synagogue plot",
     "Raids in Cologne and Heidelberg."),
]

# ALSO: 37 items, one line each. Tags per fact status; every 25 Nov
# item is [CL] + "25 Nov". Left column 19, right column 18.
ALSO_LEFT = [
    "[C] Eisenkot seals first Israel coalition deal",
    "[C] Merz warns Russia aims beyond Ukraine",
    "[R] UK on drone alert at air bases",
    "[C] Norse Atlantic halts all flights",
    "[C] Poundland in administration; 11,000 jobs",
    "[C] Malaysia sues Google for $146M",
    "[C] Kenya court halts US-backed Ebola site",
    "[C] Belarus offers to fly Zelensky to Moscow",
    "[C] Kushner calls Putin 'grandmaster of politics'",
    "[C] Estonia decides to shut its border",
    "[C] Copernicus: longest stretch above 2\u00b0C",
    "[R] Nvidia halts AI shipments to 4 states",
    "[C] US Bitcoin funds hit record $4.94B",
    "[R] Cargo ship off Odesa claimed hit",
    "[C] Kharkiv couple, 37 and 38, killed",
    "[C] Kryvyi Rih strike wounds 18",
    "[C] Savasleyka base hit; 5 jets damaged",
    "[C] Subkhankulovo pump station burns",
    "[CL] T\u00fcrk warns of atrocity risk \u00b7 25 Nov",
]
ALSO_RIGHT = [
    "[CL] Nvidia Wed close \u22123.91%, $149.30 \u00b7 25 Nov",
    "[CL] S&P \u22120.25%, Nasdaq \u22120.62% Wed \u00b7 25 Nov",
    "[CL] Brent Wed close $94.61 \u00b7 25 Nov",
    "[CL] Dow Wed +0.33% \u00b7 25 Nov",
    "[CL] Saudi downs 2 missiles for Riyadh \u00b7 25 Nov",
    "[CL] Jazan port suffers minor damage \u00b7 25 Nov",
    "[CL] Myanmar ICJ genocide case heard \u00b7 25 Nov",
    "[CL] Macy's balloons deflated again \u00b7 25 Nov",
    "[CL] Eurostar services disrupted \u00b7 25 Nov",
    "[CL] Syria seizes huge Captagon haul \u00b7 25 Nov",
    "[CL] Hamas official Abuelouf killed \u00b7 25 Nov",
    "[C] UKMTO 222-26: blast near tanker off Dubai",
    "[CL] UKMTO 223-26: strike off Khasab \u00b7 25 Nov",
    "[C] Philadelphia parade cancelled in storm",
    "[CL] 4 drones downed over Ras Tanura \u00b7 25 Nov",
    "[C] Gold $3,572/oz, down 0.2% on the day",
    "[C] OPEC+ to meet 29 Nov on 2027 output",
    "[C] Wall St shut; S&P futures +0.5%",
]

TIMELINE = [
    ("00:00", "SAUDI DOWNS 2 MISSILES FOR RIYADH"),
    ("08:30", "KYIV MALL STRIKE: 7 HURT"),
    ("10:00", "NYC HIGH-WIND WARNING BEGINS"),
    ("14:00", "EUROPEAN MARKETS REBOUND"),
    ("20:00", "IRGC CLAIMS 2 TANKERS HIT MINES"),
]

# Map pins: (number, label, lon, lat) — true lon/lat of each story.
PINS = [
    (1, "NEW YORK", -74.0, 40.7),
    (2, "HORMUZ", 56.5, 26.5),
    (3, "KYIV", 30.5, 50.4),
    (4, "GAZA", 34.5, 31.5),
    (5, "BOGOR", 106.8, -6.6),
    (6, "BANGKOK", 100.5, 13.75),
    (7, "LONDON", -0.12, 51.5),
    (8, "BEIJING", 116.4, 39.9),
]
PIN_INDEX = [
    (1, "NEW YORK \u2014 MACY'S PARADE"),
    (2, "HORMUZ \u2014 TANKER MINES"),
    (3, "KYIV \u2014 MALL STRIKE"),
    (4, "GAZA \u2014 HAMAS OFFICIAL KILLED"),
    (5, "BOGOR \u2014 MINE FLOOD"),
    (6, "BANGKOK \u2014 DEPOT BLAST"),
    (7, "LONDON \u2014 MIGRATION 77,000"),
    (8, "BEIJING \u2014 CHINA 20% TARIFF"),
]

# Rough continent outlines in (lon, lat), schematic but recognisable.
CONTINENTS = [
    [(-168, 65), (-150, 70), (-130, 71), (-120, 70), (-105, 68), (-95, 69),
     (-85, 66), (-75, 62), (-65, 60), (-55, 52), (-60, 47), (-70, 44),
     (-75, 38), (-80, 32), (-85, 29), (-90, 21), (-95, 19), (-100, 22),
     (-105, 25), (-110, 28), (-115, 30), (-120, 34), (-125, 40),
     (-125, 48), (-135, 58), (-150, 60), (-165, 60)],
    [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, -5), (-40, -10),
     (-35, -15), (-40, -25), (-50, -30), (-60, -35), (-65, -40),
     (-70, -50), (-75, -55), (-75, -45), (-70, -30), (-70, -20),
     (-80, -10), (-80, 0)],
    [(-10, 36), (-10, 43), (-2, 48), (0, 50), (5, 53), (8, 57),
     (10, 59), (18, 56), (20, 54), (28, 59), (30, 60), (25, 65),
     (20, 70), (15, 70), (5, 68), (5, 60), (-5, 58), (-10, 55),
     (-10, 50), (-15, 45)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31),
     (35, 28), (40, 20), (43, 12), (48, 10), (51, 12), (45, 5),
     (40, -5), (35, -15), (30, -25), (25, -33), (18, -35), (15, -27),
     (12, -18), (13, -10), (9, 4), (0, 5), (-8, 5), (-15, 10)],
    [(30, 60), (40, 65), (50, 68), (60, 70), (70, 72), (80, 73),
     (90, 75), (100, 77), (110, 76), (120, 73), (130, 72), (140, 72),
     (150, 70), (160, 68), (170, 66), (178, 65), (170, 60), (162, 58),
     (158, 52), (150, 60), (142, 55), (140, 45), (135, 42), (130, 38),
     (127, 35), (122, 32), (120, 28), (115, 22), (110, 20), (105, 10),
     (100, 8), (98, 12), (95, 16), (92, 20), (90, 22), (85, 20),
     (80, 15), (77, 8), (75, 12), (72, 20), (68, 23), (62, 25),
     (58, 26), (55, 26), (52, 28), (50, 29), (48, 30), (45, 32),
     (42, 35), (38, 36), (35, 38), (30, 40), (28, 42), (30, 45)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -33),
     (130, -32), (135, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (150, -25), (146, -19), (142, -11), (137, -12),
     (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20)],
    [(-45, 60), (-40, 65), (-30, 68), (-20, 70), (-25, 75), (-35, 78),
     (-50, 76), (-55, 72), (-55, 65)],
]


def lonlat_to_xy(lon, lat):
    x = MAP_X + (lon + 170.0) / 360.0 * MAP_W
    y = MAP_Y + (85.0 - lat) / 145.0 * MAP_H
    return x, y


# ------------------------------------------------------------ text helpers
class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W, H), PAPER)
        self.d = ImageDraw.Draw(self.img)
        self.boxes = []  # every drawn text bbox, for divider checks

    def text(self, xy, s, font, fill=INK):
        self.d.text(xy, s, font=font, fill=fill)
        self.boxes.append(self.d.textbbox(xy, s, font=font))

    def need(self, s, font, avail, label=""):
        got = font.getlength(s)
        assert got <= avail, "%s too wide: %r %.1f > %.1f" % (label, s, got, avail)

    def wrap(self, s, font, avail, label=""):
        words = s.split()
        lines, cur = [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if font.getlength(t) <= avail:
                cur = t
            else:
                assert cur, "%s: single word too wide: %r" % (label, w)
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        for ln in lines:
            self.need(ln, font, avail, label)
        return lines

    def check_dividers(self):
        for b in self.boxes:
            for dy in DIVIDERS_Y:
                assert not (b[1] < dy < b[3]), "text crosses divider y=%d: %s" % (dy, b)
            for dx in DIVIDERS_X:
                # vertical divider only runs y 148..962
                if b[3] > 148 and b[1] < 962:
                    assert not (b[0] < dx < b[2]), "text crosses divider x=%d: %s" % (dx, b)


def rect_dist(px, py, box):
    dx = max(box[0] - px, 0.0, px - box[2])
    dy = max(box[1] - py, 0.0, py - box[3])
    return math.hypot(dx, dy)


def boxes_overlap(a, b, gap=2):
    return not (a[2] + gap <= b[0] or b[2] + gap <= a[0]
                or a[3] + gap <= b[1] or b[3] + gap <= a[1])


# ------------------------------------------------------------ sections
def draw_masthead(cv):
    d = cv.d
    cv.text((8, 8), "THE WORLD IN ONE PAGE", F(34, True), INK)
    cv.need("THURSDAY 26 NOVEMBER 2026", F(16, True), 480, "masthead date")
    d.text((1016, 12), "THURSDAY 26 NOVEMBER 2026", font=F(16, True),
           fill=RED, anchor="ra")
    cv.boxes.append(d.textbbox((1016, 12), "THURSDAY 26 NOVEMBER 2026",
                               font=F(16, True), anchor="ra"))
    d.text((1016, 36), "50 STORIES  \u00b7  ONE DAY  \u00b7  $100 TOP 50",
           font=F(11, True), fill=MUTED, anchor="ra")
    cv.boxes.append(d.textbbox((1016, 36), "50 STORIES  \u00b7  ONE DAY  \u00b7  $100 TOP 50",
                               font=F(11, True), anchor="ra"))
    d.line([(8, 62), (1016, 62)], fill=INK, width=3)


def draw_datecheck(cv):
    d = cv.d
    s1 = "[CL] ITEMS HAPPENED 25 NOV \u2014 ALL OTHERS 26 NOV"
    cv.need(s1, F(14, True), 1000, "datecheck 1")
    d.text((512, 68), s1, font=F(14, True), fill=RED, anchor="ma")
    cv.boxes.append(d.textbbox((512, 68), s1, font=F(14, True), anchor="ma"))
    s2 = "[C] CONFIRMED  \u00b7  [R] REPORTED  \u00b7  [CL] CLAIM / 25 NOV EVENT"
    cv.need(s2, F(11, True), 1000, "datecheck 2")
    d.text((512, 88), s2, font=F(11, True), fill=INK, anchor="ma")
    cv.boxes.append(d.textbbox((512, 88), s2, font=F(11, True), anchor="ma"))
    d.line([(8, 106), (1016, 106)], fill=INK, width=2)


def draw_timeline(cv):
    d = cv.d
    cell_w = (1016 - 8) / 5.0
    for i, (tm, label) in enumerate(TIMELINE):
        x0 = 8 + i * cell_w
        d.line([(x0 + 4, 110), (x0 + 4, 144)], fill=RED, width=2)
        cv.text((x0 + 10, 110), tm, F(12, True), RED)
        lines = cv.wrap(label, F(9, True), cell_w - 14, "timeline %s" % tm)
        assert len(lines) <= 2, "timeline label > 2 lines: %r" % label
        y = 127
        for ln in lines:
            cv.text((x0 + 10, y), ln, F(9, True), INK)
            y += 11
    d.line([(8, 148), (1016, 148)], fill=INK, width=2)


def draw_map(cv):
    d = cv.d
    # solid header band above the map area (drawn after nothing overlaps it)
    d.rectangle([MAP_X, 148, MAP_X + MAP_W, 170], fill=NAVY)
    cv.text((MAP_X + 8, 154), "WORLD MAP \u2014 8 PLACES IN TODAY'S NEWS",
            F(11, True), (255, 255, 255))
    d.rectangle([MAP_X, MAP_Y, MAP_X + MAP_W, MAP_Y + MAP_H], fill=SEA)
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    # graticule
    for lon in range(-150, 181, 30):
        x, _ = lonlat_to_xy(lon, 85)
        d.line([(x, MAP_Y), (x, MAP_Y + MAP_H)], fill=(52, 84, 112), width=1)
    for lat in range(-60, 86, 30):
        _, y = lonlat_to_xy(-170, lat)
        d.line([(MAP_X, y), (MAP_X + MAP_W, y)], fill=(52, 84, 112), width=1)
    # dots first, then labels (labels must clear every dot by >= 9px)
    dots = []
    for num, label, lon, lat in PINS:
        cx, cy = lonlat_to_xy(lon, lat)
        dots.append((cx, cy))
    for i in range(len(dots)):
        for j in range(i + 1, len(dots)):
            dist = math.hypot(dots[i][0] - dots[j][0], dots[i][1] - dots[j][1])
            assert dist >= 18, "pins %d-%d only %.1fpx apart" % (i + 1, j + 1, dist)
    for (num, label, lon, lat), (cx, cy) in zip(PINS, dots):
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED,
                  outline=(255, 255, 255), width=2)
        cv.text((cx - 3, cy - 5), str(num), F(8, True), (255, 255, 255))
    # labels, greedy placement, pairwise disjoint, >= 9px from every dot
    font = F(10, True)
    placed = []
    for (num, label, lon, lat), (cx, cy) in zip(PINS, dots):
        tw = font.getlength(label)
        th = font.getbbox(label)[3] - font.getbbox(label)[1]
        bh = th + 6
        cands = [(10, -bh - 6), (10, 8), (-tw - 16, -bh - 6),
                 (-tw - 16, 8), (10, -bh // 2 - 2), (-tw - 16, -bh // 2 - 2)]
        done = False
        for dx, dy in cands:
            bx0, by0 = cx + dx, cy + dy
            box = (bx0, by0, bx0 + tw + 6, by0 + bh)
            if not (MAP_X + 2 <= box[0] and box[2] <= MAP_X + MAP_W - 2
                    and MAP_Y + 2 <= box[1] and box[3] <= MAP_Y + MAP_H - 2):
                continue
            if any(boxes_overlap(box, p) for p in placed):
                continue
            if any(rect_dist(px, py, box) < 9 for px, py in dots):
                continue
            d.rectangle(box, fill=PAPER, outline=INK)
            d.text((box[0] + 3, box[1] + 3), label, font=font, fill=INK)
            cv.boxes.append((box[0], box[1], box[2], box[3]))
            placed.append(box)
            done = True
            break
        assert done, "no clear spot for map label %r" % label
    assert len(placed) == len(PINS)
    d.rectangle([MAP_X, MAP_Y, MAP_X + MAP_W, MAP_Y + MAP_H], outline=INK, width=2)


def draw_pin_index(cv):
    d = cv.d
    cv.text((LEFT_X, 474), "PIN INDEX", F(11, True), RED)
    col_w = LEFT_W // 2
    for i, (num, s) in enumerate(PIN_INDEX):
        col, row = i % 2, i // 2
        x = LEFT_X + col * col_w
        y = PINIDX_Y0 + row * 19
        d.ellipse([x, y + 1, x + 11, y + 12], fill=RED)
        cv.text((x + 2, y + 1), str(num), F(8, True), (255, 255, 255))
        cv.need(s, F(9, True), col_w - 18, "pin index %d" % num)
        cv.text((x + 16, y + 1), s, F(9, True), INK)


def draw_also(cv):
    d = cv.d
    cv.text((LEFT_X, ALSO_HEAD_Y + 4), "ALSO IN THE NEWS \u2014 37 MORE STORIES",
            F(11, True), RED)
    d.line([(LEFT_X, ALSO_HEAD_Y + 22), (LEFT_X + LEFT_W, ALSO_HEAD_Y + 22)],
           fill=INK, width=1)
    col_w = LEFT_W // 2
    for col, items in enumerate((ALSO_LEFT, ALSO_RIGHT)):
        assert len(items) == (19 if col == 0 else 18), "also col %d count" % col
        x = LEFT_X + col * col_w
        for i, s in enumerate(items):
            y = ALSO_Y0 + i * ALSO_ROW_H
            assert s.startswith(("[C]", "[R]", "[CL]")), "also item untagged: %r" % s
            cv.need(s, F(9), col_w - 4, "also %d" % (i + 1))
            tag_end = s.index("]") + 1
            tag, rest = s[:tag_end], s[tag_end:].strip()
            cv.text((x, y), tag, F(9, True), RED if tag != "[C]" else NAVY)
            cv.text((x + F(9, True).getlength(tag) + 4, y), rest, F(9), INK)


# ------------------------------------------------------------ right column
def draw_macys_art(cv):
    d = cv.d
    x0, y0, x1, y1 = RIGHT_X, MID_TOP, RIGHT_END, MID_TOP + 140
    d.rectangle([x0, y0, x1, y1], fill=(135, 178, 214))
    # skyline
    for bx, bw, bh in [(0, 46, 52), (52, 38, 74), (96, 44, 60), (146, 40, 84),
                       (192, 48, 58), (246, 42, 76), (294, 46, 54),
                       (346, 40, 80), (392, 44, 62), (442, 44, 70),
                       (486, 26, 56)]:
        d.rectangle([x0 + bx, y1 - bh, x0 + bx + bw, y1], fill=(70, 90, 115))
        for wy in range(y1 - bh + 8, y1 - 6, 12):
            d.rectangle([x0 + bx + 6, wy, x0 + bx + 12, wy + 6],
                        fill=(247, 220, 120))
    # balloons (all inside the art box)
    d.ellipse([x0 + 60, y0 + 12, x0 + 150, y0 + 72], fill=RED,
              outline=(255, 255, 255), width=2)
    d.ellipse([x0 + 300, y0 + 8, x0 + 380, y0 + 58], fill=GOLD,
              outline=(255, 255, 255), width=2)
    d.ellipse([x0 + 400, y0 + 30, x0 + 470, y0 + 80], fill=NAVY,
              outline=(255, 255, 255), width=2)
    d.line([(x0 + 105, y0 + 72), (x0 + 105, y0 + 96)], fill=INK, width=2)
    d.line([(x0 + 340, y0 + 58), (x0 + 340, y0 + 82)], fill=INK, width=2)
    # wind streaks, kept >= 8px from the 100TH label box (label at bottom right)
    for sy in (y0 + 14, y0 + 26):
        d.line([(x0 + 180, sy), (x0 + 250, sy)], fill=(255, 255, 255), width=3)
    # 100TH badge, fully inside the art box
    label = "100TH"
    font = F(20, True)
    tw = font.getlength(label)
    bx0, by0 = x1 - tw - 22, y1 - 34
    box = (bx0, by0, bx0 + tw + 12, by0 + 28)
    assert box[0] >= x0 and box[1] >= y0 and box[2] <= x1 and box[3] <= y1
    for sy in (y0 + 14, y0 + 26):
        assert rect_dist(x0 + 215, sy, box) >= 8, "wind streak too close to 100TH"
    d.rectangle(box, fill=PAPER, outline=INK)
    d.text((box[0] + 6, box[1] + 3), label, font=font, fill=RED)
    cv.boxes.append((box[0], box[1], box[2], box[3]))
    d.rectangle([x0, y0, x1, y1], outline=INK, width=2)
    return y1


def draw_hero_macys(cv):
    d = cv.d
    art_bot = draw_macys_art(cv)
    tag, kicker, headline, deck, why, stat = HERO_MACYS
    y = art_bot + 8
    d.rectangle([RIGHT_X, art_bot, RIGHT_END, 448], fill=CARD_BG, outline=INK)
    cv.text((RIGHT_X + 10, y), tag, F(12, True), RED)
    cv.text((RIGHT_X + 52, y), kicker, F(11, True), MUTED)
    y += 20
    lines = cv.wrap(headline, F(15, True), RIGHT_W - 20, "macys headline")
    assert len(lines) <= 2, "macys headline > 2 lines"
    for ln in lines:
        cv.text((RIGHT_X + 10, y), ln, F(15, True), INK)
        y += 19
    lines = cv.wrap(deck, F(11), RIGHT_W - 20, "macys deck")
    assert len(lines) <= 2, "macys deck > 2 lines"
    for ln in lines:
        cv.text((RIGHT_X + 10, y), ln, F(11), INK)
        y += 14
    y += 2
    lines = cv.wrap(why, F(10), RIGHT_W - 20, "macys why")
    assert len(lines) <= 2, "macys why > 2 lines"
    for ln in lines:
        cv.text((RIGHT_X + 10, y), ln, F(10), INK)
        y += 13
    # stat bar must sit fully above the hero bottom (448) with a gap
    sy = 448 - 26
    assert y + 4 <= sy, "macys why overflows into stat bar"
    d.rectangle([RIGHT_X + 10, sy, RIGHT_END - 10, sy + 20], fill=NAVY)
    cv.need(stat, F(11, True), RIGHT_W - 40, "macys stat")
    d.text(((RIGHT_X + RIGHT_END) // 2, sy + 3), stat, font=F(11, True),
           fill=(255, 255, 255), anchor="ma")
    cv.boxes.append(d.textbbox(((RIGHT_X + RIGHT_END) // 2, sy + 3), stat,
                               font=F(11, True), anchor="ma"))


def draw_band(cv, y0, h, hero, art_kind):
    d = cv.d
    tag, kicker, headline, deck, why, stat = hero
    d.rectangle([RIGHT_X, y0, RIGHT_END, y0 + h], fill=BAND_BG, outline=INK)
    ax0, ay0, ax1, ay1 = RIGHT_X, y0, RIGHT_X + h, y0 + h
    if art_kind == "tanker":
        d.rectangle([ax0, ay0, ax1, ay1], fill=(30, 55, 80))
        d.rectangle([ax0 + 10, ay0 + h - 34, ax1 - 10, ay0 + h - 18],
                    fill=(20, 20, 20))
        d.rectangle([ax0 + 14, ay0 + h - 46, ax1 - 22, ay0 + h - 34],
                    fill=(90, 90, 90))
        d.polygon([(ax0 + 30, ay0 + 14), (ax0 + 38, ay0 + 30),
                   (ax0 + 24, ay0 + 30)], fill=(255, 170, 40))
        d.polygon([(ax0 + 52, ay0 + 10), (ax0 + 60, ay0 + 30),
                   (ax0 + 44, ay0 + 30)], fill=(255, 120, 30))
        d.ellipse([ax0 + 52, ay0 + 52, ax0 + 70, ay0 + 70], fill=INK,
                  outline=(255, 255, 255), width=1)
        for ang in range(0, 360, 45):
            r = math.radians(ang)
            d.line([(ax0 + 61 + 9 * math.cos(r), ay0 + 61 + 9 * math.sin(r)),
                    (ax0 + 61 + 13 * math.cos(r), ay0 + 61 + 13 * math.sin(r))],
                   fill=(255, 255, 255), width=1)
        lab, lfont = "2M", F(16, True)
        tw = lfont.getlength(lab)
        box = (ax1 - tw - 12, ay1 - 26, ax1 - 6, ay1 - 6)
        assert box[0] >= ax0 and box[1] >= ay0
        d.rectangle(box, fill=PAPER, outline=INK)
        d.text((box[0] + 3, box[1] + 2), lab, font=lfont, fill=RED)
        cv.boxes.append((box[0], box[1], box[2], box[3]))
    else:  # chart
        d.rectangle([ax0, ay0, ax1, ay1], fill=(232, 238, 226))
        bars = [18, 26, 22, 34, 44, 56]
        bw = (h - 16) // len(bars)
        for i, bh in enumerate(bars):
            bx = ax0 + 8 + i * bw
            d.rectangle([bx, ay1 - 8 - bh, bx + bw - 4, ay1 - 8],
                        fill=NAVY if i < 5 else RED)
        d.line([(ax0 + 8, ay1 - 8 - 56), (ax1 - 8, ay1 - 8 - 62)],
               fill=RED, width=3)
        lab, lfont = "+1.6%", F(13, True)
        tw = lfont.getlength(lab)
        box = (ax0 + 6, ay0 + 6, ax0 + 6 + tw + 8, ay0 + 6 + 20)
        assert box[2] <= ax1 and box[3] <= ay1
        d.rectangle(box, fill=PAPER, outline=INK)
        d.text((box[0] + 4, box[1] + 2), lab, font=lfont, fill=RED)
        cv.boxes.append((box[0], box[1], box[2], box[3]))
    tx = RIGHT_X + h + 10
    tw_avail = RIGHT_END - 10 - tx
    y = y0 + 7
    cv.text((tx, y), tag, F(12, True), RED)
    cv.text((tx + 46, y), kicker, F(10, True), MUTED)
    y += 18
    lines = cv.wrap(headline, F(13, True), tw_avail, "band headline")
    assert len(lines) <= 2, "band headline > 2 lines: %r" % headline
    for ln in lines:
        cv.text((tx, y), ln, F(13, True), INK)
        y += 16
    lines = cv.wrap(deck, F(10), tw_avail, "band deck")
    assert len(lines) <= 1, "band deck > 1 line: %r" % deck
    cv.text((tx, y), lines[0], F(10), INK)
    y += 13
    lines = cv.wrap(why, F(10), tw_avail, "band why")
    assert len(lines) <= 1, "band why > 1 line: %r" % why
    cv.text((tx, y), lines[0], F(10), INK)
    y += 13
    cv.need(stat, F(10, True), tw_avail, "band stat")
    cv.text((tx, y), stat, F(10, True), NAVY)
    assert y + 12 <= y0 + h - 4, "band text overflows bottom"


def draw_cards(cv):
    d = cv.d
    cv.text((RIGHT_X, CARDS_HEAD_Y + 2), "TEN MORE STORIES", F(11, True), RED)
    for r in range(CARD_ROWS):
        for c in range(2):
            idx = r * 2 + c
            tag, region, headline, deck = CARDS[idx]
            x0 = RIGHT_X + c * (CARD_W + 8)
            y0 = CARDS_Y0 + r * CARD_PITCH
            d.rectangle([x0, y0, x0 + CARD_W, y0 + CARD_H], fill=CARD_BG,
                        outline=INK)
            cv.text((x0 + 6, y0 + 4), tag, F(10, True),
                    RED if tag != "[C]" else NAVY)
            rx = x0 + 6 + F(10, True).getlength(tag) + 5
            cv.need(region, F(10, True), x0 + CARD_W - 6 - rx, "card region")
            cv.text((rx, y0 + 4), region, F(10, True), MUTED)
            y = y0 + 19
            lines = cv.wrap(headline, F(11, True), CARD_W - 12, "card headline")
            assert 1 <= len(lines) <= 2, "card headline lines: %r" % headline
            for ln in lines:
                cv.text((x0 + 6, y), ln, F(11, True), INK)
                y += 13
            lines = cv.wrap(deck, F(9), CARD_W - 12, "card deck")
            assert 1 <= len(lines) <= 2, "card deck lines: %r" % deck
            for ln in lines:
                cv.text((x0 + 6, y), ln, F(9), MUTED)
                y += 11
            assert y <= y0 + CARD_H - 2, "card overflows: %r" % headline


def draw_footer(cv):
    d = cv.d
    d.line([(8, 962), (1016, 962)], fill=INK, width=2)
    s1 = ("LEFT OUT ON PURPOSE: COP31 FAILED 22 NOV  \u00b7  SHENZHOU-24 "
          "LAUNCHED 25 NOV  \u00b7  CAIRO TANKER BLAST 25 NOV  \u00b7  "
          "CARTAGENA HOSTAGES FREED 25 NOV")
    cv.need(s1, F(10, True), 1000, "footer leftout")
    d.text((512, 972), s1, font=F(10, True), fill=INK, anchor="ma")
    cv.boxes.append(d.textbbox((512, 972), s1, font=F(10, True), anchor="ma"))
    s2 = ("SOURCES: REUTERS \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 UKMTO \u00b7 ONS "
          "\u00b7 KCNA \u00b7 FCC  \u2014  50 STORIES  \u00b7  THURSDAY 26 NOVEMBER 2026")
    cv.need(s2, F(10), 1000, "footer sources")
    d.text((512, 992), s2, font=F(10), fill=MUTED, anchor="ma")
    cv.boxes.append(d.textbbox((512, 992), s2, font=F(10), anchor="ma"))


# ---------------------------------------------------------------- checks
STOP = {"the", "and", "for", "with", "from", "that", "this", "into",
        "over", "after", "before", "near", "says", "said", "hits", "hit",
        "news", "more", "than", "also", "first", "year", "day", "nov",
        "why", "matter", "matters", "new", "york"}


def norm_words(s):
    out = []
    for w in s.lower().replace("$", " ").replace("%", " ").split():
        w = w.strip(".,;:!?()\"'[]\u2014-")
        if not w or w.isdigit():
            continue
        try:
            float(w)
            continue
        except ValueError:
            pass
        if w in STOP or len(w) <= 2:
            continue
        if w.endswith("s") and len(w) > 4:
            w = w[:-1]
        out.append(w)
    return set(out)


def dup_scan(items):
    seen = []
    for label, s in items:
        ws = norm_words(s)
        for olabel, ows in seen:
            shared = ws & ows
            assert len(shared) < 3, "dup-scan flag %s vs %s: %s" % (
                label, olabel, sorted(shared))
        seen.append((label, ws))


def main():
    assert len(CARDS) == 10, "cards != 10"
    assert len(ALSO_LEFT) + len(ALSO_RIGHT) == 37, "also != 37"
    assert len(PINS) == 8 and len(PIN_INDEX) == 8
    for tag, *_ in CARDS:
        assert tag in ("[C]", "[R]", "[CL]"), "bad card tag %r" % tag
    corpus = [("hero-macys", " ".join(HERO_MACYS[1:])),
              ("hero-hormuz", " ".join(HERO_HORMUZ[1:])),
              ("hero-tariff", " ".join(HERO_TARIFF[1:]))]
    corpus += [("card-%d" % i, " ".join(c[1:])) for i, c in enumerate(CARDS)]
    corpus += [("also-L%d" % i, s) for i, s in enumerate(ALSO_LEFT)]
    corpus += [("also-R%d" % i, s) for i, s in enumerate(ALSO_RIGHT)]
    dup_scan(corpus)
    for s in ALSO_LEFT + ALSO_RIGHT:
        if "25 Nov" in s:
            assert s.startswith("[CL]"), "25 Nov item not [CL]: %r" % s
    assert "senior official" not in " ".join(
        x for _, x in corpus).lower()
    assert "significant" not in " ".join(
        x for _, x in corpus).lower()
    assert "historic figure" in ALSO_LEFT[8] or "grandmaster" in ALSO_LEFT[8]

    cv = Canvas()
    draw_masthead(cv)
    draw_datecheck(cv)
    draw_timeline(cv)
    draw_map(cv)
    draw_pin_index(cv)
    draw_also(cv)
    draw_hero_macys(cv)
    draw_band(cv, 448, 84, HERO_HORMUZ, "tanker")
    draw_band(cv, 532, 84, HERO_TARIFF, "chart")
    draw_cards(cv)
    draw_footer(cv)
    # column divider + dividers must not cut any text
    cv.d.line([(500, 148), (500, 962)], fill=INK, width=1)
    cv.check_dividers()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    cv.img.save(out, "PNG", optimize=True)
    data = open(out, "rb").read()
    print("stories: 3 heroes + 10 cards + 37 also = 50")
    print("size: %d bytes" % len(data))
    print("dimensions: %dx%d" % cv.img.size)
    print("sha256: %s" % hashlib.sha256(data).hexdigest())
    print("asserts: all passed")


if __name__ == "__main__":
    main()
