// Smiley.Wires: let him see his own rooms.
// Serves site/ locally, screenshots the pages he changed last shift (plus one
// older room to revisit), and records browser errors. Output goes to vision/
// (never committed). Run: node brain/look.js
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..');
const SITE = path.join(ROOT, 'site');
const OUT = path.join(ROOT, 'vision');
const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.json': 'application/json',
  '.svg': 'image/svg+xml', '.webp': 'image/webp', '.png': 'image/png', '.md': 'text/plain', '.txt': 'text/plain' };

const THUMBS = path.join(SITE, 'data', 'thumbs');
const isArt = p => /^rooms\/art-[^/]+\.html$/.test(p) && !p.includes('gallery');

function pickPages() {
  // The brain can ask for specific pages (look-and-fix inside a shift).
  if (process.env.SMILEY_LOOK_PAGES) {
    return process.env.SMILEY_LOOK_PAGES.split(',').map(s => s.trim().replace(/^site\//, ''))
      .filter(p => p && fs.existsSync(path.join(SITE, p))).slice(0, 4);
  }
  let history = [];
  try { history = JSON.parse(fs.readFileSync(path.join(ROOT, 'memory/history.json'), 'utf8')); } catch {}
  const last = history.length ? history[history.length - 1] : { builds: [] };
  const pages = (last.builds || []).filter(f => f.endsWith('.html')).map(f => f.replace(/^site\//, ''));
  const rooms = fs.existsSync(path.join(SITE, 'rooms'))
    ? fs.readdirSync(path.join(SITE, 'rooms')).filter(f => f.endsWith('.html')).map(f => 'rooms/' + f) : [];
  const others = rooms.filter(r => !pages.includes(r));
  if (others.length) pages.push(others[(history.length * 7) % others.length]); // revisit an older room
  if (!pages.length) pages.push('index.html');
  return [...new Set(pages)].filter(p => fs.existsSync(path.join(SITE, p))).slice(0, 4);
}

function serve() {
  return new Promise(resolve => {
    const server = http.createServer((req, res) => {
      const rel = decodeURIComponent(req.url.split('?')[0]).replace(/^\/+/, '') || 'index.html';
      const file = path.join(SITE, rel);
      if (!file.startsWith(SITE) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); return res.end(); }
      res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
      fs.createReadStream(file).pipe(res);
    });
    server.listen(0, '127.0.0.1', () => resolve(server));
  });
}

(async () => {
  fs.rmSync(OUT, { recursive: true, force: true });
  fs.mkdirSync(OUT, { recursive: true });
  const server = await serve();
  const base = `http://127.0.0.1:${server.address().port}/`;
  const browser = await chromium.launch();
  const shots = [];
  const pages = pickPages();
  // Artworks without a gallery thumbnail yet (screenshotted for the thumb only).
  const needThumb = fs.existsSync(path.join(SITE, 'rooms')) ? fs.readdirSync(path.join(SITE, 'rooms'))
    .map(f => 'rooms/' + f).filter(p => isArt(p) && !pages.includes(p)
      && !fs.existsSync(path.join(THUMBS, path.basename(p, '.html') + '.jpg'))).slice(0, 2) : [];
  for (const page of [...pages, ...needThumb].filter(isArt)) {
    try {
      const tab = await browser.newPage({ viewport: { width: 1000, height: 750 }, deviceScaleFactor: 0.48 });
      await tab.goto(base + page, { waitUntil: 'load', timeout: 15000 });
      await tab.waitForTimeout(800);
      // Frame the artwork itself when there is one, else the top of the page.
      const art = await tab.$('[data-scene] svg, figure svg, figure canvas, canvas, main svg');
      const box = art ? await art.boundingBox() : null;
      fs.mkdirSync(THUMBS, { recursive: true });
      const opts = { path: path.join(THUMBS, path.basename(page, '.html') + '.jpg'), type: 'jpeg', quality: 70 };
      if (box && box.width > 250 && box.height > 150) await art.screenshot(opts); else await tab.screenshot(opts);
      await tab.close();
    } catch (e) { console.error('thumb failed for', page, e.message); }
  }
  for (const [i, page] of pages.entries()) {
    const tab = await browser.newPage({ viewport: { width: 1000, height: 750 } });
    const errors = [];
    tab.on('pageerror', e => errors.push(e.message));
    tab.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
    tab.on('requestfailed', r => { if (!r.url().startsWith(base)) return; errors.push('failed to load ' + r.url().replace(base, '')); });
    tab.on('response', r => { if (r.status() >= 400 && r.url().startsWith(base)) errors.push('missing file ' + r.url().replace(base, '')); });
    try {
      await tab.goto(base + page, { waitUntil: 'load', timeout: 15000 });
      await tab.waitForTimeout(800);
      const image = `shot${i}.jpg`;
      await tab.screenshot({ path: path.join(OUT, image), type: 'jpeg', quality: 55 });
      shots.push({ page, image, errors: [...new Set(errors)].slice(0, 6) });
    } catch (e) {
      shots.push({ page, image: null, errors: ['page would not load: ' + e.message.split('\n')[0]] });
    }
    await tab.close();
  }
  await browser.close();
  server.close();
  fs.writeFileSync(path.join(OUT, 'report.json'), JSON.stringify({ shots }, null, 2));
  console.log(JSON.stringify(shots, null, 2));
})().catch(e => { console.error('look failed:', e.message); process.exit(0); });
