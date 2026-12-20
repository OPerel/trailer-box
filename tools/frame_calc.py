#!/usr/bin/env python3
"""
חישוב שלד הקופסה (כולו מפלדה): רשימת חלקים, משקלים, הערכת מחיר ובדיקות חוזק.

הרצה מתיקיית הפרויקט:
    python3 tools/frame_calc.py

מדפיס טבלאות Markdown שמעדכנים בהן את docs/design.md.
כל המידות במ״מ, משקלים בק״ג, מחירים בש״ח כולל מע״מ. משנים מספרים בפרק „הנחות״ ומריצים שוב.
"""
import math
import sys
from pathlib import Path

# ----------------------------------------------------------------- הנחות
L, W, H = 3300, 2200, 1550          # מידות חיצוניות של הקופסה
BASE_H = 100                        # גובה קורות הבסיס
POST = H - BASE_H - 40              # אורך עמוד (בין הבסיס למסגרת העליונה)
INNER_W = W - 2 * 50                # אורך קורת רוחב בין קורות האורך

TRAILER_GVW = 1500                  # משקל כולל מותר ברישיון
TRAILER_TARE = 500                  # מסה עצמית של העגלה
GEAR = 420                          # ציוד (מסמך האפיון, פרק 4), בלי מים
TARGET_BOX = 450                    # יעד לקופסה ריקה

STEEL = 7.85                        # ק״ג/דמ״ק
ALU = 2.70
FY_STEEL = 235                      # MPa, S235
E_STEEL = 210000                    # MPa
G = 9.81

# ----------------------------------------------------------------- פרופילים
def hollow(h, b, t):
    """שטח חתך (מ״מ²) של צינור מלבני h×b×t."""
    return h * b - (h - 2 * t) * (b - 2 * t)

def flat(b, t):
    return b * t

def kg_per_m(area_mm2, rho):
    return area_mm2 * rho / 1000

def section(h, b, t):
    """מומנט התמד וחתך מודולוס לכפיפה סביב הציר החזק (h אנכי)."""
    I = (b * h ** 3 - (b - 2 * t) * (h - 2 * t) ** 3) / 12
    return I, I / (h / 2)

P = {  # שם: שטח חתך
    'RHS 100×50×3': hollow(100, 50, 3),
    'RHS 80×40×3': hollow(80, 40, 3),
    'RHS 60×40×2': hollow(60, 40, 2),
    'SHS 50×50×3': hollow(50, 50, 3),
    'SHS 40×40×3': hollow(40, 40, 3),
    'SHS 40×40×2': hollow(40, 40, 2),
    'SHS 30×30×2': hollow(30, 30, 2),
    'פס 30×4': flat(30, 4),
    'פס 40×5': flat(40, 5),
}

diag = lambda a, b: round(math.hypot(a, b) / 10) * 10

# ----------------------------------------------------------------- רשימת חלקים
# (סימון, חלק, פרופיל, אורך, כמות, קבוצה)  קבוצה: base = תמיד פלדה, upper = פלדה או אלומיניום
MEMBERS = [
    ('A',  'קורת בסיס אורכית',                 'RHS 100×50×3', L,       2, 'base'),
    ('B',  'קורת בסיס קצה',                    'RHS 100×50×3', INNER_W, 2, 'base'),
    ('C',  'קורת רצפה, כל ~550',               'RHS 60×40×2',  INNER_W, 5, 'base'),
    ('D',  'עמוד פינה פתוחה (צירים)',          'SHS 50×50×3',  POST,    3, 'upper'),
    ('D2', 'עמוד פינה קדמית-ימנית',            'SHS 40×40×2',  POST,    1, 'upper'),
    ('Dd', 'עמוד חוצץ, דופן שמאל',            'SHS 50×50×3',  POST,    1, 'upper'),
    ('E',  'עמוד ביניים, דופן ימין',           'SHS 40×40×2',  POST,    2, 'upper'),
    ('F',  'עמוד ביניים, קצה קדמי',            'SHS 40×40×2',  POST,    1, 'upper'),
    ('G',  'מסגרת עליונה, דופן ימין',          'SHS 40×40×2',  L,       1, 'upper'),
    ('Gd', 'משקוף, דופן שמאל',                 'RHS 80×40×3',  L,       1, 'upper'),
    ('H',  'מסגרת עליונה, קצה קדמי',           'SHS 40×40×2',  INNER_W, 1, 'upper'),
    ('Hr', 'משקוף דלת אחורית',                 'RHS 80×40×3',  INNER_W, 1, 'upper'),
    ('R',  'קשת גג, כל ~550',                  'SHS 30×30×2',  INNER_W, 5, 'upper'),
    ('K',  'אלכסון דופן ימין',                 'SHS 40×40×2',  diag(1050, POST), 2, 'upper'),
    ('M',  'אלכסון קצה קדמי',                  'SHS 40×40×2',  diag(1050, POST), 2, 'upper'),
    ('Kf', 'אלכסון בדופן הקבועה',              'SHS 40×40×2',  diag(1025, POST), 1, 'upper'),
    ('T',  'קורת גיבוי לצירי השולחן',          'SHS 40×40×2',  1025,    1, 'upper'),
    ('Gi', 'חגורת אמצע לחיפוי, דופן ימין',     'SHS 30×30×2',  L,       1, 'upper'),
    ('Gf', 'חגורת אמצע לחיפוי, קצה קדמי',      'SHS 30×30×2',  INNER_W, 1, 'upper'),
    ('Gk', 'חגורת אמצע לחיפוי, דופן קבועה',    'SHS 30×30×2',  1025,    1, 'upper'),
    ('X',  'X בגג (3 שדות)',                   'פס 30×4',      diag(1100, INNER_W), 6, 'upper'),
    ('S',  'תומכת רגל נשלפת',                  'SHS 40×40×2',  1000,    4, 'steel'),
]
# פלטות פלדה: (סימון, חלק, ק״ג ליחידה, כמות)
PLATES = [
    ('N', 'תושבת ג׳ק בפינה: רשת 120×400 + 2 מדפים 150×150, פח 8', (0.12 * 0.40 + 2 * 0.15 * 0.15) * 8 * STEEL, 4),
    ('P', 'פלטת הרמה 150×150×8 מתחת לפינה', 0.15 * 0.15 * 8 * STEEL, 4),
    ('U', 'גאסט משולש 150×150×6 בפינות פתוחות', 0.5 * 0.15 * 0.15 * 6 * STEEL, 12),
]
# שאר הקופסה (לא שלד)
SKIN_AREA = 2 * (L * H) / 1e6 + 2 * (W * H) / 1e6 + (L * W) / 1e6   # מ״ר, כולל הדלתות
OTHER = [
    ('4 ג׳קים עם רגל נשלפת (הערכה)', 50),
    ('רצפה: דיקט 12 מ״מ, ~8 ק״ג/מ״ר', L * W / 1e6 * 8),
    (f'חיפוי אלומיניום 1.5 מ״מ, ~{SKIN_AREA:.0f} מ״ר כולל הדלתות', SKIN_AREA * 1.5 * ALU),
    ('מסגרות דלתות: פלדה 30×30×2 (2 כנפי מזווה + אחורית)', (2 * 6.5 + 9.4) * kg_per_m(hollow(30, 30, 2), STEEL)),
    ('צירים, מנעולים ואטמים', 12),
    ('מדפי מזווה (דיקט 12)', 30),
    ('2 שולחנות מתקפלים וזרועות', 12),
    ('נקודות קשירה ומסילות', 5),
]

# ----------------------------------------------------------------- חישוב
def member_weight(profile, length, qty, rho):
    return kg_per_m(P[profile], rho) * length / 1000 * qty

def frame(upper_rho=STEEL):
    rows, tot = [], {'base': 0, 'upper': 0, 'steel': 0, 'plates': 0}
    for code, name, prof, length, qty, grp in MEMBERS:
        rho = upper_rho if grp == 'upper' else STEEL
        w = member_weight(prof, length, qty, rho)
        tot[grp] += w
        mat = 'אלומיניום' if rho == ALU else 'פלדה'
        rows.append((code, name, prof, mat, length, qty, w))
    for code, name, unit, qty in PLATES:
        w = unit * qty
        tot['plates'] += w
        rows.append((code, name, '—', 'פלדה', '—', qty, w))
    return rows, tot

def box_total(frame_kg):
    return frame_kg + sum(v for _, v in OTHER)

def checks(box_kg):
    """בדיקות חוזק לבסיס הפלדה, הקופסה מלאה ציוד ועומדת על 4 רגליים."""
    on_legs = box_kg + GEAR
    side = 0.55 * on_legs                 # צד אחד נושא עד 55% (המזווה כבד יותר)
    out = []
    I, Wm = section(100, 50, 3)
    w = side * G / L
    M = w * L ** 2 / 8
    s = M / Wm
    d = 5 * w * L ** 4 / (384 * E_STEEL * I)
    out.append(('קורה A, RHS 100×50×3, לבד בלי עזרת הדופן', f'{side:.0f} ק״ג על 3.3 מ׳ בין הרגליים',
                f'{s:.0f} MPa, שקיעה ~{d:.0f} מ״מ', f'מקדם ביטחון {FY_STEEL / s:.1f}'))
    I2, W2 = section(60, 40, 2)
    Pp = 120 * G
    s2 = Pp * INNER_W / 4 / W2
    out.append(('קורת רצפה C, RHS 60×40×2', '120 ק״ג מרוכזים באמצע, מפתח 2.1 מ׳',
                f'{s2:.0f} MPa', f'מקדם ביטחון {FY_STEEL / s2:.1f}'))
    leg = 1.3 * on_legs / 4
    out.append(('ג׳ק בפינה', 'רבע מהעומס × 1.3 לחוסר איזון',
                f'~{leg:.0f} ק״ג', f'פחות משליש מכושר של 1,000 ק״ג'))
    Wn = 8 * 400 ** 2 / 6
    sn = leg * G * 141 / Wn
    out.append(('תושבת ג׳ק N', 'כפיפה מהיסט של 141 מ״מ (100 × √2)',
                f'{sn:.1f} MPa בפלטה', 'זניח. הריתוך הוא החולייה הקובעת'))
    return on_legs, out

# ----------------------------------------------------------------- פלט
def md_table(head, rows):
    out = ['| ' + ' | '.join(head) + ' |', '|' + '---:|' * len(head)]
    out += ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows]
    return '\n'.join(out)

def fmt(v):
    return f'{v:,.0f}' if isinstance(v, (int, float)) else v

# ----------------------------------------------------------------- מחירים (ש״ח כולל מע״מ, טווח נמוך-גבוה)
# מקורות והנחות: ראו docs/design.md, פרק „הערכת מחיר״.
STEEL_PER_KG = (4, 8)                 # פרופילי פלדה בקנייה קטנה
SHEETS_ALU = 8                        # לוחות 1,250×2,500 ×1.5 מ״מ (~24 מ״ר)
PRICES = [
    ('פלדה לשלד ולמסגרות הדלתות (~{kg:.0f} ק״ג, כולל ~10% פחת)', None),     # מחושב
    ('4 ג׳קים מרובעים לריתוך עם רגל נשלפת (יבוא)', (2000, 2800)),
    (f'חיפוי: {SHEETS_ALU} לוחות אלומיניום 1.5 מ״מ', (3200, 4800)),
    ('רצפה: 3 לוחות דיקט 12 מ״מ', (450, 900)),
    ('מדפי מזווה: 2 לוחות דיקט 12 מ״מ', (300, 600)),
    ('2 משטחי שולחן + 4 זרועות מתקפלות', (400, 800)),
    ('צירים (12), מנעולי מוט (3), מעצור, ווים', (1000, 1900)),
    ('אטמי EPDM, מסמרות, דבק מבני', (750, 1500)),
    ('צבע יסוד וצבע עליון', (500, 1000)),
    ('עבודת מסגר: ייצור, ריתוך והרכבה', (6000, 12000)),
]

def costs(frame_kg):
    rows, lo, hi = [], 0, 0
    for name, rng in PRICES:
        if rng is None:
            kg = frame_kg * 1.1
            rng = (kg * STEEL_PER_KG[0], kg * STEEL_PER_KG[1])
            name = name.format(kg=kg)
        lo += rng[0]; hi += rng[1]
        rows.append((name, f'{rng[0]:,.0f}–{rng[1]:,.0f}'))
    rows.append(('**סה״כ**', f'**{lo:,.0f}–{hi:,.0f}**'))
    return rows, lo, hi

def build():
    rows, tot = frame(STEEL)
    fk = sum(tot.values())
    bk = box_total(fk)
    on_legs, chk = checks(bk)
    total = TRAILER_TARE + GEAR + bk
    doors_kg = (2 * 6.5 + 9.4) * kg_per_m(hollow(30, 30, 2), STEEL)
    cost_rows, lo, hi = costs(fk + doors_kg)
    out = {}
    out['cut'] = md_table(['סימון', 'חלק', 'פרופיל', 'אורך (מ״מ)', 'כמות', 'ק״ג'],
                          [(c, n, pr, fmt(l), q, f'{w:.1f}') for c, n, pr, m, l, q, w in rows])
    out['frame_kg'] = fk
    out['frame_split'] = tot
    out['other'] = md_table(['רכיב', 'ק״ג'], [(n, f'{v:.0f}') for n, v in OTHER] +
                            [('שלד (רשימת החלקים)', f'{fk:.0f}'), ('**קופסה ריקה**', f'**{bk:.0f}**')])
    out['box_kg'] = bk
    out['budget'] = md_table(['רכיב', 'ק״ג'], [
        ('משקל כולל מותר', f'{TRAILER_GVW:,}'), ('עגלה', f'{TRAILER_TARE}'), ('ציוד', f'{GEAR}'),
        ('קופסה ריקה', f'{bk:.0f}'), ('**סה״כ**', f'**{total:,.0f}**'), ('מרווח', f'{TRAILER_GVW - total:+.0f}')])
    out['checks'] = md_table(['רכיב', 'מצב', 'תוצאה', 'מסקנה'], chk)
    out['on_legs'] = on_legs
    out['costs'] = md_table(['פריט', 'ש״ח (כולל מע״מ)'], cost_rows)
    out['cost_range'] = (lo, hi)
    return out

if __name__ == '__main__':
    o = build()
    print(f"# שלד: {o['frame_kg']:.0f} ק״ג · קופסה ריקה: {o['box_kg']:.0f} ק״ג · עלות: {o['cost_range'][0]:,.0f}–{o['cost_range'][1]:,.0f} ש״ח\n")
    for k in ('cut', 'other', 'budget', 'checks', 'costs'):
        print(f'## {k}\n\n{o[k]}\n')
