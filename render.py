#!/usr/bin/env python3
"""Deterministic renderer for the Friday 4 December 2026 news image."""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
S = 2  # supersample for clean edges

# ---------- palette ----------
PAPER = (246, 243, 234)
INK = (17, 22, 33)
MUTED = (58, 64, 78)
RULE = (207, 202, 190)
NAVY = (16, 24, 42)
NAVY2 = (28, 39, 62)
RED = (190, 32, 45)
RED_DARK = (146, 22, 33)
GOLD = (194, 154, 63)
BLUE = (30, 86, 150)
TEAL = (20, 108, 103)
GREEN = (35, 118, 82)
WHITE = (255, 255, 255)
CREAM = (249, 245, 235)
TINT_BLUE = (231, 239, 248)
TINT_RED = (250, 234, 234)
TINT_GOLD = (249, 241, 222)
TINT_TEAL = (229, 242, 239)
TINT_GREEN = (231, 243, 235)

FONT = "/usr/share/fonts/truetype/noto/"
F = {
    "xbold": FONT + "NotoSans-ExtraBold.ttf",
    "black": FONT + "NotoSans-Black.ttf",
    "bold": FONT + "NotoSans-Bold.ttf",
    "semi": FONT + "NotoSans-SemiBold.ttf",
    "reg": FONT + "NotoSans-Regular.ttf",
    "med": FONT + "NotoSans-Medium.ttf",
    "cxb": FONT + "NotoSans-CondensedExtraBold.ttf",
    "cb": FONT + "NotoSans-CondensedBold.ttf",
    "cm": FONT + "NotoSans-CondensedMedium.ttf",
    "cr": FONT + "NotoSans-CondensedRegular.ttf",
    "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
}
_cache = {}


def font(key, size):
    k = (key, size)
    if k not in _cache:
        _cache[k] = ImageFont.truetype(F[key], int(round(size * S)))
    return _cache[k]


def tw(key, size, text):
    return font(key, size).getlength(text) / S


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), PAPER)
        self.d = ImageDraw.Draw(self.img)
        self.records = []

    def rect(self, x0, y0, x1, y1, fill=None, outline=None, width=1, radius=0):
        box = [x0 * S, y0 * S, x1 * S, y1 * S]
        if radius:
            self.d.rounded_rectangle(box, radius=radius * S, fill=fill,
                                     outline=outline, width=max(1, int(width * S)))
        else:
            self.d.rectangle(box, fill=fill, outline=outline,
                             width=max(1, int(width * S)))

    def line(self, pts, fill, width=1):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill,
                     width=max(1, int(width * S)), joint="curve")

    def ellipse(self, x0, y0, x1, y1, fill=None, outline=None, width=1):
        self.d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], fill=fill,
                       outline=outline, width=max(1, int(width * S)))

    def poly(self, pts, fill=None, outline=None, width=1):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=fill,
                       outline=outline, width=max(1, int(width * S)))

    def text(self, x, y, s, key, size, fill=INK, anchor="la", spacing=0):
        f = font(key, size)
        try:
            bb = self.d.textbbox((x * S, y * S), s, font=f, anchor=anchor)
            self.records.append((s, [v / S for v in bb], key, size))
        except Exception:
            pass
        if spacing:
            # draw glyph by glyph for letterspaced small caps
            cx = x
            for ch in s:
                self.d.text((cx * S, y * S), ch, font=f, fill=fill, anchor=anchor)
                cx += (f.getlength(ch) / S) + spacing
            return cx - spacing
        self.d.text((x * S, y * S), s, font=f, fill=fill, anchor=anchor)
        return x + f.getlength(s) / S

    def chip(self, x, y, label, fg, bg, key="bold", size=20, padx=10, pady=5,
             border=None, radius=3):
        w = tw(key, size, label)
        h = size + pady * 2
        self.rect(x, y, x + w + padx * 2, y + h, fill=bg, outline=border,
                  width=1, radius=radius)
        self.text(x + padx, y + h / 2, label, key, size, fg, anchor="lm")
        return w + padx * 2, h

    def finish(self, path):
        out = self.img.resize((W, H), Image.LANCZOS)
        out.save(path, "PNG", optimize=True)
        return out


# ---------- icons ----------
def icon(c, kind, x, y, w, h, col):
    cx, cy = x + w / 2, y + h / 2
    if kind == "chart":
        for i, bh in enumerate((0.35, 0.52, 0.28)):
            bx = x + w * (0.12 + i * 0.26)
            c.rect(bx, y + h * (1 - bh), bx + w * 0.16, y + h * 0.9,
                   fill=col, radius=1)
        c.line([(x + w * 0.10, y + h * 0.30), (x + w * 0.45, y + h * 0.40),
                (x + w * 0.70, y + h * 0.28), (x + w * 0.92, y + h * 0.50)],
               RED, 2)
        c.poly([(x + w * 0.92, y + h * 0.50), (x + w * 0.78, y + h * 0.46),
                (x + w * 0.86, y + h * 0.62)], fill=RED)
    elif kind == "people":
        for dx, sc in ((0.20, 1.0), (0.50, 1.15), (0.80, 1.0)):
            c.ellipse(cx + w * (dx - 0.5) - w * 0.09 * sc,
                      y + h * 0.20 - h * 0.02 * sc,
                      cx + w * (dx - 0.5) + w * 0.09 * sc,
                      y + h * 0.38 + h * 0.02 * sc, fill=col)
            c.rect(cx + w * (dx - 0.5) - w * 0.12 * sc, y + h * 0.44,
                   cx + w * (dx - 0.5) + w * 0.12 * sc, y + h * 0.82,
                   fill=col, radius=3)
    elif kind == "rupee":
        c.text(cx, cy + h * 0.04, "₹", "bold", h * 0.86, col, anchor="mm")
    elif kind == "ship":
        c.poly([(x + w * 0.08, y + h * 0.60), (x + w * 0.92, y + h * 0.60),
                (x + w * 0.80, y + h * 0.82), (x + w * 0.20, y + h * 0.82)], fill=col)
        c.rect(x + w * 0.44, y + h * 0.38, x + w * 0.64, y + h * 0.60, fill=col)
        c.rect(x + w * 0.50, y + h * 0.22, x + w * 0.58, y + h * 0.38, fill=col)
        # mine
        for a in range(0, 360, 45):
            import math
            r0, r1 = w * 0.10, w * 0.16
            mx, my = x + w * 0.78, y + h * 0.30
            c.line([(mx + math.cos(math.radians(a)) * r0,
                     my + math.sin(math.radians(a)) * r0),
                    (mx + math.cos(math.radians(a)) * r1,
                     my + math.sin(math.radians(a)) * r1)], RED, 2)
        c.ellipse(x + w * 0.72, y + h * 0.24, x + w * 0.84, y + h * 0.36, fill=RED)
    elif kind == "chip":
        c.rect(x + w * 0.16, y + h * 0.16, x + w * 0.84, y + h * 0.84,
               fill=col, radius=3)
        c.rect(x + w * 0.30, y + h * 0.30, x + w * 0.70, y + h * 0.70,
               fill=PAPER, radius=1)
        for i in range(4):
            t = 0.24 + i * 0.17
            c.line([(x + w * t, y + h * 0.10), (x + w * t, y + h * 0.16)], col, 2)
            c.line([(x + w * t, y + h * 0.84), (x + w * t, y + h * 0.90)], col, 2)
            c.line([(x + w * 0.10, y + h * t), (x + w * 0.16, y + h * t)], col, 2)
            c.line([(x + w * 0.84, y + h * t), (x + w * 0.90, y + h * t)], col, 2)
    elif kind == "gavel":
        c.line([(x + w * 0.20, y + h * 0.78), (x + w * 0.62, y + h * 0.36)], col, 4)
        c.poly([(x + w * 0.55, y + h * 0.18), (x + w * 0.82, y + h * 0.10),
                (x + w * 0.92, y + h * 0.34), (x + w * 0.66, y + h * 0.42)], fill=col)
        c.rect(x + w * 0.14, y + h * 0.82, x + w * 0.72, y + h * 0.90, fill=col, radius=1)
    elif kind == "megaphone":
        c.poly([(x + w * 0.18, y + h * 0.42), (x + w * 0.62, y + h * 0.20),
                (x + w * 0.62, y + h * 0.68), (x + w * 0.18, y + h * 0.56)], fill=col)
        c.rect(x + w * 0.10, y + h * 0.42, x + w * 0.20, y + h * 0.56, fill=col)
        for i, rr in enumerate((0.16, 0.24, 0.32)):
            c.line([(x + w * (0.66 + rr), y + h * (0.30 - rr * 0.2)),
                    (x + w * (0.74 + rr), y + h * (0.44 - rr * 0.1))], RED, 2)
    elif kind == "globe":
        c.ellipse(x + w * 0.12, y + h * 0.12, x + w * 0.88, y + h * 0.88,
                  outline=col, width=3)
        c.ellipse(x + w * 0.34, y + h * 0.12, x + w * 0.66, y + h * 0.88,
                  outline=col, width=2)
        c.line([(x + w * 0.14, y + h * 0.50), (x + w * 0.86, y + h * 0.50)], col, 2)
        c.line([(x + w * 0.20, y + h * 0.30), (x + w * 0.80, y + h * 0.30)], col, 2)
        c.line([(x + w * 0.20, y + h * 0.70), (x + w * 0.80, y + h * 0.70)], col, 2)
    elif kind == "sun":
        c.ellipse(cx - w * 0.22, cy - h * 0.22, cx + w * 0.22, cy + h * 0.22, fill=GOLD)
        import math
        for a in range(0, 360, 45):
            c.line([(cx + math.cos(math.radians(a)) * w * 0.30,
                     cy + math.sin(math.radians(a)) * h * 0.30),
                    (cx + math.cos(math.radians(a)) * w * 0.42,
                     cy + math.sin(math.radians(a)) * h * 0.42)], GOLD, 3)
    elif kind == "thermo":
        c.rect(cx - w * 0.10, y + h * 0.10, cx + w * 0.10, y + h * 0.66,
               fill=col, radius=4)
        c.ellipse(cx - w * 0.22, y + h * 0.58, cx + w * 0.22, y + h * 0.96, fill=col)
        c.rect(cx - w * 0.04, y + h * 0.34, cx + w * 0.04, y + h * 0.68,
               fill=RED, radius=2)
        c.ellipse(cx - w * 0.11, y + h * 0.67, cx + w * 0.11, y + h * 0.89, fill=RED)
    elif kind == "plane":
        c.poly([(x + w * 0.10, y + h * 0.56), (x + w * 0.86, y + h * 0.40),
                (x + w * 0.92, y + h * 0.48), (x + w * 0.48, y + h * 0.60),
                (x + w * 0.44, y + h * 0.84), (x + w * 0.34, y + h * 0.84),
                (x + w * 0.36, y + h * 0.64), (x + w * 0.14, y + h * 0.70)], fill=col)
    elif kind == "candle":
        c.rect(cx - w * 0.12, y + h * 0.38, cx + w * 0.12, y + h * 0.88,
               fill=col, radius=2)
        c.line([(cx, y + h * 0.38), (cx, y + h * 0.28)], INK, 2)
        c.poly([(cx, y + h * 0.10), (cx + w * 0.12, y + h * 0.24),
                (cx, y + h * 0.32), (cx - w * 0.12, y + h * 0.24)], fill=GOLD)
    elif kind == "pawn":
        c.ellipse(cx - w * 0.15, y + h * 0.08, cx + w * 0.15, y + h * 0.38, fill=col)
        c.rect(cx - w * 0.07, y + h * 0.36, cx + w * 0.07, y + h * 0.50, fill=col)
        c.poly([(cx - w * 0.24, y + h * 0.78), (cx - w * 0.14, y + h * 0.50),
                (cx + w * 0.14, y + h * 0.50), (cx + w * 0.24, y + h * 0.78)], fill=col)
        c.rect(cx - w * 0.28, y + h * 0.78, cx + w * 0.28, y + h * 0.88, fill=col, radius=1)
    elif kind == "flag":
        c.line([(x + w * 0.28, y + h * 0.10), (x + w * 0.28, y + h * 0.90)], col, 3)
        c.poly([(x + w * 0.30, y + h * 0.14), (x + w * 0.86, y + h * 0.26),
                (x + w * 0.30, y + h * 0.44)], fill=col)


# ---------- helpers ----------
def check_records(records):
    import sys
    bad = []
    for s, (x0, y0, x1, y1), k, z in records:
        if x0 < -0.5 or y0 < -0.5 or x1 > W + 0.5 or y1 > H + 0.5:
            bad.append(("OUT", s, (x0, y0, x1, y1)))
    for i in range(len(records)):
        for j in range(i + 1, len(records)):
            a = records[i][1]; b = records[j][1]
            ix = min(a[2], b[2]) - max(a[0], b[0])
            iy = min(a[3], b[3]) - max(a[1], b[1])
            if ix > 2 and iy > 2:
                bad.append(("OVERLAP", records[i][0], records[j][0],
                            (round(ix, 1), round(iy, 1))))
    if "--dump" in sys.argv:
        for s, bb, k, z in records:
            print(f"  {bb[0]:6.1f} {bb[1]:6.1f} {bb[2]:6.1f} {bb[3]:6.1f}  {k}{z}  {s}")
    print("TEXT RECORDS", len(records), "ISSUES", len(bad))
    for b in bad[:80]:
        print("  ", b)

def text_block(c, x, y, lines, key, size, fill, lh):
    for i, ln in enumerate(lines):
        c.text(x, y + i * lh, ln, key, size, fill, anchor="ls")


def main():
    c = Canvas()

    # ================= header =================
    c.rect(0, 0, W, H, fill=PAPER)
    c.rect(0, 0, W, 6, fill=RED)
    c.rect(0, 6, W, 104, fill=NAVY)
    c.rect(0, 102, W, 104, fill=GOLD)

    c.text(26, 16, "THE WORLD · FRIDAY EDITION", "cb", 20, GOLD, spacing=1.1)
    c.text(24, 32, "Friday 4 December 2026", "xbold", 52, CREAM)
    # right badge
    bw, bh = c.chip(1000 - 130, 18, "23 STORIES", CREAM, RED, "bold", 20, padx=10, pady=7)
    c.text(999, 64, "6 continents · 1 day", "cm", 20, CREAM, anchor="ra")

    # ================= Kyiv lead =================
    KY0, KY1 = 112, 304
    c.rect(24, KY0, 1000, KY1, fill=WHITE, outline=RULE, width=1, radius=4)
    c.rect(24, KY0, 33, KY1, fill=RED, radius=0)
    c.chip(46, 122, "KYIV MOURNS EARLIER VICTIMS", WHITE, RED, "bold", 20, padx=10, pady=5)
    c.text(46, 190, "Kyiv mourns as", "cxb", 40, INK, anchor="ls")
    c.text(46, 237, "missiles strike again", "cxb", 40, INK, anchor="ls")
    c.text(46, 274, "A fresh attack hit Friday night, as Kyiv mourned the Dec 2–3 victims.",
           "cm", 21, INK, anchor="ls")

    # art panel
    AX0, AX1 = 692, 1000
    c.rect(AX0, KY0, AX1, KY1, fill=NAVY, radius=4)
    c.text(710, 118, "13", "xbold", 72, CREAM, anchor="la")
    c.text(710, 215, "killed in Dec 2–3", "cm", 20, CREAM, anchor="ls")
    c.text(710, 239, "strikes, per mayor", "cm", 20, CREAM, anchor="ls")
    # skyline
    sk = [(700, 292, 724, 266), (728, 292, 750, 252), (754, 292, 780, 272),
          (784, 292, 805, 258), (809, 292, 835, 278), (839, 292, 862, 262),
          (866, 292, 888, 274), (892, 292, 918, 254), (922, 292, 948, 270),
          (952, 292, 978, 260), (982, 292, 999, 280)]
    for (a, b, cc, dd) in sk:
        c.rect(a, dd, cc, b, fill=NAVY2)
    # lit windows
    for (wx, wy) in [(734, 272), (760, 282), (790, 268), (844, 272), (872, 282),
                     (900, 266), (930, 280), (958, 270), (986, 286)]:
        c.rect(wx, wy, wx + 5, wy + 7, fill=GOLD)
    # missile trail + burst
    c.line([(992, 120), (960, 160), (940, 200), (900, 242), (872, 262)], RED, 3)
    c.line([(992, 120), (960, 160), (940, 200), (900, 242), (872, 262)], GOLD, 1)
    c.ellipse(858, 248, 886, 276, fill=RED)
    c.ellipse(864, 254, 880, 270, fill=GOLD)
    for a in range(0, 360, 30):
        import math
        c.line([(872 + math.cos(math.radians(a)) * 12,
                 262 + math.sin(math.radians(a)) * 12),
                (872 + math.cos(math.radians(a)) * 21,
                 262 + math.sin(math.radians(a)) * 21)], GOLD, 2)
    # candle
    c.rect(960, 244, 978, 292, fill=CREAM, radius=2)
    c.poly([(969, 224), (978, 240), (969, 246), (960, 240)], fill=GOLD)
    c.line([(969, 244), (969, 232)], RED, 2)

    # ================= two leads =================
    LY0, LY1 = 312, 512
    # payroll
    c.rect(24, LY0, 500, LY1, fill=WHITE, outline=RULE, width=1, radius=4)
    c.rect(24, LY0, 500, LY0 + 6, fill=BLUE, radius=0)
    c.chip(40, 318, "BLS · RELEASED FRIDAY", WHITE, BLUE, "bold", 20, padx=9, pady=5)
    c.text(40, 378, "US employers shed", "cxb", 32, INK, anchor="ls")
    c.text(40, 412, "jobs in November", "cxb", 32, INK, anchor="ls")
    c.text(40, 458, "-6,000", "xbold", 46, BLUE, anchor="ls")
    c.text(198, 450, "nonfarm payrolls · Nov", "cm", 20, INK, anchor="ls")
    c.text(198, 474, "unemployment 4.0%", "cm", 20, INK, anchor="ls")
    c.text(40, 500, "Consensus ~+90,000; BLS: essentially unchanged.",
           "cm", 20, MUTED, anchor="ls")
    icon(c, "chart", 448, 424, 34, 42, BLUE)

    # Papua
    c.rect(524, LY0, 1000, LY1, fill=WHITE, outline=RULE, width=1, radius=4)
    c.rect(524, LY0, 1000, LY0 + 6, fill=RED, radius=0)
    c.chip(540, 318, "POLICE UPDATE MULTI-DAY TOLL", WHITE, RED, "bold", 20, padx=9, pady=5)
    c.text(540, 378, "Papua police raise", "cxb", 32, INK, anchor="ls")
    c.text(540, 412, "unrest death toll", "cxb", 32, INK, anchor="ls")
    c.text(540, 458, "62", "xbold", 46, RED, anchor="ls")
    c.text(610, 448, "deaths over several days,", "cm", 24, INK, anchor="ls")
    c.text(610, 475, "not Friday · 69 injured", "cm", 24, INK, anchor="ls")
    c.text(540, 500, "After Dec 1 anniversary unrest; 39 died in Wamena.",
           "cm", 20, MUTED, anchor="ls")
    icon(c, "people", 944, 424, 38, 42, RED)

    # section rules
    c.rect(24, 517, 74, 519, fill=RED)
    c.line([(74, 518), (1000, 518)], RULE, 1)
    c.rect(24, 789, 74, 791, fill=RED)
    c.line([(74, 790), (1000, 790)], RULE, 1)

    # ================= mid cards =================
    mids = [
        ("rupee", "India raises repo rate 50bp to 6.00%", "RBI decision, Friday", BLUE),
        ("ship", "Iran says 3 tankers hit mines in Hormuz", "CAUSE UNCONFIRMED · IRGC CLAIM", RED),
        ("chip", "TSMC breaks ground on fifth advanced Arizona fab", "Groundbreaking, not production start", TEAL),
        ("gavel", "Sara Duterte testifies in impeachment trial", "Philippines VP; verdict not reached", BLUE),
        ("megaphone", "Tens of thousands rally for Muqtada al-Sadr", "Baghdad; Friday prayers back PM Ali al-Zaidi", GREEN),
        ("globe", "Mercosur leaders meet in Montevideo", "Joint communique issued", BLUE),
        ("sun", "Study estimates €112bn EU summer output cut", "Extreme summer weather; not ECB actual loss", GOLD),
        ("chart", "KOSPI closes down about 5%", "Six-session winning streak ends", RED),
        ("thermo", "Sydney heatwave: parts of Sydney top 41°C", "ABC: 39.4°C at Sydney Harbour", RED),
        ("plane", "Italy unions call national strike", "24-hour aviation action; hours vary", BLUE),
    ]
    M_Y0, M_H, M_GAP = 524, 50, 3
    for i, (ic, title, detail, col) in enumerate(mids):
        row = i // 2
        colx = 24 if i % 2 == 0 else 520
        y = M_Y0 + row * (M_H + M_GAP)
        c.rect(colx, y, colx + 480, y + M_H, fill=WHITE, outline=RULE, width=1, radius=4)
        c.rect(colx + 10, y + 9, colx + 42, y + 41, fill=(col[0], col[1], col[2]),
               radius=4)
        # light icon tile
        c.rect(colx + 10, y + 9, colx + 42, y + 41, fill=TINT_BLUE if col == BLUE else
               TINT_RED if col == RED else TINT_TEAL if col == TEAL else
               TINT_GREEN if col == GREEN else TINT_GOLD, radius=4)
        icon(c, ic, colx + 15, y + 14, 22, 22, col)
        c.text(colx + 50, y + 20, title, "cb", 20 if ic == "chip" else 21, INK,
               anchor="ls")
        c.text(colx + 50, y + 44, detail, "cb" if ic == "ship" else "cm",
               22 if ic == "ship" else 20, RED if ic == "ship" else MUTED,
               anchor="ls")

    # ================= briefs =================
    briefs_l = [
        "Yoon drone case: 30-year term cut to 23",
        "Woolworths misled on 266 'prices dropped' claims: court",
        "Bolton sentenced to 6 months for classified files",
        "Darfur group's Friday statement condemns Nyala strike",
        "Kampala sets Chameleone send-off route: police",
    ]
    briefs_r = [
        "Kim Jong Un back from China: KCNA via Yonhap",
        "Gambia election body lists seven before Saturday vote",
        "WSJ: OpenAI annualized revenue ~20% below Q4 goal",
        ("GAME 9 DRAWN", "Chess: Sindarov leads Gukesh 5.5–3.5"),
        "Hanukkah: first candle Friday night, before Shabbat",
    ]
    B_Y0, B_H, B_GAP = 796, 26, 4
    for i, s in enumerate(briefs_l):
        y = B_Y0 + i * (B_H + B_GAP)
        c.rect(30, y + 10, 38, y + 18, fill=RED, radius=1)
        c.text(46, y + 20, s, "cm", 20, INK, anchor="ls")
    for i, item in enumerate(briefs_r):
        y = B_Y0 + i * (B_H + B_GAP)
        x0 = 526
        if isinstance(item, tuple):
            label, s = item
            cw, ch = c.chip(x0, y, label, CREAM, RED, "bold", 20, padx=5, pady=3)
            c.text(x0 + cw + 10, y + 20, s, "cm", 20, INK, anchor="ls")
        else:
            c.rect(x0 + 6, y + 10, x0 + 14, y + 18, fill=RED, radius=1)
            c.text(x0 + 22, y + 20, item, "cm", 20, INK, anchor="ls")

    # tiny icon for Hanukkah
    icon(c, "candle", 1000 - 26, B_Y0 + 4 * (B_H + B_GAP) - 1, 16, 22, BLUE)

    # ================= date check strip =================
    c.rect(0, 952, W, H, fill=NAVY)
    c.rect(0, 952, W, 955, fill=GOLD)
    c.text(24, 971, "DATE CHECK", "cb", 20, GOLD, anchor="ls")
    c.text(132, 971, "reported earlier, not Friday: Gonzalez Venezuela arrival (Thu); Bitcoin slide (Thu);",
           "cm", 20, CREAM, anchor="ls")
    c.text(24, 996, "Buffett death (Dec 1); Nepal flood-death declaration (Thu); WMO El Niño (Thu); EU–Meta scam-ads finding (Thu).",
           "cm", 20, CREAM, anchor="ls")

    out = c.finish("entry.png")
    import sys
    if "--check" in sys.argv:
        check_records(c.records)
    print("wrote entry.png", out.size)


if __name__ == "__main__":
    main()
