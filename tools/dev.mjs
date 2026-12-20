// שרת מקומי לתצוגה לפני פרסום:  npm run dev   (בלי לפתוח דפדפן: npm run dev -- --no-open)
// מרענן את הדפדפן כשמשהו ב-docs/ או ב-site/ משתנה. נגיש רק מהמחשב הזה, ולא מפרסם כלום.
import { createServer } from 'node:http';
import { readFile, stat } from 'node:fs/promises';
import { watch } from 'node:fs';
import { spawn, spawnSync } from 'node:child_process';
import { extname, join, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = fileURLToPath(new URL('..', import.meta.url));
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.md': 'text/markdown', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml' };
const clients = new Set();

// מוזרק רק כאן, לא לאתר עצמו: רענון אוטומטי ושמירה על מקום הגלילה
const RELOAD = `<script>{
const k='dev-scroll', y=sessionStorage.getItem(k); sessionStorage.removeItem(k);
if(y!==null){const t=setInterval(()=>{if(document.querySelector('#md h2, #modelInfo:not([hidden])')){clearInterval(t);setTimeout(()=>scrollTo(0,+y),50)}},50);setTimeout(()=>clearInterval(t),5000)}
new EventSource('/__dev').onmessage=()=>{sessionStorage.setItem(k,scrollY);location.reload()};
}</script>`;

const server = createServer(async (req, res) => {
  const send = (code, type, body) => { res.writeHead(code, { 'Content-Type': type + '; charset=utf-8', 'Cache-Control': 'no-store' }); res.end(body); };
  try {
    const path = decodeURIComponent(new URL(req.url, 'http://localhost').pathname);
    if (path === '/__dev') {
      res.writeHead(200, { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-store' }); res.write(':\n\n');
      clients.add(res); req.on('close', () => clients.delete(res)); return;
    }
    let file = join(ROOT, path);
    if (!file.startsWith(ROOT) || file.slice(ROOT.length).split(sep).some(p => p.startsWith('.'))) return send(404, 'text/plain', 'Not found');
    if ((await stat(file)).isDirectory()) {
      if (!path.endsWith('/')) { res.writeHead(302, { Location: encodeURI(path) + '/' }); return res.end(); }
      file = join(file, 'index.html');
    }
    const body = await readFile(file), type = TYPES[extname(file)] || 'application/octet-stream';
    send(200, type, type === 'text/html' ? body.toString().replace('</body>', () => RELOAD + '</body>') : body);
  } catch { send(404, 'text/plain', 'Not found'); }
});

const check = () => process.stdout.write(spawnSync(process.execPath, [join(ROOT, 'tools/check_model.mjs')], { encoding: 'utf8' }).stdout);
let timer, model = false;
for (const dir of ['docs', 'site']) watch(join(ROOT, dir), { recursive: true }, (_, name) => {
  if (!name || name.split(sep).some(p => p.startsWith('.'))) return;
  model ||= name === 'design.md' || name === 'spec.js';
  clearTimeout(timer);
  timer = setTimeout(() => {
    console.log(new Date().toLocaleTimeString('he-IL') + ' השתנה ' + dir + '/' + name);
    if (model) { model = false; check(); }
    for (const c of clients) c.write('data: 1\n\n');
  }, 150);
});

let port = 8000;
server.on('error', e => { if (e.code === 'EADDRINUSE' && port < 8020) server.listen(++port, '127.0.0.1'); else throw e; });
server.on('listening', () => {
  const url = 'http://localhost:' + port + '/site/';
  console.log('האתר המקומי: ' + url + '\nעצירה: Ctrl+C'); check();
  if (process.platform === 'darwin' && !process.argv.includes('--no-open')) spawn('open', [url], { stdio: 'ignore' });
});
server.listen(port, '127.0.0.1');
