#!/usr/bin/env python3
"""Deterministic 1024x1024 world-news page for Friday 4 December 2026.

Dense edition, rebuilt around a measured 1024 px grid. Every string is drawn
through T(), which records the real ink box, so check.py can prove that no run
overflows its column, leaves the canvas, collides with another run, or drops
below the 20 px legibility floor. No clock, no randomness, no network.
"""
import json
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
M = 22

BG = (247, 243, 234)
INK = (16, 17, 20)
RED = (158, 26, 22)
BLUE = (20, 52, 88)
MUT = (42, 44, 50)
LINE = (190, 181, 164)
PALE = (238, 231, 216)
PALE_RED = (250, 231, 224)
CARD = (255, 253, 248)
WHITE = (255, 255, 255)

FD = "/usr/share/fonts/truetype/noto/"
F_BLACK = FD + "NotoSansDisplay-Black.ttf"
F_BOLD = FD + "NotoSansDisplay-Bold.ttf"
F_SEMI = FD + "NotoSansDisplay-SemiBold.ttf"
F_MED = FD + "NotoSansDisplay-Medium.ttf"
F_REG = FD + "NotoSansDisplay-Regular.ttf"
F_COND = FD + "NotoSansDisplay-CondensedSemiBold.ttf"
F_COND_B = FD + "NotoSansDisplay-CondensedBold.ttf"

_fonts = {}
records = []
warnings = []


def font(path, size):
    key = (path, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]


def tw(s, f):
    return f.getlength(s)


def wrap(s, f, maxw):
    out, cur = [], ""
    for word in s.split():
        t = (cur + " " + word).strip()
        if tw(t, f) <= maxw or not cur:
            cur = t
        else:
            out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def fit(s, path, hi, lo, maxw, maxlines):
    for size in range(hi, lo - 1, -1):
        f = font(path, size)
        lines = wrap(s, f, maxw)
        if len(lines) <= maxlines:
            return f, lines
    f = font(path, lo)
    lines = wrap(s, f, maxw)
    if len(lines) > maxlines:
        warnings.append(f"FIT {s!r}: {len(lines)} lines at {lo}px")
    return f, lines


def one(s, path, hi, lo, maxw):
    f = font(path, hi)
    if tw(s, f) <= maxw:
        return f
    for size in range(hi, lo - 1, -1):
        f = font(path, size)
        if tw(s, f) <= maxw:
            return f
    warnings.append(f"WIDTH {s!r}: {tw(s, font(path, lo)):.0f} > {maxw}")
    return font(path, lo)


def T(d, x, y, s, f, fill, tag, anchor="lt", right=None, floor=20):
    d.text((x, y), s, font=f, fill=fill, anchor=anchor)
    x0, y0, x1, y1 = d.textbbox((x, y), s, font=f, anchor=anchor)
    records.append({"tag": tag, "text": s, "size": f.size, "x": x0, "y": y0,
                    "x1": x1, "y1": y1, "right": right, "floor": floor})
    return y1


def TL(d, x, y, lines, f, fill, tag, lh, right=None):
    for i, ln in enumerate(lines):
        T(d, x, y + i * lh, ln, f, fill, f"{tag}-{i}", right=right)


def chip(d, right, y, text):
    f = font(F_BOLD, 20)
    w = tw(text, f) + 18
    x = right - w
    d.rectangle([x, y, x + w, y + 32], outline=RED, width=2)
    T(d, x + 9, y + 5, text, f, RED, "chip")
    return x


# ---------------------------------------------------------------- icons
def ic_candle(d, x, y):
    d.rectangle([x + 12, y + 20, x + 34, y + 68], fill=CARD, outline=INK, width=2)
    d.rectangle([x + 12, y + 20, x + 34, y + 26], fill=INK)
    d.polygon([(x + 23, y), (x + 35, y + 16), (x + 11, y + 16)], fill=(208, 105, 34))


def ic_bars(d, x, y):
    for i, h in enumerate((14, 23, 32, 41)):
        d.rectangle([x + i * 12, y + 44 - h, x + i * 12 + 7, y + 44], fill=RED)


def ic_pin(d, x, y):
    d.ellipse([x, y, x + 28, y + 28], outline=RED, width=4)
    d.ellipse([x + 9, y + 9, x + 19, y + 19], fill=RED)
    d.polygon([(x + 5, y + 23), (x + 23, y + 23), (x + 14, y + 40)], fill=RED)


# ---------------------------------------------------------------- canvas
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
d.rectangle([0, 0, W, 6], fill=RED)

# ================================================================ header
T(d, M, 14, "FRIDAY 4 DECEMBER 2026", font(F_BLACK, 42), INK, "date")
fm = font(F_SEMI, 20)
T(d, W - M, 12, "WORLD NEWS · 30 STORIES", fm, INK, "mast", anchor="rt")
T(d, W - M, 36, "3 leads · 11 mid cards · 16 briefs", font(F_MED, 20), MUT, "mast-sub", anchor="rt")
d.rectangle([M, 58, W - M, 61], fill=INK)

# ================================================================ Kyiv lead
KY = 70
ic_candle(d, 150, KY + 2)
T(d, 23, KY + 22, "13", font(F_BLACK, 78), RED, "kyiv-num")
capf = font(F_SEMI, 21)
cap = wrap("deaths cited by the mayor after Dec 2–3 strikes", capf, 176)
TL(d, M, KY + 90, cap, capf, INK, "kyiv-cap", 23, right=202)

d.rectangle([210, KY + 4, 212, KY + 160], fill=LINE)

KX = 230
KR = W - M
T(d, KX, KY + 6, "KYIV · UKRAINE", font(F_BOLD, 20), BLUE, "kyiv-kick")
chip(d, KR, KY + 2, "KYIV MOURNS EARLIER VICTIMS")
fh, hl = fit("Kyiv mourns as missiles strike again", F_BLACK, 42, 34, KR - KX, 1)
TL(d, KX, KY + 34, hl, fh, INK, "kyiv-head", 46)
body = ("Residents mourned the 13 killed in the Dec 2–3 strikes. Hours later, "
        "a fresh ballistic missile attack hit the capital on Friday night.")
TL(d, KX, KY + 94, wrap(body, font(F_MED, 22), KR - KX), font(F_MED, 22),
   MUT, "kyiv-body", 25)

# ================================================================ payroll + Papua
PY = 250
PH = 146
PW = (W - 2 * M - 12) // 2
LX, RX = M, M + PW + 12
for x in (LX, RX):
    d.rectangle([x, PY, x + PW, PY + PH], fill=PALE)

jx = LX + 16
T(d, jx, PY + 6, "UNITED STATES · NOVEMBER", font(F_BOLD, 20), BLUE, "jobs-kick")
T(d, jx, PY + 26, "-6,000", font(F_BLACK, 54), RED, "jobs-num")
ic_bars(d, LX + PW - 64, PY + 26)
T(d, jx, PY + 76, "Employers shed 6,000 nonfarm jobs", font(F_SEMI, 22), INK, "jobs-1", right=LX + PW - 12)
T(d, jx, PY + 101, "BLS, released Friday: ‘essentially unchanged’", font(F_MED, 21), INK, "jobs-2", right=LX + PW - 12)
T(d, jx, PY + 125, "Jobless 4.0% · consensus about +90,000", font(F_MED, 21), INK, "jobs-3", right=LX + PW - 12)

px = RX + 16
T(d, px, PY + 6, "INDONESIA · PAPUA", font(F_BOLD, 20), BLUE, "pap-kick")
T(d, px, PY + 26, "62", font(F_BLACK, 54), RED, "pap-num")
T(d, px, PY + 73, "POLICE UPDATE FRIDAY · MULTI-DAY TOLL", font(F_COND_B, 26), INK, "pap-cap", right=RX + PW - 14)
psent = ["Police: 62 died over days of unrest after the",
         "Dec 1 anniversary; 69 injured, 39 in Wamena."]
pf = font(F_MED, 21)
for ln in psent:
    if tw(ln, pf) > PW - 28:
        warnings.append(f"PAPUA line too wide: {ln!r}")
TL(d, px, PY + 100, psent, pf, INK, "pap-sent", 22, right=RX + PW - 12)

# ================================================================ mid header
MY = 404
T(d, M, MY, "THE DAY’S NEWS", font(F_BOLD, 20), INK, "mid-h")
sub = "Main dispatches · Friday 4 December"
T(d, W - M, MY, sub, font(F_MED, 20), MUT, "mid-h-sub", anchor="rt")
d.rectangle([M, MY + 24, W - M, MY + 26], fill=LINE)

# ================================================================ RBI + Iran
SY = 436
SH = 84
rbi_w = 300
d.rectangle([M, SY, M + rbi_w, SY + SH], fill=CARD, outline=LINE, width=1)
d.rectangle([M, SY, M + 4, SY + SH], fill=BLUE)
T(d, M + 14, SY + 5, "OFFICIAL · RBI", font(F_SEMI, 20), BLUE, "rbi-kick")
frb, rbl = fit("India raises repo rate 50bp to 6.00%", F_COND_B, 24, 21, rbi_w - 28, 2)
TL(d, M + 14, SY + 21, rbl, frb, INK, "rbi-head", 23)
T(d, M + 14, SY + 63, "Decision announced Friday", font(F_MED, 20), MUT, "rbi-sub", right=M + rbi_w - 12)

IX, IR = M + rbi_w + 10, W - M
d.rectangle([IX, SY, IR, SY + SH], fill=PALE_RED)
d.rectangle([IX, SY, IX + 5, SY + SH], fill=RED)
T(d, IX + 14, SY + 5, "STRAIT OF HORMUZ · IRAN’S CLAIM", font(F_BOLD, 20), RED, "ir-kick")
fih, ihl = fit("Iran says 3 tankers hit mines in Hormuz", F_COND_B, 27, 22, 450, 1)
TL(d, IX + 14, SY + 28, ihl, fih, INK, "ir-head", 30)
T(d, IX + 14, SY + 58, "IRGC claim Friday; unconfirmed", font(F_MED, 21), MUT, "ir-sub", right=IX + 455)

d.rectangle([IR - 214, SY + 8, IR - 4, SY + SH - 8], fill=RED)
T(d, IR - 204, SY + 12, "CAUSE", font(F_BOLD, 21), WHITE, "ir-c1")
T(d, IR - 204, SY + 35, "UNVERIFIED", font(F_BLACK, 24), WHITE, "ir-c2")

# ================================================================ grid cards
GX = M
GAPX = 10
GW = (W - 2 * M - 2 * GAPX) // 3
GH = 84
GAPY = 4
GY = 528
cards = [
    ("BUSINESS · ARIZONA", "TSMC breaks ground on fifth Arizona fab", "Phoenix campus; no output yet"),
    ("PHILIPPINES · POLITICS", "Sara Duterte testifies in impeachment trial", "Testimony Friday; no verdict"),
    ("IRAQ · BAGHDAD", "Tens of thousands rally for Sadr", "Friday prayers back PM al-Zaidi"),
    ("TRADE · SOUTH AMERICA", "Mercosur leaders meet in Montevideo", "Joint communique issued Friday"),
    ("STUDY · SUMMER HEAT", "Study: heat could cut EU output €112bn", "Estimate, not an ECB loss"),
    ("MARKETS · SOUTH KOREA", "KOSPI closes down about 5%", "Ends six sessions of gains"),
    ("AUSTRALIA · HEATWAVE", "Sydney heatwave: parts top 41°C", "ABC: 39.4°C at Sydney Harbour"),
    ("ITALY · TRANSPORT", "Italy unions call national strike", "24-hour aviation; hours vary"),
    ("RUSSIA · SAROV · FRIDAY", "Five killed in nuclear-centre blast", "Radiation levels called normal"),
]
for i, (lab, head, sub2) in enumerate(cards):
    r, c = divmod(i, 3)
    x = GX + c * (GW + GAPX)
    y = GY + r * (GH + GAPY)
    d.rectangle([x, y, x + GW, y + GH], fill=CARD, outline=LINE, width=1)
    d.rectangle([x, y, x + 3, y + GH], fill=BLUE)
    T(d, x + 12, y + 3, lab, font(F_SEMI, 20), BLUE, "c-kick")
    fch, chl = fit(head, F_COND_B, 21, 20, GW - 24, 2)
    TL(d, x + 12, y + 21, chl, fch, INK, "c-head", 21)
    T(d, x + 12, y + 63, sub2, font(F_MED, 20), INK, "c-sub", right=x + GW - 10)

# ================================================================ briefs
BHY = 796
T(d, M, BHY, "ALSO REPORTED FRIDAY", font(F_BOLD, 20), INK, "br-h")
bs = "16 more verified items"
T(d, W - M, BHY, bs, font(F_MED, 20), MUT, "br-h-sub", anchor="rt")
d.rectangle([M, BHY + 24, W - M, BHY + 26], fill=LINE)

briefs = [
    "Yoon drone case: sentence cut from 30 to 23 years",
    "KCNA via Yonhap: Kim back from China visit",
    "Court: Woolworths misled on 266 products",
    "Gambia: seven candidates; vote Saturday",
    "Bolton gets six months in classified case",
    "WSJ: OpenAI revenue ~20% below internal Q4 goal",
    "Darfur group condemns Thursday drone strike in Nyala",
    "Chess: Game 9 drawn; Sindarov leads Gukesh 5.5-3.5",
    "Police set Chameleone send-off route",
    "Hanukkah first candle Friday, before sunset",
    "Saudi-led coalition: missile downed, 23:00 UTC Fri",
    "WHO: Somalia suspected cholera up over 60% in 3 wks",
    "Colombia arrests three over media bombings",
    "Uzbekistan: president's daughter elected party leader",
    "Tunisia: 23 migrants found dead; four children",
    "Hong Kong: Abby Choi ex-husband, in-laws guilty",
]
BY = BHY + 30
BCOL = (W - 2 * M - 16) // 2
for i, text in enumerate(briefs):
    col, row = divmod(i, 8)
    x = M + col * (BCOL + 16)
    y = BY + row * 20
    d.rectangle([x, y + 7, x + 5, y + 13], fill=RED)
    f = one(text, F_COND, 20, 20, BCOL - 16)
    T(d, x + 14, y, text, f, INK, "brief", right=x + BCOL)

# ================================================================ date check
DCY = 990
d.rectangle([M, DCY, W - M, DCY + 2], fill=LINE)
T(d, M, DCY + 4,
  "DATE CHECK — not Friday news: González arrival, Bitcoin slide, WMO El Niño, Nepal flood, UK flu (all Thu)",
  font(F_MED, 20), MUT, "datecheck", right=W - M)

d.rectangle([0, H - 6, W, H], fill=RED)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out, optimize=True)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "layout.json"), "w") as fh:
    json.dump({"size": [W, H], "items": records}, fh, indent=0)
for w in warnings:
    print("WARN", w)
print("wrote", out, img.size, len(records), "text runs")
