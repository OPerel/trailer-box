// בודק שההדמיה יכולה להיבנות מ-docs/design.md:  node tools/check_model.mjs [קובץ]
import { readFileSync } from 'node:fs';
import '../site/spec.js';
const { errors, notes } = readSpec(readFileSync(process.argv[2] ?? new URL('../docs/design.md', import.meta.url), 'utf8'));
for (const n of notes) console.log('שימו לב: ' + n);
for (const e of errors) console.log('שגיאה: ' + e);
if (!errors.length) console.log('נתוני ההדמיה תקינים.');
process.exit(errors.length ? 1 : 0);
