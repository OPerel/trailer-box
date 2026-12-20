#!/usr/bin/env python3
"""
שרטוטי התכנון: מייצר קובצי SVG ל-docs/assets/drawings/ לפי פרק 12 („נתוני ההדמיה״) ב-docs/design.md.

הרצה מתיקיית הפרויקט:
    python3 tools/drawings.py

מריצים אחרי כל שינוי בטבלה שבפרק 12. מידות במ״מ.
קואורדינטות: x לאורך הקופסה מהחזית (0) לאחור, y לרוחב מימין (0) לשמאל (צד הדלתות), z למעלה מתחתית הבסיס.
"""
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'docs' / 'assets' / 'drawings'

# ------------------------------------------------------------------ קריאת הטבלה מ-design.md
def read_table():
    text = (ROOT / 'docs' / 'design.md').read_text(encoding='utf-8')
    sec = text.split('## 12.', 1)[1].split('\n## ', 1)[0]
    vals = {}
    for m in re.finditer(r'^\|\s*`([\w.]+)`\s*\|[^|]*\|\s*([\d,.]+)\s*\|', sec, re.M):
        vals[m.group(1)] = float(m.group(2).replace(',', ''))
    return vals

V = read_table()
L, W, H = V['box.length'], V['box.width'], V['box.height']
DIV = V['pantry.divider']
PDEP = V['pantry.depth']
TL_L, TL_D = V['table_long.length'], V['table_long.depth']
TS_L, TS_D = V['table_short.length'], V['table_short.depth']
TH = V['tables.hinge_height']
REAR_ANG = V['rear.angle']
JO = V['jack.offset']
LIFT = V['jack.lift']
DECK_L, DECK_W = V['trailer.deck_length'], V['trailer.deck_width']
TW = V['trailer.total_width']
DECK_H = V['trailer.deck_height']
AXLES = int(V['trailer.axles'])
SHELF_H = V['top_shelf.height']
TK_L, TK_W, TK_H = V['tank.length'], V['tank.width'], V['tank.height']
FT_N, FT_S, FT_STACK = int(V['folding_tables.count']), V['folding_tables.size'], V['folding_tables.stack']
LEFT_ANG, RIGHT_ANG = V['pantry.left_angle'], V['pantry.right_angle']

# מידות פרופילים (לפי רשימת החיתוך בפרק 5.2)
BASE = 100          # RHS 100×50×3
POST_O = 50         # עמוד בפינה פתוחה / חוצץ
POST = 40
HEADER = 80         # RHS 80×40×3 (משקוף דופן שמאל ודלת אחורית)
TOP = 40            # מסגרת עליונה בצדדים הסגורים
FLOOR = 12
JOIST_STEP = 550
JACK = 65           # צינור ג׳ק
WHEEL_R = 280
WHEEL_W = 200

# נגזרות
PANTRY_OPEN = DIV - POST_O / 2 - POST_O          # בין עמוד הפינה הקדמי לחוצץ
FIXED = L - POST_O - (DIV + POST_O / 2)          # הדופן הקבועה
OPEN_H = H - BASE - HEADER                        # גובה פתח (מתחתית המשקוף לראש הבסיס)
LEAF = PANTRY_OPEN / 2
AXLE_X = [L / 2 + (i - (AXLES - 1) / 2) * 700 for i in range(AXLES)]
GROUND_ON_TRAILER = -DECK_H
GROUND_ON_LEGS = -(DECK_H + LIFT)
SHELF_END = L - POST_O - FT_S                     # המדף העליון נגמר איפה שהשולחנות המתקפלים מתחילים

C = dict(base='#0b4f8a', frame='#10131a', diag='#7d8796', jack='#c1121f', door='#0b4f8a',
         doorfill='rgba(11,79,138,0.10)', table='#f1d2a8', trailer='#5a6170', dim='#10131a', mut='#5a6170',
         zone_p='#f6d3d5', zone_t='#d6e4f0', zone_w='#9cc6ea', zone_l='#dfe6ee', zone_g='#f3e1b0', zone_s='#e9e3d6')
FONT = "Heebo, Arial, 'Segoe UI', sans-serif"

def f(v):
    return f'{v:.1f}'

# ------------------------------------------------------------------ SVG
class Sheet:
    """דף שרטוט: ממיר קואורדינטות מודל (u ימינה, v למעלה) לפיקסלים, ומחשב את ה-viewBox לבד."""
    def __init__(self, title, scale=0.2, v_down=False):
        self.s, self.title, self.v_down = scale, title, v_down
        self.items, self.xs, self.ys = [], [], []

    def P(self, u, v):
        x, y = u * self.s, (v if self.v_down else -v) * self.s
        self.xs.append(x); self.ys.append(y)
        return x, y

    def add(self, s):
        self.items.append(s)

    def rect(self, u0, v0, u1, v1, fill, stroke='none', sw=0.6, dash=None, op=1):
        x0, y0 = self.P(min(u0, u1), max(v0, v1) if not self.v_down else min(v0, v1))
        x1, y1 = self.P(max(u0, u1), min(v0, v1) if not self.v_down else max(v0, v1))
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<rect x="{f(x0)}" y="{f(y0)}" width="{f(x1 - x0)}" height="{f(y1 - y0)}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def line(self, u0, v0, u1, v1, stroke, w=1, dash=None, cap='butt'):
        x0, y0 = self.P(u0, v0); x1, y1 = self.P(u1, v1)
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<line x1="{f(x0)}" y1="{f(y0)}" x2="{f(x1)}" y2="{f(y1)}" stroke="{stroke}" stroke-width="{f(w)}" stroke-linecap="{cap}"{d}/>')

    def member(self, u0, v0, u1, v1, size, color):
        """פרופיל באלכסון כקו בעובי הפרופיל בקנה המידה."""
        self.line(u0, v0, u1, v1, color, max(size * self.s, 1.2))

    def poly(self, pts, fill, stroke, sw=0.8, dash=None, op=1):
        p = ' '.join(f'{f(x)},{f(y)}' for x, y in (self.P(u, v) for u, v in pts))
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<polygon points="{p}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def circle(self, u, v, r, stroke, dash=None, fill='none'):
        x, y = self.P(u, v); self.P(u - r, v - r); self.P(u + r, v + r)
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r * self.s)}" fill="{fill}" stroke="{stroke}" stroke-width="1"{d}/>')

    def text(self, u, v, t, size=12, color=None, weight=500, anchor='middle', rot=0):
        x, y = self.P(u, v)
        w = len(t) * size * 0.55                      # רוחב משוער, כדי שה-viewBox יכלול את כל הטקסט
        if not rot:
            x0 = x - w / 2 if anchor == 'middle' else (x - w if anchor == 'end' else x)
            self.xs += [x0, x0 + w]
            self.ys += [y - size]
        tr = f' transform="rotate({rot} {f(x)} {f(y)})"' if rot else ''
        self.add(f'<text x="{f(x)}" y="{f(y)}" font-size="{size}" font-weight="{weight}" fill="{color or C["dim"]}" '
                 f'text-anchor="{anchor}" font-family="{FONT}" paint-order="stroke" stroke="#fff" stroke-width="3" stroke-linejoin="round"{tr}>{t}</text>')

    def dim(self, u0, v0, u1, v1, label, off, horizontal=True, color=None):
        """קו מידה עם חיצים. off: היסט בפיקסלים (שלילי = למעלה / שמאלה)."""
        col = color or C['dim']
        x0, y0 = self.P(u0, v0); x1, y1 = self.P(u1, v1)
        if horizontal:
            y = (y0 if off < 0 else max(y0, y1)) + off
            self.ys.append(y - 14)
            self.add(f'<line x1="{f(x0)}" y1="{f(y0)}" x2="{f(x0)}" y2="{f(y)}" stroke="{C["mut"]}" stroke-width="0.5"/>'
                     f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x1)}" y2="{f(y)}" stroke="{C["mut"]}" stroke-width="0.5"/>'
                     f'<line x1="{f(x0)}" y1="{f(y)}" x2="{f(x1)}" y2="{f(y)}" stroke="{col}" stroke-width="0.9" marker-start="url(#a)" marker-end="url(#a)"/>'
                     f'<text x="{f((x0 + x1) / 2)}" y="{f(y - 5)}" font-size="12" font-weight="600" fill="{col}" text-anchor="middle" font-family="{FONT}" paint-order="stroke" stroke="#fff" stroke-width="3">{label}</text>')
        else:
            x = (x0 if off < 0 else max(x0, x1)) + off
            self.xs.append(x - 16); self.xs.append(x + 16)
            ym = (y0 + y1) / 2
            self.add(f'<line x1="{f(x0)}" y1="{f(y0)}" x2="{f(x)}" y2="{f(y0)}" stroke="{C["mut"]}" stroke-width="0.5"/>'
                     f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x)}" y2="{f(y1)}" stroke="{C["mut"]}" stroke-width="0.5"/>'
                     f'<line x1="{f(x)}" y1="{f(y0)}" x2="{f(x)}" y2="{f(y1)}" stroke="{col}" stroke-width="0.9" marker-start="url(#a)" marker-end="url(#a)"/>'
                     f'<text x="{f(x - 5)}" y="{f(ym)}" font-size="12" font-weight="600" fill="{col}" text-anchor="middle" font-family="{FONT}" paint-order="stroke" stroke="#fff" stroke-width="3" transform="rotate(-90 {f(x - 5)} {f(ym)})">{label}</text>')

    def svg(self):
        m = 30
        x0, x1 = min(self.xs) - m, max(self.xs) + m
        y0, y1 = min(self.ys) - m - 24, max(self.ys) + m
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{f(x0)} {f(y0)} {f(x1 - x0)} {f(y1 - y0)}" '
                f'width="{f(x1 - x0)}" height="{f(y1 - y0)}" font-family="{FONT}">'
                f'<defs><marker id="a" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                f'<path d="M0,1 L9,5 L0,9 z" fill="{C["dim"]}"/></marker></defs>'
                f'<rect x="{f(x0)}" y="{f(y0)}" width="{f(x1 - x0)}" height="{f(y1 - y0)}" fill="#fff"/>'
                f'<text x="{f((x0 + x1) / 2)}" y="{f(y0 + 22)}" font-size="15" font-weight="700" fill="{C["frame"]}" text-anchor="middle">{self.title}</text>')
        return head + ''.join(self.items) + '</svg>\n'

# ------------------------------------------------------------------ חלקים משותפים לחזיתות
def ground(sh, u0, u1, z):
    sh.line(u0, z, u1, z, C['frame'], 2)

def trailer_side(sh, U, front_left=True):
    """העגלה במבט צד: משטח, 2 סרנים ויצול (מקווקו)."""
    sh.rect(U(0), 0, U(DECK_L), -120, 'none', C['trailer'], 1, '5 4')
    for ax in AXLE_X:
        sh.circle(U(ax), GROUND_ON_TRAILER + WHEEL_R, WHEEL_R, C['trailer'], '5 4')
    sh.line(U(0), -80, U(-900), -200, C['trailer'], 1.2, '5 4')

def jack_elev(sh, u, z_ground, sign):
    """ג׳ק במבט חזית: צינור, תיבת הילוכים, רגל נשלפת ופלטה. u = מרכז הג׳ק."""
    sh.rect(u - JACK / 2, 450, u + JACK / 2, -50, C['jack'], op=0.85)
    sh.rect(u - 45, 530, u + 45, 450, C['jack'], op=0.85)
    sh.rect(u - 25, -50, u + 25, z_ground + 10, C['jack'], op=0.55)
    sh.rect(u - 75, z_ground + 10, u + 75, z_ground, C['jack'], op=0.85)
    sh.rect(u - sign * JO, 450, u, 0, '#9aa3ad', op=0.7)        # תושבת הפינה (מבט צד)

def box_frame_elev(sh, U, posts, top, diags=(), girt=None, header_left=False):
    """שלד דופן בחזית: בסיס, עמודים, מסגרת עליונה, אלכסונים וחגורת אמצע. U ממיר x/y לקואורדינטת הדף."""
    span = max(U(p[0]) for p in posts), min(U(p[0]) for p in posts)
    sh.rect(U(0) if U(0) < U(top[1]) else U(top[1]), BASE, U(top[1]) if U(0) < U(top[1]) else U(0), 0, C['base'])
    for x, w in posts:
        sh.rect(U(x) - w / 2, H - top[0], U(x) + w / 2, BASE, C['frame'])
    sh.rect(min(U(0), U(top[1])), H, max(U(0), U(top[1])), H - top[0], C['frame'])
    for a, b in diags:
        sh.member(U(a[0]), a[1], U(b[0]), b[1], POST, C['diag'])
    if girt:
        sh.member(U(girt[0]), (H + BASE) / 2, U(girt[1]), (H + BASE) / 2, 30, C['diag'])

# ------------------------------------------------------------------ 1. דופן שמאל (מבחוץ: החזית משמאל)
def left_side():
    sh = Sheet('דופן שמאל, מבט מבחוץ: מזווה (⅔) ודופן קבועה (⅓). הקופסה על העגלה, הכול סגור')
    U = lambda x: x
    ground(sh, -500, L + 500, GROUND_ON_TRAILER)
    trailer_side(sh, U)
    box_frame_elev(sh, U, [(POST_O / 2, POST_O), (DIV, POST_O), (L - POST_O / 2, POST_O)], (HEADER, L),
                   diags=[((L - POST_O, BASE), (DIV + POST_O / 2, H - HEADER))])
    sh.rect(DIV + POST_O / 2, H - HEADER, L - POST_O, BASE, '#e9edf2', op=0.6)
    sh.member(L - POST_O, BASE, DIV + POST_O / 2, H - HEADER, POST, C['diag'])
    # כנפי המזווה
    x0 = POST_O + 5
    for i in range(2):
        a, b = x0 + i * (LEAF + 5), x0 + i * (LEAF + 5) + LEAF - 5
        sh.rect(a, H - HEADER - 5, b, BASE + 5, C['doorfill'], C['door'], 1.2)
        hx, fx = (a, b) if i == 0 else (b, a)
        sh.line(hx, H - HEADER - 5, fx, BASE + 5, C['door'], 0.8, '6 4')
        for z in (0.15, 0.4, 0.65, 0.88):
            sh.rect(hx - 4, BASE + OPEN_H * z + 40, hx + 4, BASE + OPEN_H * z - 40, C['frame'])
    sh.line(DIV / 2 - 60, H - HEADER - 10, DIV / 2 - 60, BASE + 10, C['frame'], 1.6)
    sh.line(DIV / 2 + 60, H - HEADER - 10, DIV / 2 + 60, BASE + 10, C['frame'], 1.6)
    # שולחנות מקופלים
    tl0 = DIV + POST_O / 2 + (FIXED - TL_L) / 2
    sh.rect(tl0, TH + TL_D, tl0 + TL_L, TH, C['table'], C['jack'], 1)
    sh.text(tl0 + TL_L / 2, TH + TL_D / 2 - 30, 'שולחן ארוך, מקופל', 11, C['jack'])
    ts0 = DIV - POST_O / 2 - 470 - TS_L
    sh.rect(ts0, TH + TS_D, ts0 + TS_L, TH, C['table'], C['jack'], 1)
    sh.text(ts0 + TS_L / 2, TH + TS_D / 2 - 30, 'שולחן קצר, מקופל', 11, C['jack'])
    sh.text(POST_O + LEAF / 2, H * 0.62, 'כנף שמאל: עד 150°', 12, C['mut'])
    sh.text(POST_O + LEAF * 1.5, H * 0.62, 'כנף ימין: 90°', 12, C['mut'])
    for u, s in ((-JO, -1), (L + JO, 1)):
        jack_elev(sh, u, -125, s)
    sh.text(150, GROUND_ON_TRAILER - 40, '← חזית (יצול)', 12, C['mut'])
    sh.dim(POST_O, H, DIV - POST_O / 2, H, f'מזווה: פתח {PANTRY_OPEN:,.0f}', -50)
    sh.dim(DIV + POST_O / 2, H, L - POST_O, H, f'דופן קבועה: {FIXED:,.0f}', -50)
    sh.dim(0, H, L, H, f'{L:,.0f}', -85)
    sh.dim(L + 250, BASE, L + 250, H - HEADER, f'פתח {OPEN_H:,.0f}', 30, False)
    sh.dim(L + 250, 0, L + 250, H, f'{H:,.0f}', 75, False)
    sh.dim(-300, GROUND_ON_TRAILER, -300, TH, f'~{DECK_H + TH:,.0f} שולחנות מהקרקע', -30, False, C['jack'])
    return sh

# ------------------------------------------------------------------ 2. דופן ימין (מבחוץ: החזית מימין), על הרגליים
def right_side():
    sh = Sheet('דופן ימין, מבט מבחוץ: סגורה, עם אלכסונים. הקופסה על הרגליים והעגלה יצאה')
    U = lambda x: L - x
    ground(sh, -600, L + 600, GROUND_ON_LEGS)
    box_frame_elev(sh, U, [(POST_O / 2, POST_O), (1100, POST), (2200, POST), (L - POST_O / 2, POST_O)], (TOP, L),
                   diags=[((POST_O, BASE), (1100 - 20, H - TOP)), ((L - POST_O, BASE), (2200 + 20, H - TOP))],
                   girt=(POST_O, L - POST_O))
    for u, s in ((U(0) + JO, 1), (U(L) - JO, -1)):
        jack_elev(sh, u, GROUND_ON_LEGS, s)
        sh.member(u, GROUND_ON_LEGS + 250, u - s * 800, 0, 40, C['jack'])
    sh.text(U(0) - 150, GROUND_ON_LEGS - 40, 'חזית (יצול) →', 12, C['mut'])
    sh.dim(U(L), H, U(2200), H, '1,100', -50); sh.dim(U(2200), H, U(1100), H, '1,100', -50); sh.dim(U(1100), H, U(0), H, '1,100', -50)
    sh.dim(U(0) + 280, 0, U(0) + 280, H, f'{H:,.0f}', 30, False)
    sh.dim(U(0) + 280, GROUND_ON_LEGS, U(0) + 280, 0, f'{DECK_H + LIFT:,.0f}', 30, False)
    sh.text(L / 2, GROUND_ON_LEGS / 2, f'בין תחתית הקופסה לקרקע: משטח העגלה ({DECK_H:,.0f}) + הרמה ({LIFT:,.0f})', 12, C['mut'])
    sh.text(L / 2, GROUND_ON_LEGS / 2 - 140, 'תומכות נשלפות באדום', 11, C['jack'])
    return sh

# ------------------------------------------------------------------ 3. קצה קדמי (מבט מקדימה: ימין הקופסה משמאל השרטוט)
def front_end():
    sh = Sheet('קצה קדמי, מבט מקדימה: סגור, עם אלכסונים. העגלה יוצאת בין הרגליים')
    U = lambda y: y
    ground(sh, -500, W + 500, GROUND_ON_LEGS)
    box_frame_elev(sh, U, [(POST_O / 2, POST_O), (W / 2, POST), (W - POST_O / 2, POST_O)], (TOP, W),
                   diags=[((POST_O, BASE), (W / 2 - 20, H - TOP)), ((W - POST_O, BASE), (W / 2 + 20, H - TOP))],
                   girt=(POST_O, W - POST_O))
    # העגלה בחתך (מקווקו): משטח וגלגלים
    d0 = (W - DECK_W) / 2
    sh.rect(d0, GROUND_ON_LEGS + DECK_H, d0 + DECK_W, GROUND_ON_LEGS + DECK_H - 120, 'none', C['trailer'], 1, '5 4')
    for y in ((W - TW) / 2, (W + TW) / 2 - WHEEL_W):
        sh.rect(y, GROUND_ON_LEGS + 2 * WHEEL_R, y + WHEEL_W, GROUND_ON_LEGS, 'none', C['trailer'], 1, '5 4')
    for u, s in ((-JO, -1), (W + JO, 1)):
        jack_elev(sh, u, GROUND_ON_LEGS, s)
    clear = W + 2 * JO - 50
    sh.dim(-JO + 25, GROUND_ON_LEGS + 200, W + JO - 25, GROUND_ON_LEGS + 200, f'מרווח בין הרגליים ~{clear:,.0f}', 0, True, C['jack'])
    sh.dim((W - TW) / 2, GROUND_ON_LEGS, (W + TW) / 2, GROUND_ON_LEGS, f'העגלה {TW:,.0f}', 40)
    sh.dim(0, H, W, H, f'{W:,.0f}', -40)
    sh.dim(d0, GROUND_ON_LEGS + DECK_H - 120, d0 + DECK_W, GROUND_ON_LEGS + DECK_H - 120, f'משטח העגלה {DECK_W:,.0f}', 22, True, C['mut'])
    sh.text(0, H + 60, 'ימין', 12, C['mut']); sh.text(W, H + 60, 'שמאל (דלתות)', 12, C['mut'])
    return sh

# ------------------------------------------------------------------ 4. קצה אחורי (מבט מאחור: ימין הקופסה מימין השרטוט)
def rear_end():
    sh = Sheet('קצה אחורי, מבט מאחור: דלת אחת, צירים בצד ימין')
    U = lambda y: W - y
    ground(sh, -500, W + 500, GROUND_ON_TRAILER)
    box_frame_elev(sh, U, [(POST_O / 2, POST_O), (W - POST_O / 2, POST_O)], (HEADER, W))
    sh.rect(U(W - POST_O - 5), H - HEADER - 5, U(POST_O + 5), BASE + 5, C['doorfill'], C['door'], 1.2)
    sh.line(U(POST_O + 5), H - HEADER - 5, U(W - POST_O - 5), BASE + 5, C['door'], 0.8, '6 4')
    for z in (0.15, 0.4, 0.65, 0.88):
        sh.rect(U(POST_O) - 4, BASE + OPEN_H * z + 40, U(POST_O) + 4, BASE + OPEN_H * z - 40, C['frame'])
    sh.line(U(W - 150), H - HEADER - 10, U(W - 150), BASE + 10, C['frame'], 1.6)
    sh.rect(-60, 0, W + 60, -120, 'none', C['trailer'], 1, '5 4')
    for u, s in ((U(0) + JO, 1), (U(W) - JO, -1)):
        jack_elev(sh, u, -125, s)
    sh.text(W / 2, H * 0.62, f'כנף ~{W - 2 * POST_O:,.0f} × {OPEN_H:,.0f}', 13, C['door'])
    sh.text(W / 2, H * 0.5, f'נפתחת ימינה, עד ~{REAR_ANG:.0f}°', 12, C['mut'])
    sh.text(U(0), H + 60, 'ימין', 12, C['mut']); sh.text(U(W), H + 60, 'שמאל', 12, C['mut'])
    sh.dim(U(W - POST_O), H, U(POST_O), H, f'פתח {W - 2 * POST_O:,.0f}', -40)
    sh.dim(U(0) + 250, BASE, U(0) + 250, H - HEADER, f'{OPEN_H:,.0f}', 30, False)
    return sh

# ------------------------------------------------------------------ 5. תוכנית הבסיס
def base_plan():
    sh = Sheet('תוכנית הבסיס, מבט מלמעלה: קורות בסיס, קורות רצפה ותושבות ג׳קים', 0.2, v_down=True)
    sh.rect(0, 0, L, 50, C['base']); sh.rect(0, W - 50, L, W, C['base'])
    sh.rect(0, 50, 50, W - 50, C['base']); sh.rect(L - 50, 50, L, W - 50, C['base'])
    xs = [JOIST_STEP * i for i in range(1, int(L // JOIST_STEP)) if JOIST_STEP * i < L - 100]
    for x in xs:
        sh.rect(x - 20, 50, x + 20, W - 50, '#4d84b8')
    for cx, cy in ((0, 0), (L, 0), (0, W), (L, W)):
        sx = -1 if cx == 0 else 1; sy = -1 if cy == 0 else 1
        jx, jy = cx + sx * JO, cy + sy * JO
        sh.line(cx, cy, jx, jy, C['jack'], 3)
        sh.rect(jx - JACK / 2, jy - JACK / 2, jx + JACK / 2, jy + JACK / 2, C['jack'])
    edges = [0] + xs + [L]
    for a, b in zip(edges, edges[1:]):
        sh.dim(a, W, b, W, f'{b - a:,.0f}', 26, True, C['mut'])
    sh.dim(0, W, L, W, f'{L:,.0f}', 60)
    sh.dim(L, 0, L, W, f'{W:,.0f}', 50, False)
    sh.text(L / 2, 130, 'A: RHS 100×50×3', 11, C['base'], 600)
    sh.text(130, W / 2, 'B: RHS 100×50×3', 11, C['base'], 600, rot=-90)
    sh.text(xs[len(xs) // 2], W / 2, 'C: RHS 60×40×2', 11, C['frame'], 600, rot=-90)
    sh.text(-JO, -JO - 60, f'ג׳ק, {JO:.0f} מ״מ מהפינה בכל כיוון', 11, C['jack'], anchor='start')
    sh.text(-150, W / 2, 'חזית ←', 12, C['mut'], rot=-90)
    return sh

# ------------------------------------------------------------------ 6. פריסת הפנים
def layout():
    sh = Sheet('פריסת הפנים, מבט מלמעלה: הדלתות והשולחנות פתוחים', 0.2, v_down=True)
    sh.rect(0, 0, L, W, '#f3f6fa')
    zones = [
        (POST_O, W - PDEP, DIV - POST_O / 2, W - POST_O, C['zone_p'], 'מזווה', 'מדפים ב-3 קומות'),
        (SHELF_END, POST_O, L - POST_O, POST_O + FT_STACK, C['zone_t'], f'{FT_N} שולחנות מתקפלים', 'עומדים על הצד'),
        (POST_O, POST_O, SHELF_END - 50, 450, C['zone_l'], 'פריטים ארוכים', 'מסגרות שירותים, פח. מעל: מדף עליון'),
        (L - POST_O - 60 - TK_L, POST_O + FT_STACK + 80, L - POST_O - 60, POST_O + FT_STACK + 80 + TK_W, C['zone_w'], 'מיכל מים (ריק)', 'יוצא מהדלת האחורית'),
        (DIV + POST_O / 2 + 300, W - PDEP + 100, L - POST_O, W - POST_O, C['zone_g'], 'גז וגנרטור', 'פתחי אוורור נמוכים'),
        (POST_O, 500, DIV - 50, W - PDEP - 50, C['zone_s'], 'ארגזים', 'חשמל, ברזנטים, שירותים'),
    ]
    for x0, y0, x1, y1, col, t, sub in zones:
        sh.rect(x0, y0, x1, y1, col, '#fff', 3)
        sh.text((x0 + x1) / 2, (y0 + y1) / 2 - 10, t, 13, C['frame'], 700)
        sh.text((x0 + x1) / 2, (y0 + y1) / 2 + 70, sub, 11, C['mut'])
    sh.rect(POST_O, POST_O, SHELF_END, POST_O + 450, 'none', C['mut'], 1, '6 4')
    sh.text(POST_O + 30, POST_O + 450 + 60, f'מדף עליון ב-{SHELF_H:,.0f}, עד השולחנות', 10, C['mut'], anchor='start')
    # קירות
    sh.line(0, 0, L, 0, C['frame'], 4); sh.line(0, 0, 0, W, C['frame'], 4)
    sh.line(DIV - POST_O / 2, W, L, W, C['frame'], 4)
    # כנפי המזווה
    a = math.radians(LEFT_ANG)
    hx, hy = POST_O, W
    ex, ey = hx + LEAF * math.cos(a), hy + LEAF * math.sin(a)
    sh.line(hx, hy, ex, ey, C['door'], 3)
    sh.text(ex - 40, ey + 60, f'כנף שמאל {LEFT_ANG:.0f}°', 11, C['door'])
    hx2 = DIV - POST_O / 2
    sh.line(hx2, W, hx2, W + LEAF, C['door'], 3)
    sh.text(hx2 - 40, W + LEAF + 60, f'כנף ימין {RIGHT_ANG:.0f}°', 11, C['door'])
    # שולחנות ר
    tl0 = DIV + POST_O / 2 + (FIXED - TL_L) / 2
    sh.rect(tl0, W, tl0 + TL_L, W + TL_D, C['table'], C['jack'], 1.2)
    sh.text(tl0 + TL_L / 2, W + TL_D / 2 + 20, f'שולחן ארוך {TL_L:,.0f}×{TL_D:,.0f}', 11, C['frame'])
    sh.rect(hx2 + 30, W + 470, hx2 + 30 + TS_D, W + 470 + TS_L, C['table'], C['jack'], 1.2)
    sh.text(hx2 + 30 + TS_D / 2, W + 470 + TS_L / 2, f'שולחן קצר {TS_L:,.0f}×{TS_D:,.0f}', 11, C['frame'], rot=-90)
    # דלת אחורית
    r = math.radians(REAR_ANG)
    rx, ry = L + (W - 2 * POST_O) * math.sin(r), POST_O + (W - 2 * POST_O) * math.cos(r)
    sh.line(L, POST_O, rx, ry, C['door'], 3)
    sh.text((L + rx) / 2 + 80, (POST_O + ry) / 2, f'דלת אחורית {REAR_ANG:.0f}°', 11, C['door'], anchor='start')
    # ג׳קים
    for cx, cy in ((0, 0), (L, 0), (0, W), (L, W)):
        sx = -1 if cx == 0 else 1; sy = -1 if cy == 0 else 1
        jx, jy = cx + sx * JO, cy + sy * JO
        sh.line(cx, cy, jx, jy, C['jack'], 2.5)
        sh.rect(jx - JACK / 2, jy - JACK / 2, jx + JACK / 2, jy + JACK / 2, C['jack'])
    sh.text(L / 2, -60, 'דופן ימין', 12, C['mut'])
    sh.text(-150, W / 2, 'חזית ←', 12, C['mut'], rot=-90)
    sh.dim(0, W, DIV, W, f'עמוד חוצץ ב-{DIV:,.0f}', (LEAF + 120) * sh.s, True, C['mut'])
    return sh

# ------------------------------------------------------------------ 7. מבט איזומטרי
def iso():
    c, s = math.cos(math.radians(30)), math.sin(math.radians(30))
    sh = Sheet('מבט איזומטרי: השלד על הרגליים, הדלתות והשולחנות פתוחים', 0.16)
    def P(x, y, z):
        # הצופה מאחור משמאל: הפינה הקרובה היא האחורית-שמאלית, ורואים את דופן הדלתות ואת הדלת האחורית
        return ((x - y) * c, -((x + y) * s) + z)
    segs = []
    def m(a, b, col, w):
        segs.append((a, b, col, w))
    for a, b in [((0, 0, 0), (L, 0, 0)), ((L, 0, 0), (L, W, 0)), ((L, W, 0), (0, W, 0)), ((0, W, 0), (0, 0, 0))]:
        m(a, b, C['base'], BASE)
    for x in range(JOIST_STEP, int(L), JOIST_STEP):
        m((x, 0, 0), (x, W, 0), '#4d84b8', 60)
    for x, y in ((0, 0), (L, 0), (L, W), (0, W)):
        m((x, y, 0), (x, y, H), C['frame'], POST_O)
    for x in (1100, 2200):
        m((x, 0, 0), (x, 0, H), C['frame'], POST)
    m((0, W / 2, 0), (0, W / 2, H), C['frame'], POST)
    m((DIV, W, 0), (DIV, W, H), C['frame'], POST_O)
    for a, b in [((0, 0, H), (L, 0, H)), ((0, W, H), (L, W, H)), ((0, 0, H), (0, W, H)), ((L, 0, H), (L, W, H))]:
        m(a, b, C['frame'], HEADER if a[1] == W and b[1] == W or a[0] == L == b[0] else TOP)
    for x in range(JOIST_STEP, int(L), JOIST_STEP):
        m((x, 0, H), (x, W, H), C['frame'], 30)
    for a, b in [((0, 0), (1100, H)), ((L, 0), (2200, H))]:
        m((a[0], 0, a[1]), (b[0], 0, b[1]), C['diag'], POST)
    m((0, 0, 0), (0, W / 2, H), C['diag'], POST); m((0, W, 0), (0, W / 2, H), C['diag'], POST)
    m((L, W, 0), (DIV, W, H), C['diag'], POST)
    for x0, x1 in ((0, 1100), (1100, 2200), (2200, L)):
        m((x0, 0, H), (x1, W, H), '#b07a1a', 30); m((x0, W, H), (x1, 0, H), '#b07a1a', 30)
    for cx, cy in ((0, 0), (L, 0), (0, W), (L, W)):
        sx = -1 if cx == 0 else 1; sy = -1 if cy == 0 else 1
        jx, jy = cx + sx * JO, cy + sy * JO
        m((cx, cy, 250), (jx, jy, 250), C['jack'], 40)
        m((jx, jy, GROUND_ON_LEGS), (jx, jy, 450), C['jack'], JACK)
    segs.sort(key=lambda t: t[0][0] + t[1][0] + t[0][1] + t[1][1])
    # קרקע
    g = [P(-400, -400, GROUND_ON_LEGS), P(L + 400, -400, GROUND_ON_LEGS), P(L + 400, W + 400, GROUND_ON_LEGS), P(-400, W + 400, GROUND_ON_LEGS)]
    sh.v_down = False
    def poly(pts3, fill, stroke, op=1, dash=None):
        sh.poly([P(*q) for q in pts3], fill, stroke, 1, dash, op)
    poly([(-400, -400, GROUND_ON_LEGS), (L + 400, -400, GROUND_ON_LEGS), (L + 400, W + 400, GROUND_ON_LEGS), (-400, W + 400, GROUND_ON_LEGS)], '#eef1f5', 'none')
    for a, b, col, w in segs:
        pa, pb = P(*a), P(*b)
        sh.line(pa[0], pa[1], pb[0], pb[1], col, max(w * sh.s * 0.9, 1.4), cap='round')
    # דלתות ושולחנות
    def leaf(hx, sgn, ang, width, z0, z1):
        a = math.radians(ang)
        ex, ey = hx + sgn * width * math.cos(a), W + width * math.sin(a)
        poly([(hx, W, z0), (ex, ey, z0), (ex, ey, z1), (hx, W, z1)], C['doorfill'], C['door'])
    leaf(POST_O, 1, LEFT_ANG, LEAF, BASE, H - HEADER)
    leaf(DIV - POST_O / 2, -1, RIGHT_ANG, LEAF, BASE, H - HEADER)
    r = math.radians(REAR_ANG)
    rx, ry = L + (W - 2 * POST_O) * math.sin(r), POST_O + (W - 2 * POST_O) * math.cos(r)
    poly([(L, POST_O, BASE), (rx, ry, BASE), (rx, ry, H - HEADER), (L, POST_O, H - HEADER)], C['doorfill'], C['door'])
    tl0 = DIV + POST_O / 2 + (FIXED - TL_L) / 2
    poly([(tl0, W, TH), (tl0 + TL_L, W, TH), (tl0 + TL_L, W + TL_D, TH), (tl0, W + TL_D, TH)], C['table'], C['jack'])
    hx2 = DIV - POST_O / 2
    poly([(hx2 + 30, W + 470, TH), (hx2 + 30 + TS_D, W + 470, TH), (hx2 + 30 + TS_D, W + 470 + TS_L, TH), (hx2 + 30, W + 470 + TS_L, TH)], C['table'], C['jack'])
    lab = lambda x, y, z, t, col=None: sh.text(*P(x, y, z), t, 12, col)
    lab(DIV / 2, W + 900, H - 200, 'כנפי המזווה', C['door'])
    lab(tl0 + TL_L / 2, W + 600, TH - 150, 'שולחנות בצורת ר', C['jack'])
    lab(L + 900, POST_O - 500, H - 300, 'דלת אחורית', C['door'])
    lab(L / 2, -150, H + 200, 'דופן ימין: אלכסונים', C['mut'])
    lab(1650, W / 2, H + 120, 'X בגג', '#b07a1a')
    return sh

# ------------------------------------------------------------------ 8. פרט ג׳ק ותושבת פינה
def jack_detail():
    sh = Sheet('פרט: ג׳ק על תושבת פינה ב-45° (מבט מלמעלה ומבט צד)', 0.6)
    # מבט מלמעלה
    ox, oy = 0, 0
    sh.v_down = True
    sh.rect(ox, oy, ox + 400, oy + 50, C['base']); sh.rect(ox, oy, ox + 50, oy + 400, C['base'])
    sh.rect(ox, oy, ox + 50, oy + 50, C['frame'])
    jx, jy = ox - JO, oy - JO
    sh.poly([(ox, oy), (ox + 120 * 0.7, oy), (jx + 33, jy), (jx, jy)], '#9aa3ad', C['frame'], 0.8)
    sh.rect(jx - JACK / 2, jy - JACK / 2, jx + JACK / 2, jy + JACK / 2, C['jack'])
    sh.line(jx, jy, jx - 160, jy - 160, C['frame'], 2)
    sh.dim(jx, oy + 450, ox, oy + 450, f'{JO:.0f}', 18, True)
    sh.dim(ox + 450, jy, ox + 450, oy, f'{JO:.0f}', 18, False)
    sh.text(ox + 220, oy + 90, 'A', 12, C['base'], 700)
    sh.text(ox + 90, oy + 250, 'B', 12, C['base'], 700)
    sh.text(jx - 40, jy - 200, 'ידית', 11, C['mut'])
    sh.text(ox + 230, oy - 180, 'מבט מלמעלה', 13, C['frame'], 700)
    sh.text(ox + 230, oy + 560, 'פלטת רשת 8 מ״מ ו-2 מדפים 150×150, מרותכים לפינה', 11, C['mut'])
    # מבט צד (מוסט ימינה), v למעלה
    bx = 900
    sh.v_down = False
    sh.rect(bx, BASE, bx + 450, 0, C['base'])
    sh.rect(bx, 600, bx + 50, BASE, C['frame'])
    sh.rect(bx - 141, 450, bx, 0, '#9aa3ad')
    u = bx - 141
    sh.rect(u - JACK / 2, 450, u + JACK / 2, -50, C['jack'], op=0.85)
    sh.rect(u - 45, 530, u + 45, 450, C['jack'], op=0.85)
    sh.rect(u - 28, -50, u + 28, -130, C['jack'], op=0.7)
    sh.rect(u - 25, -130, u + 25, -560, C['jack'], op=0.5)
    sh.rect(u - 75, -560, u + 75, -570, C['jack'])
    for k in range(5):
        sh.circle(u, -200 - k * 70, 8, C['frame'])
    sh.dim(bx + 520, 0, bx + 520, 450, '450', 20, False)
    sh.text(bx + 120, 650, 'מבט צד', 13, C['frame'], 700)
    sh.text(u + 90, -300, 'רגל נשלפת + פין', 11, C['jack'], anchor='start')
    sh.text(u - 60, 300, 'ג׳ק מרובע לריתוך', 11, C['jack'], anchor='end')
    sh.text((u + bx) / 2, 470, 'תושבת', 11, C['mut'])
    return sh

# ------------------------------------------------------------------ ריצה
SHEETS = {
    'iso': iso, 'left-side': left_side, 'right-side': right_side, 'front-end': front_end,
    'rear-end': rear_end, 'base-plan': base_plan, 'layout': layout, 'jack-detail': jack_detail,
}

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in SHEETS.items():
        (OUT / f'{name}.svg').write_text(fn().svg(), encoding='utf-8')
        print('wrote', (OUT / f'{name}.svg').relative_to(ROOT))
