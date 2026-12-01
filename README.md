# magnesia.com.tr

Menderes Magnesiası (Magnesia ad Maeandrum) antik kentini tanıtan tek sayfalık statik web sitesi.

- Tüm site tek dosyadır: `index.html` (CSS ve JS içinde gömülü, görseller SVG çizim).
- Herhangi bir statik barındırmaya (GitHub Pages, Cloudflare Pages, Netlify, klasik hosting) doğrudan yüklenebilir.

## Diller

Türkçe sayfa (`index.html`) asıl kaynaktır. Diğer diller (`/en/`, `/de/`, `/fr/`, `/it/`, `/es/`, `/ru/`, `/zh/`, `/ja/`) ondan üretilir:

1. Türkçe `index.html` dosyasını düzenleyin.
2. `python3 i18n/build.py extract` çalıştırın; çevrilecek metinler `i18n/strings.tr.json` dosyasına yazılır.
3. Yeni/değişen metinlerin çevirilerini `i18n/<dil>.json` dosyalarına aynı sırayla ekleyin.
4. `python3 i18n/build.py build` ile dil sayfalarını yeniden üretin (eksik çeviri varsa betik hangi metin olduğunu söyler).

Akademik yayın başlıkları özgün dilinde bırakılır (`i18n/keep.json`). Dil sayfaları elle düzenlenmemelidir; bir sonraki derlemede üzerine yazılır.

## Alt sayfalar

`nasil-gidilir/index.html` (ulaşım rehberi) `sss/index.html` (sık sorulan sorular) ve `yapilar/<yapı>/index.html` (Artemis Tapınağı, stadyum, tiyatro, agora) de ana sayfa gibi Türkçe kaynaktır; çevirileri `i18n/<sayfa>/` klasörlerindedir. Bir sayfa için metin çıkarmak: `python3 i18n/build.py extract sss/`. SSS sayfasındaki `<details class="faq-item">` öğelerinden her dilde FAQPage JSON-LD otomatik üretilir. `build` komutu tüm sayfaları derler. Yeni bir alt sayfa eklemek için `i18n/build.py` içindeki `PAGES` sözlüğüne ekleyin.

## Arama motorları

- `robots.txt` ve `sitemap.xml` (9 dil, hreflang eşlemeli) kök dizindedir. Yeni bir dil ya da sayfa eklenirse `sitemap.xml` güncellenmelidir.
- `python3 i18n/build.py build` her dil sayfasına o dilin başlık ve açıklamasından üretilen JSON-LD (`TouristAttraction`) yapılandırılmış verisini ekler.

## Canlandırma

`canlandirma/index.html` içindeki kuşbakışı kent animasyonu (SVG) `python3 i18n/canlandirma/scene.py` ile üretilir; betik `<!--SCENE-->` işaretleri arasını yeniden yazar. Konumlar kazı planlarına göre yaklaşıktır. Sahneyi değiştirdikten sonra `python3 i18n/build.py build` çalıştırın.
