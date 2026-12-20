// קורא מ-docs/design.md את הנתונים שמהם נבנית ההדמיה. משמש את האתר ואת tools/publish.sh.
// 1. טבלת נתוני ההדמיה: שורות שמתחילות במפתח בתוך קוד, והערך בעמודה האחרונה.
// 2. רשימת החיתוך (פרק 5.2): פרופיל וכמות לכל סימון.
{
// מפתח: [מינימום, מקסימום]. מידות במ״מ, זוויות במעלות, השאר כמויות.
const KEYS = {
  'box.length': [1000, 8000], 'box.width': [800, 3000], 'box.height': [600, 3000],
  'pantry.divider': [600, 7000], 'pantry.depth': [200, 1500], 'pantry.shelves': [1, 8],
  'pantry.left_angle': [0, 180], 'pantry.right_angle': [0, 180],
  'table_long.length': [200, 3000], 'table_long.depth': [200, 1200],
  'table_short.length': [200, 2000], 'table_short.depth': [200, 1200], 'tables.hinge_height': [150, 1200],
  'rear.angle': [0, 270],
  'jack.offset': [40, 600], 'jack.lift': [50, 600],
  'trailer.deck_length': [1000, 8000], 'trailer.deck_width': [800, 2600], 'trailer.total_width': [1000, 3000],
  'trailer.deck_height': [350, 1200], 'trailer.axles': [1, 3],
  'top_shelf.height': [300, 2500],
  'tank.length': [200, 2500], 'tank.width': [200, 2000], 'tank.height': [200, 2000],
  'folding_tables.count': [0, 20], 'folding_tables.size': [400, 2500], 'folding_tables.stack': [20, 1500]
};
const PLAIN = new Set(['pantry.shelves', 'pantry.left_angle', 'pantry.right_angle', 'rear.angle', 'trailer.axles', 'folding_tables.count']);
const WHOLE = new Set(['pantry.shelves', 'trailer.axles', 'folding_tables.count']);
// סימון ברשימת החיתוך: הכמות שההדמיה יודעת לצייר, או 0 אם היא מפזרת כל כמות במרווחים שווים
const MARKS = { A: 2, B: 2, C: 0, D: 3, D2: 1, Dd: 1, E: 0, F: 0, G: 1, Gd: 1, H: 1, Hr: 1, R: 0, K: 2, M: 2, Kf: 1, T: 1, Gi: 1, Gf: 1, Gk: 1, X: 0 };
const OTHER = new Set(['S', 'N', 'P', 'U']);   // תומכות, תושבות, פלטות וגאסטים: מצוירים בגודל קבוע

const num = s => { const t = s.replace(/[*~,\s]/g, ''); return /^\d+(\.\d+)?$/.test(t) ? +t : NaN; };

globalThis.readSpec = md => {
  const errors = [], notes = [], v = {}, marks = {}, mm = {};
  for (const line of md.split(/\r?\n/)) {
    if (!line.startsWith('|')) continue;
    const c = line.split('|').slice(1, -1).map(s => s.trim());
    const key = (c[0] || '').match(/^`([a-z_]+\.[a-z_]+)`$/);
    if (key) {
      const k = key[1], n = num(c[c.length - 1]), r = KEYS[k];
      if (!r) notes.push('המפתח ' + k + ' לא מוכר להדמיה. צריך לעדכן את הקוד');
      else if (k in mm) errors.push('המפתח ' + k + ' מופיע פעמיים');
      else if (!(n >= r[0] && n <= r[1]) || (WHOLE.has(k) && n % 1)) { errors.push('ערך לא תקין ב-' + k + ': ' + c[c.length - 1]); mm[k] = NaN; }
      else { mm[k] = n; v[k] = PLAIN.has(k) ? n : n / 1000; }
    } else if (c.length === 6 && /^[A-Z][a-z0-9]?$/.test(c[0])) {
      const m = c[0], p = c[2].match(/(\d+)×(\d+)/), n = num(c[4]);
      if (OTHER.has(m)) continue;
      if (!(m in MARKS)) { notes.push('חלק ' + m + ' ברשימת החיתוך לא מוכר להדמיה. צריך לעדכן את הקוד'); continue; }
      if (!p || !(n > 0)) { errors.push('שורה לא תקינה ברשימת החיתוך: ' + m); continue; }
      if (MARKS[m] && n !== MARKS[m]) notes.push('הכמות של חלק ' + m + ' השתנתה ל-' + n + ', וההדמיה מציירת ' + MARKS[m] + '. צריך לעדכן את הקוד');
      marks[m] = { a: p[1] / 1000, b: p[2] / 1000, n, len: num(c[3]) };
    }
  }
  if (!Object.keys(mm).length) errors.push('ב-design.md אין טבלה של נתוני ההדמיה');
  else for (const k in KEYS) if (!(k in mm)) errors.push('חסר המפתח ' + k);
  for (const m in MARKS) if (!marks[m] && !errors.some(e => e.endsWith(': ' + m))) errors.push('חלק ' + m + ' חסר ברשימת החיתוך');
  if (!errors.length) {
    if (mm['pantry.divider'] > mm['box.length'] - 300) errors.push('pantry.divider חייב להיות קטן מאורך הקופסה ב-300 מ״מ לפחות');
    if (mm['trailer.total_width'] < mm['trailer.deck_width']) errors.push('trailer.total_width קטן מ-trailer.deck_width');
    if (marks.A.len !== mm['box.length']) notes.push('אורך חלק A ברשימת החיתוך (' + marks.A.len + ') שונה מ-box.length (' + mm['box.length'] + ')');
    const post = mm['box.height'] - 1000 * (marks.A.a + marks.G.a);
    if (Math.abs(marks.D.len - post) > 1) notes.push('אורך חלק D ברשימת החיתוך (' + marks.D.len + ') לא מתאים ל-box.height. הצפוי: ' + post);
  }
  return { v, marks, mm, errors, notes };
};
}
