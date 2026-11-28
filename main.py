#!/usr/bin/env python3
"""Sum up Saturday 28 November 2026 world news in one image.

Writes one 1024x1024 PNG. No network. Deterministic: same bytes every run.
All story data is embedded below, compiled 29 Nov 2026 from dated,
named sources (see NEWS_BRIEF.md).
"""

import os
import sys
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 24
CONTENT_W = W - 2 * MARGIN

# --- palette -------------------------------------------------------------
PAPER = (247, 243, 234)
INK = (26, 29, 33)
NAVY = (31, 58, 95)
RED = (179, 58, 43)
TEAL = (20, 102, 90)
AMBER = (150, 96, 10)
PURPLE = (91, 74, 138)
GREEN = (46, 110, 52)
SLATE = (84, 96, 110)
LAND = (205, 196, 172)
LAND_EDGE = (150, 140, 116)
OCEAN = (238, 234, 222)
CARD_BG = (255, 253, 248)
CARD_EDGE = (196, 188, 168)
MUTED = (96, 100, 104)

FIELD_COLORS = {
    "Conflict": RED,
    "Politics": NAVY,
    "Disaster": AMBER,
    "Economy": TEAL,
    "Energy": (140, 82, 20),
    "Health": GREEN,
    "Justice": PURPLE,
    "Science": SLATE,
    "Society": SLATE,
    "Technology": SLATE,
}

# --- story data ----------------------------------------------------------
# num, place, region, field, headline, summary, source, badge, pin(lon, lat)
CARDS = [
    (1, "KUNAR, AFGHANISTAN", "Asia", "Disaster",
     "Blast beside Afghan school kills 10",
     "Explosives depot blew up by a middle school in Asadabad; ±110 wounded, mostly children.",
     "BBC · NPR · CBC", "TOLL MAY RISE", (71, 35)),
    (2, "KYIV, UKRAINE", "Europe", "Conflict",
     "Russia claims 1,246 drones downed",
     "Ukraine reports 9+ killed, Kyiv infrastructure hit, 3 Russian refineries struck.",
     "Straits Times · SCMP · Hindu", "CLAIM UNVERIFIED", (31, 50.5)),
    (3, "TAIPEI, TAIWAN", "Asia", "Politics",
     "Taiwan votes: KMT holds Taipei",
     "Local elections in 22 cities and counties: KMT kept Taipei, ruling DPP gained seats.",
     "Guardian · France 24 · SCMP", None, (121, 23.5)),
    (4, "MADRID, SPAIN", "Europe", "Politics",
     "Spain votes Sunday in snap election",
     "Polls put the PP and Vox within reach of a majority after 8 years of Sánchez.",
     "Guardian · BBC · Al Jazeera", "VOTES SUN 29 NOV", (-7, 39)),
    (5, "GULF OF OMAN", "Middle East", "Conflict",
     "US disables ship defying blockade",
     "Aircraft struck the Palau-flagged Pacific Archer after warnings; 2nd such action.",
     "CBS · PBS · Japan Times", None, (57.5, 24)),
    (6, "GAZA CITY", "Middle East", "Conflict",
     "Israeli strike kills 2 MSF guards",
     "Fri-night strike by an MSF clinic. Israel calls the men Hamas; MSF rejects it.",
     "France 24 · BBC · MEE", "DISPUTED", (34, 30.8)),
    (7, "SANAA / RIYADH", "Middle East", "Conflict",
     "Missiles intercepted over Riyadh",
     "Cruise missile aimed at Riyadh destroyed; Saudi strikes on Sanaa wounded 15+.",
     "Africanews · MEE · Hindu", None, (44, 15)),
    (8, "MYANMAR", "Asia", "Conflict",
     "Airstrike on wedding kills ~20",
     "Witnesses: strike hit a wedding in a conflict area; rights group toll: 21+.",
     "Al Jazeera · SCMP · Hindu", "WITNESS REPORTS", (96, 22)),
    (9, "MELBOURNE, AUSTRALIA", "Oceania", "Politics",
     "Labor loses Victoria after 12 years",
     "Coalition wins a majority; Jess Wilson to become premier; Carroll lost his seat.",
     "The Guardian", None, (145, -38)),
    (10, "BRUSSELS, EU", "Europe", "Politics",
     "EU fails to agree 2028–34 budget",
     "Summit stalls over sharing $64bn in Ukraine loans; talks resume in December.",
     "CNBC · Euronews · Straits Times", None, (11, 53.5)),
    (11, "MALINDI, KENYA", "Africa", "Justice",
     "Cult leader guilty: 123 more deaths",
     "Paul Mackenzie and 29 followers convicted over Shakahola starvation deaths.",
     "Al Jazeera · RFI · BBC", None, (40, -3.5)),
    (12, "FALKLAND ISLANDS", "Americas", "Justice",
     "Tribunal rejects Argentina bid",
     "ITLOS voted 18–3 it lacks jurisdiction over sovereignty; Milei vows arbitration.",
     "BBC · CBS · MercoPress", None, (-58, -50.5)),
    (13, "ENTEBBE, UGANDA", "Africa", "Health",
     "Africa's first mRNA Ebola trial",
     "Bundibugyo Ebola vaccine trial with Moderna — a strain with no licensed vaccine.",
     "Africanews · Al Jazeera", None, (31.5, 1.5)),
    (14, "GENEVA / GLOBAL", "Global", "Health",
     "WHO: measles progress stalled",
     "Deaths hit a historic low in 2025, but US, Mexico, Bolivia lost elimination status.",
     "France 24 · UN News", None, (2, 43.5)),
    (15, "PIURA, PERU / ECUADOR", "Americas", "Disaster",
     "El Niño floods: 34 dead in Ecuador",
     "47,000 affected in Ecuador; about 2,000 families hit in Peru's Piura region.",
     "Al Jazeera · SCMP · Straits Times", None, (-79, -6)),
    (16, "PENNSYLVANIA, USA", "Americas", "Disaster",
     "Storms leave ~700,000 homes dark",
     "Coast-to-coast storms flooded roads Friday; Macy's parade postponed, held Saturday.",
     "BBC · UPI · Guardian", None, (-84, 42)),
    (17, "NEW YORK, USA", "Americas", "Economy",
     "Stocks rebound: S&P 500 +1.6%",
     "AI worries eased in a short Black Friday session; online sales +11% to $13.1bn.",
     "UPI · Straits Times · CNBC", None, (-70, 38)),
    (18, "LONDON, UK", "Europe", "Energy",
     "UK energy bills +26% in January",
     "Gas prices surged after the Iran war, lifting the cap for millions of households.",
     "BBC Business", None, (-3.5, 54.5)),
]

# text, region, field
BRIEFS = [
    ("Germany: record €556bn budget passes 317–260 · AP/Reuters", "Europe", "Politics"),
    ("Norse Atlantic files for bankruptcy (Fri) · CNBC", "Europe", "Economy"),
    ("Brent near $91 as Red Sea attacks tighten supply · OilPrice", "Middle East", "Energy"),
    ("Peru: military helicopter crash kills 8 · Horizon", "Americas", "Disaster"),
    ("Canary Islands: 8+ bodies found on migrant boat · Horizon", "Europe", "Society"),
    ("N. Korean hackers launder $6.3bn crypto, US says · J. Times", "Asia", "Justice"),
    ("Canada top court upholds Quebec symbols ban · BBC", "Americas", "Justice"),
    ("UN: hunger to deepen in 16 countries · CBC/PBS", "Global", "Society"),
    ("Denisovan remains + new lineage in S. China · Phys.org", "Asia", "Science"),
    ("Lula picks Trabuco as finance chief; real −1.65% · La Nación", "Americas", "Economy"),
    ("Netanyahu offers Eisenkot first turn as premier · F24", "Middle East", "Politics"),
    ("UK pensions dept confirms cyber-attack · Guardian", "Europe", "Technology"),
    ("Zelensky calls Trump–Putin 'friendship' strange · BBC", "Europe", "Politics"),
    ("Baghdad takes over Kurdish oil and borders · MEE", "Middle East", "Politics"),
    ("Hamas says chief's son survived Israeli strike · Al Jazeera", "Middle East", "Conflict"),
    ("US Air Force cloud reportedly hacked · Reuters", "Americas", "Technology"),
    ("Italy: drone killed 2 Italians in Kuwait · ANSA", "Middle East", "Conflict"),
    ("Syria: Sednaya survivor's long road home · NYT", "Middle East", "Society"),
    ("US: 2m children lost food stamps under cuts · NYT", "Americas", "Society"),
    ("BepiColombo reaches Mercury after glitch · iqmia", "Global", "Science"),
]

STATS = [
    ("1,246", "drones claimed downed*"),
    ("10 dead · 110 hurt", "Kunar school blast"),
    ("Brent ≈ $91", "Red Sea + Hormuz squeeze"),
    ("S&P 500 +1.6%", "Black Friday rebound"),
]

FOOTER = (
    "DATE CHECK · All stories dated Saturday 28 November 2026 (UTC) unless flagged: "
    "Spain votes Sun 29 Nov · Gaza strike Fri night 27 Nov, reported Sat · Norse Atlantic filed Fri. "
    "Sources named per card; day tracking: One Turn report (105 stories / 792 headlines)."
)

# --- stylized world map (lon/lat polygons, equirectangular) --------------
LAND_POLYS = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-78, 58), (-65, 50), (-60, 46), (-70, 42), (-74, 39),
     (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-89, 30), (-94, 29),
     (-97, 26), (-97, 22), (-94, 18), (-90, 21), (-87, 21), (-88, 16),
     (-83, 9), (-79, 9), (-83, 15), (-87, 13), (-92, 15), (-97, 16),
     (-102, 18), (-105, 20), (-110, 24), (-114, 29), (-117, 33),
     (-122, 37), (-124, 42), (-124, 48), (-130, 54), (-140, 60),
     (-152, 60), (-162, 61)],
    [(-58, 64), (-44, 60), (-32, 68), (-22, 70), (-20, 76), (-30, 82),
     (-50, 80), (-58, 76), (-55, 70)],
    [(-79, 9), (-72, 12), (-64, 10), (-52, 5), (-44, -3), (-35, -8),
     (-39, -13), (-40, -21), (-48, -26), (-52, -33), (-58, -39),
     (-65, -41), (-67, -46), (-69, -52), (-71, -54), (-74, -50),
     (-73, -44), (-73, -37), (-70, -30), (-70, -23), (-70, -18),
     (-75, -15), (-79, -8), (-81, -4), (-80, 1), (-77, 4)],
    [(-17, 15), (-10, 29), (-6, 35), (3, 37), (10, 37), (11, 34), (20, 32),
     (30, 31), (33, 27), (35, 24), (38, 20), (40, 15), (43, 12), (48, 11),
     (51, 12), (48, 5), (41, -2), (40, -10), (36, -20), (33, -27),
     (26, -34), (19, -35), (17, -32), (14, -22), (13, -12), (9, -1),
     (9, 4), (3, 6), (-7, 4), (-13, 8)],
    [(-9, 43), (-9, 37), (-2, 37), (0, 39), (3, 42), (7, 44), (10, 44),
     (12, 42), (14, 40), (16, 38), (18, 40), (15, 44), (19, 45), (23, 40),
     (23, 37), (26, 38), (28, 41), (30, 46), (23, 47), (19, 50), (14, 54),
     (8, 54), (8, 57), (5, 58), (5, 60), (10, 59), (18, 56), (21, 55),
     (24, 58), (28, 59), (30, 60), (28, 66), (25, 71), (18, 69), (12, 65),
     (5, 61), (0, 52), (-2, 49), (-5, 48), (-2, 44)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (1, 52), (1, 51)],
    [(30, 46), (40, 47), (48, 50), (55, 51), (60, 55), (68, 58), (75, 62),
     (85, 66), (95, 70), (105, 72), (115, 73), (125, 72), (140, 72),
     (155, 70), (170, 67), (178, 65), (170, 60), (160, 55), (156, 51),
     (142, 50), (140, 45), (135, 40), (129, 38), (122, 38), (120, 34),
     (122, 30), (118, 25), (110, 20), (108, 15), (105, 9), (103, 2),
     (100, 6), (98, 10), (97, 16), (92, 16), (92, 21), (88, 22), (86, 20),
     (80, 15), (77, 8), (72, 20), (66, 25), (61, 25), (57, 26), (59, 22),
     (55, 17), (52, 15), (45, 12), (43, 12), (42, 20), (44, 29), (36, 36),
     (30, 36), (27, 37)],
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
     (140, 45), (139, 39), (136, 35), (132, 33)],
    [(95, 5), (100, 0), (104, -3), (106, -6), (110, -7), (114, -7),
     (114, -9), (108, -8), (102, -4), (97, 2)],
    [(109, 1), (113, 4), (117, 6), (119, 1), (117, -2), (112, -3), (110, -1)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (147, -9),
     (142, -8), (137, -7), (132, -4)],
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (130, -32),
     (135, -35), (138, -35), (140, -38), (145, -38), (150, -37), (153, -32),
     (153, -27), (151, -24), (146, -19), (142, -11), (142, -15), (141, -17),
     (136, -15), (135, -12), (132, -11), (126, -14), (122, -17), (118, -20)],
    [(173, -35), (176, -38), (178, -38), (176, -40), (174, -41), (173, -39)],
    [(167, -46), (170, -44), (173, -42), (172, -44), (169, -47)],
]

LON_MIN, LON_MAX = -170.0, 182.0
LAT_MIN, LAT_MAX = -60.0, 78.0

warnings = []


def font(size, bold=False):
    here = os.path.dirname(os.path.abspath(__file__))
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for base in (os.path.join(here, "fonts"), "/usr/share/fonts/truetype/dejavu"):
        path = os.path.join(base, name)
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def wrap(draw, text, fnt, max_w, max_lines, tag):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        warnings.append(f"overflow {tag}: {text!r} -> {len(lines)} lines")
        lines = lines[:max_lines]
        last = lines[-1]
        while last and draw.textlength(last + "…", font=fnt) > max_w:
            last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
        lines[-1] = last + "…"
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, line_h):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += line_h
    return y


def badge(draw, x, y, text, color, fnt):
    tw = draw.textlength(text, font=fnt)
    draw.rounded_rectangle([x, y, x + tw + 10, y + 15], radius=3, fill=color)
    draw.text((x + 5, y + 2), text, font=fnt, fill=(255, 255, 255))
    return x + tw + 16


def card(draw, x, y, w, h, c, lead=False):
    num, place, region, field, headline, summary, source, bd, _pin = c
    color = FIELD_COLORS[field]
    draw.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=CARD_BG, outline=CARD_EDGE, width=1)
    draw.rectangle([x, y, x + 5, y + h], fill=color)
    chip = 30 if lead else 24
    draw.ellipse([x + 10, y + 8, x + 10 + chip, y + 8 + chip], fill=color)
    nf = font(15 if lead else 12, bold=True)
    ns = str(num)
    draw.text((x + 10 + chip / 2 - draw.textlength(ns, font=nf) / 2, y + 8 + (chip - 15) / 2 - 1),
              ns, font=nf, fill=(255, 255, 255))
    tx = x + 10 + chip + 8
    tw = x + w - tx - 8
    mf = font(9, bold=True)
    meta = f"{field.upper()} · {place}"
    draw.text((tx, y + 6), meta, font=mf, fill=color)
    if bd:
        bx = x + w - 8 - (draw.textlength(bd, font=mf) + 10)
        badge(draw, bx, y + 3, bd, RED if bd in ("CLAIM UNVERIFIED", "DISPUTED") else NAVY, mf)
    if lead:
        hf = font(16, bold=True)
        hl = wrap(draw, headline, hf, tw, 2, f"card{num} headline")
        draw_lines(draw, tx, y + 19, hl, hf, INK, 18)
        sf = font(11)
        sl = wrap(draw, summary, sf, tw, 2, f"card{num} summary")
        draw_lines(draw, tx, y + 55, sl, sf, (52, 56, 60), 13)
    else:
        hf = font(13, bold=True)
        hl = wrap(draw, headline, hf, tw, 1, f"card{num} headline")
        draw.text((tx, y + 17), hl[0], font=hf, fill=INK)
        sf = font(10)
        sl = wrap(draw, summary, sf, tw, 2, f"card{num} summary")
        draw_lines(draw, tx, y + 34, sl, sf, (52, 56, 60), 12)
    draw.text((tx, y + h - 14), f"Src: {source}", font=font(8.5), fill=MUTED)


def project(lon, lat, x, y, w, h):
    px = x + (lon - LON_MIN) / (LON_MAX - LON_MIN) * w
    py = y + (LAT_MAX - lat) / (LAT_MAX - LAT_MIN) * h
    return px, py


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # header
    d.text((MARGIN, 18), "WORLD NEWS · ONE IMAGE", font=font(12, bold=True), fill=RED)
    d.text((MARGIN, 34), "SATURDAY 28 NOVEMBER 2026", font=font(38, bold=True), fill=INK)
    d.text((MARGIN, 78), "The day's world news on one page — every story dated, sourced and pinned to the map.",
           font=font(11.5), fill=MUTED)
    right = ["105 STORIES TRACKED", "792 HEADLINES SCANNED", "WORLD MOOD: UNEASY"]
    ry = 22
    for ln in right:
        f = font(11, bold=True)
        d.text((W - MARGIN - d.textlength(ln, font=f), ry), ln, font=f, fill=NAVY)
        ry += 16
    d.rectangle([MARGIN, 100, W - MARGIN, 103], fill=INK)

    # numbers strip
    sy = 110
    d.rectangle([MARGIN, sy, W - MARGIN, sy + 46], fill=INK)
    col_w = CONTENT_W / 4
    for i, (big, small) in enumerate(STATS):
        cx = MARGIN + i * col_w + 14
        d.text((cx, sy + 5), big, font=font(16, bold=True), fill=(255, 255, 255))
        d.text((cx, sy + 27), small, font=font(9.5), fill=(205, 208, 212))
        if i:
            d.line([MARGIN + i * col_w, sy + 8, MARGIN + i * col_w, sy + 38], fill=(90, 94, 100), width=1)
    note = "*unverified claim"
    d.text((W - MARGIN - d.textlength(note, font=font(8)), sy + 35), note,
           font=font(8), fill=(170, 174, 180))

    # map + counts
    my = 164
    map_w, map_h = 648, 140
    d.rounded_rectangle([MARGIN, my, MARGIN + map_w, my + map_h], radius=6, fill=OCEAN, outline=CARD_EDGE)
    for lon in range(-150, 181, 30):
        gx, _ = project(lon, 0, MARGIN, my, map_w, map_h)
        d.line([gx, my + 2, gx, my + map_h - 2], fill=(226, 221, 205), width=1)
    for lat in range(-30, 76, 30):
        _, gy2 = project(0, lat, MARGIN, my, map_w, map_h)
        d.line([MARGIN + 2, gy2, MARGIN + map_w - 2, gy2], fill=(226, 221, 205), width=1)
    for poly in LAND_POLYS:
        pts = [project(lon, lat, MARGIN, my, map_w, map_h) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    pf = font(9, bold=True)
    for c in CARDS:
        lon, lat = c[8]
        px, py = project(lon, lat, MARGIN, my, map_w, map_h)
        r = 8
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED, outline=(255, 255, 255), width=1)
        ns = str(c[0])
        d.text((px - d.textlength(ns, font=pf) / 2, py - 5), ns, font=pf, fill=(255, 255, 255))
    lbl = "Pins = card numbers · positions approximate"
    d.text((MARGIN + map_w - 10 - d.textlength(lbl, font=font(8.5)), my + map_h - 15),
           lbl, font=font(8.5), fill=MUTED)

    # counts panel (computed from the same data that is drawn)
    regions = Counter([c[2] for c in CARDS] + [b[1] for b in BRIEFS])
    fields = Counter([c[3] for c in CARDS] + [b[2] for b in BRIEFS])
    total = len(CARDS) + len(BRIEFS)
    px0 = MARGIN + map_w + 12
    pw = W - MARGIN - px0
    d.rounded_rectangle([px0, my, px0 + pw, my + map_h], radius=6, fill=CARD_BG, outline=CARD_EDGE)
    d.text((px0 + 12, my + 7), f"{total} STORIES SHOWN", font=font(13, bold=True), fill=INK)
    half = pw / 2

    def count_col(x, title, counter, colored=False):
        d.text((x, my + 24), title, font=font(9, bold=True), fill=RED)
        yy = my + 36
        for name, n in sorted(counter.items(), key=lambda kv: (-kv[1], kv[0])):
            col = FIELD_COLORS[name] if colored else INK
            d.text((x, yy), name, font=font(9), fill=col)
            nf = font(9, bold=True)
            d.text((x + half - 16 - d.textlength(str(n), font=nf), yy), str(n), font=nf, fill=NAVY)
            yy += 10

    count_col(px0 + 12, "BY REGION", regions)
    count_col(px0 + half + 4, "BY FIELD", fields, colored=True)

    # lead cards
    ly = 312
    col_w3 = (CONTENT_W - 2 * 12) / 3
    for i in range(3):
        card(d, MARGIN + i * (col_w3 + 12), ly, col_w3, 96, CARDS[i], lead=True)

    # grid cards 4..18
    gy = 416
    row_h, gap_y = 74, 5
    rest = CARDS[3:]
    for i, c in enumerate(rest):
        r, col = divmod(i, 3)
        card(d, MARGIN + col * (col_w3 + 12), gy + r * (row_h + gap_y), col_w3, row_h, c)

    # briefs
    by = gy + 5 * row_h + 4 * gap_y + 8
    d.rectangle([MARGIN, by, W - MARGIN, by + 2], fill=INK)
    d.text((MARGIN, by + 5), "ALSO ON 28 NOVEMBER", font=font(12, bold=True), fill=INK)
    bf = font(9.5)
    bcol_w = (CONTENT_W - 16) / 2
    for i, (text, _r, field) in enumerate(BRIEFS):
        col, row = divmod(i, 10)
        bx = MARGIN + col * (bcol_w + 16)
        byy = by + 22 + row * 10.2
        d.rectangle([bx, byy + 3, bx + 5, byy + 8], fill=FIELD_COLORS[field])
        lines = wrap(d, text, bf, bcol_w - 12, 1, f"brief{i}")
        d.text((bx + 11, byy), lines[0], font=bf, fill=(40, 44, 48))

    # footer date-check
    fy = H - 24 - 56
    d.rectangle([MARGIN, fy, W - MARGIN, fy + 56], fill=NAVY)
    fl = wrap(d, FOOTER, font(10.5), CONTENT_W - 24, 3, "footer")
    draw_lines(d, MARGIN + 12, fy + 8, fl, font(10.5), (255, 255, 255), 14)

    return img


def main():
    img = render()
    target = os.environ.get("ENTRY_OUT", "/output/entry.png")
    try:
        os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
        img.save(target, format="PNG", compress_level=6)
    except OSError:
        target = os.path.join("output", "entry.png")
        os.makedirs("output", exist_ok=True)
        img.save(target, format="PNG", compress_level=6)
    for wmsg in warnings:
        print("WARN:", wmsg, file=sys.stderr)
    print("wrote", target, img.size)


if __name__ == "__main__":
    main()
