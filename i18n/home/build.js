// Yeni ana sayfanın (index.html) dil sürümlerini üretir: /en/ /de/ /fr/ /it/ /es/ /ru/ /zh/ /ja/
//
// Kullanım:
//   node i18n/home/extract.js   -> i18n/home/strings.en.json (çevrilecek İngilizce metinler)
//   node i18n/home/build.js     -> /<dil>/index.html
//
// Kaynak Türkçe index.html'dir; İngilizce metinler sayfanın içindeki `en` değerlerinden gelir.
// Diğer diller i18n/home/<dil>.json dosyalarındadır (strings.en.json ile aynı sırada).
// Her dilin başlık/açıklama/JSON-LD etiketleri i18n/home/head/<dil>.html dosyasındadır.
// Dil sayfaları elle düzenlenmemelidir; bir sonraki derlemede üzerine yazılır.
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const ROOT = path.resolve(__dirname, '..', '..');
const HERE = __dirname;
const LANGS = ['en', 'de', 'fr', 'it', 'es', 'ru', 'zh', 'ja'];

const src = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const strings = JSON.parse(fs.readFileSync(path.join(HERE, 'strings.en.json'), 'utf8'));
const statics = JSON.parse(fs.readFileSync(path.join(HERE, 'static.en.json'), 'utf8'));

// Sayfa içindeki i18n.en sözlüğü
const script = src.slice(src.lastIndexOf('<script>') + 8, src.lastIndexOf('</script>'));
const decl = script.slice(script.indexOf('const state = {'), script.indexOf('(function localize'));
const ctx = { document: { documentElement: { lang: 'tr' } }, window: {} };
vm.runInNewContext(decl + '\n;globalThis.__i18n = i18n;', ctx);
const dictEn = ctx.__i18n.en;

const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const escAttr = s => esc(s).replace(/"/g, '&quot;');
const reEsc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

let failed = false;
for (const lang of LANGS) {
  let T = {};
  if (lang !== 'en') {
    const tr = JSON.parse(fs.readFileSync(path.join(HERE, `${lang}.json`), 'utf8'));
    if (tr.length !== strings.length) {
      console.error(`${lang}.json: ${tr.length} metin var, ${strings.length} olmalı (önce extract çalıştırıp çevirileri güncelleyin)`);
      failed = true; continue;
    }
    strings.forEach((en, i) => { T[en] = tr[i]; });
  }
  const tx = s => T[s] || s;

  // Gövde (son <script> öncesi) ve betik ayrı işlenir
  const cut = src.lastIndexOf('<script>');
  let body = src.slice(0, cut);
  let tail = src.slice(cut);

  // <head>: dil, başlık ve SEO etiketleri
  body = body.replace('<html lang="tr"', `<html lang="${lang}"`);
  const head = fs.readFileSync(path.join(HERE, 'head', `${lang}.html`), 'utf8').trim();
  const h0 = body.indexOf('<title>');
  const h1 = body.indexOf('</script>', body.indexOf('application/ld+json')) + '</script>'.length;
  body = body.slice(0, h0) + head.replace(/\n/g, '\n  ') + body.slice(h1);
  if (lang !== 'en') {
    body = body.replace('</head>', `  <script>window.__T = ${JSON.stringify(T)};</script>\n</head>`);
  }

  // data-i18n öğelerinin metni önceden yazılır (arama motorları ve JS kapalıyken)
  body = body.replace(/(<(\w+)\b[^>]*\bdata-i18n="(\w+)"[^>]*>)([\s\S]*?)(<\/\2>)/g, (m, open, tag, key, inner, close) => {
    if (!(key in dictEn)) return m;
    return open + esc(tx(dictEn[key])) + close;
  });

  // data-i18n dışındaki sabit metinler ve öznitelikler
  for (const [trText, enText] of statics) {
    const val = tx(enText);
    body = body.replace(new RegExp('>(\\s*)' + reEsc(esc(trText)) + '(\\s*)<', 'g'), (m, a, b) => '>' + a + esc(val) + b + '<');
    body = body.replace(new RegExp('((?:alt|aria-label|title)=")' + reEsc(escAttr(trText)) + '"', 'g'), (m, a) => a + escAttr(val) + '"');
  }

  // Alt kısımdaki alt sayfa bağlantıları o dilin sayfalarına gider
  body = body.replace(/(<nav class="text-xs space-y-2" aria-label="Site">\s*<div[^>]*>)([\s\S]*?)(<\/div>)/, (m, a, links, c) =>
    a + links.replace(/href="\/(?!\/)/g, `href="/${lang}/`) + c);

  // Dil seçicide bu dil seçili
  body = body.replace(/(<option[^>]*value="\/"[^>]*) selected>/, '$1>')
             .replace(new RegExp(`(<option[^>]*value="/${lang}/"[^>]*)>`), '$1 selected>');

  // Türkçe kalan görünür metin var mı? (yalnızca uyarı)
  const leftovers = [...body.matchAll(/>([^<>]*[ğışŞĞİ][^<>]*)</g)].map(m => m[1].trim())
    .filter(t => t && !/Aydın|Germencik|Söke|Selçuk|Gümüş|İzmir|Kuşadası|Türkçe|MüzeKart|ören yeri|Mahallesi/.test(t));
  if (leftovers.length) console.warn(`${lang}: çevrilmemiş olabilecek metin:`, leftovers.slice(0, 5));

  const outDir = path.join(ROOT, lang);
  fs.mkdirSync(outDir, { recursive: true });
  fs.writeFileSync(path.join(outDir, 'index.html'), body + tail);
  console.log(`${lang}/index.html yazıldı`);
}
if (failed) process.exit(1);
