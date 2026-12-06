// Yeni ana sayfadaki (index.html) İngilizce metinleri toplar -> i18n/home/strings.en.json
// Kullanım: node i18n/home/extract.js
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const ROOT = path.resolve(__dirname, '..', '..');
const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const script = html.slice(html.lastIndexOf('<script>') + 8, html.lastIndexOf('</script>'));
const decl = script.slice(script.indexOf('const state = {'), script.indexOf('(function localize'));
const ctx = { document: { documentElement: { lang: 'tr' } }, window: {} };
vm.runInNewContext(decl + '\n;globalThis.__out = {i18n, timelineData, monumentsData, sourcesData, faqData};', ctx);
const d = ctx.__out;

const out = new Set();
Object.values(d.i18n.en).forEach(v => out.add(v));
const walk = o => {
  if (Array.isArray(o)) return o.forEach(walk);
  if (!o || typeof o !== 'object') return;
  if (typeof o.tr === 'string' && typeof o.en === 'string') { out.add(o.en); return; }
  Object.values(o).forEach(walk);
};
[d.timelineData, d.monumentsData, d.sourcesData, d.faqData].forEach(walk);

// tx('...') çağrıları
for (const m of script.matchAll(/tx\('((?:[^'\\]|\\.)*)'\)/g)) out.add(m[1].replace(/\\'/g, "'"));

// Sayfadaki sabit metinler (data-i18n dışında kalanlar)
JSON.parse(fs.readFileSync(path.join(__dirname, 'static.en.json'), 'utf8')).forEach(([, en]) => out.add(en));

fs.writeFileSync(path.join(__dirname, 'strings.en.json'), JSON.stringify([...out], null, 1));
console.log(out.size, 'metin');
