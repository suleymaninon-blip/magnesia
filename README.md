# magnesia.com.tr

Menderes Magnesiası (Magnesia ad Maeandrum) antik kentini tanıtan tek sayfalık statik web sitesi.

- Ana sayfa: `index.html`. Stil dosyası `media/site.css` (Tailwind ile derlenmiş), görseller `media/img/`, videolar `videos/`.
- Herhangi bir statik barındırmaya (GitHub Pages, Cloudflare Pages, Netlify, klasik hosting) doğrudan yüklenebilir.

## Diller

### Ana sayfa

Türkçe `index.html` asıl kaynaktır. Metinler sayfadaki betikte Türkçe (`tr`) ve İngilizce (`en`) olarak durur. Diğer dillerin sayfaları (`/en/`, `/de/`, `/fr/`, `/it/`, `/es/`, `/ru/`, `/zh/`, `/ja/`) ondan üretilir:

1. Türkçe `index.html` dosyasını düzenleyin (yeni metinlerin `en` karşılığını da yazın).
2. `node i18n/home/extract.js` çalıştırın; İngilizce metinler `i18n/home/strings.en.json` dosyasına yazılır.
3. Yeni metinlerin çevirilerini `i18n/home/<dil>.json` dosyalarına aynı sırayla ekleyin.
4. `node i18n/home/build.js` ile dil sayfalarını yeniden üretin.

Her dilin başlık, açıklama ve JSON-LD etiketleri `i18n/home/head/<dil>.html` dosyasındadır. Sayfada yeni Tailwind sınıfları kullanıldıysa `media/site.css` yeniden derlenmelidir (Tailwind 3.4).

### Alt sayfalar (eski düzen)

Alt sayfalar `i18n/build.py` ile derlenir: `python3 i18n/build.py extract <sayfa>/` ve `python3 i18n/build.py build`.

Akademik yayın başlıkları özgün dilinde bırakılır (`i18n/keep.json`). Dil sayfaları elle düzenlenmemelidir; bir sonraki derlemede üzerine yazılır.

## Alt sayfalar

`nasil-gidilir/index.html` (ulaşım rehberi) `sss/index.html` (sık sorulan sorular) ve `yapilar/<yapı>/index.html` (Artemis Tapınağı, stadyum, tiyatro, agora) de ana sayfa gibi Türkçe kaynaktır; çevirileri `i18n/<sayfa>/` klasörlerindedir. Bir sayfa için metin çıkarmak: `python3 i18n/build.py extract sss/`. SSS sayfasındaki `<details class="faq-item">` öğelerinden her dilde FAQPage JSON-LD otomatik üretilir. `build` komutu tüm sayfaları derler. Yeni bir alt sayfa eklemek için `i18n/build.py` içindeki `PAGES` sözlüğüne ekleyin.

## Arama motorları

- `robots.txt` ve `sitemap.xml` (9 dil, hreflang eşlemeli) kök dizindedir. Yeni bir dil ya da sayfa eklenirse `sitemap.xml` güncellenmelidir.
- `python3 i18n/build.py build` her dil sayfasına o dilin başlık ve açıklamasından üretilen JSON-LD (`TouristAttraction`) yapılandırılmış verisini ekler.

## Canlandırma

`canlandirma/index.html` içindeki kuşbakışı kent animasyonu (SVG) `python3 i18n/canlandirma/scene.py` ile üretilir; betik `<!--SCENE-->` işaretleri arasını yeniden yazar. Konumlar kazı planlarına göre yaklaşıktır. Sahneyi değiştirdikten sonra `python3 i18n/build.py build` çalıştırın.
