# Proje Rehberi ve Güncel Durum (AGENTS.md)

## Proje Ortamı ve Çalıştırma
- **Ortam:** Termux Ubuntu `python3` (mevcut doğrulanan sürüm: Python 3.13.13)
- **Proje Dizini:** `/sdcard/Projeler/ilkprojem1`
- **Ana Sunucu ve Port:** `baslat.py` üzerinden `8080` portu
  - Başlatma komutu: `python3 baslat.py`
  - Yerel erişim: `http://localhost:8080`
  - Ağ / tablet erişimi: `http://<cihaz-ip-adresi>:8080`

## Dosya Görevleri
- **`baslat.py`**: Ana HTTP sunucusunu (`ReusableThreadingTCPServer`, `8080` portu) çalıştırır, statik dosyaları (`index.html`) sunar ve `GET /api/haberler` uç noktasını sağlar (`urllib.request` + `xml.etree.ElementTree` ile önce `https://www.trthaber.com/ekonomi_articles.rss`, hata durumunda yedek `https://www.aa.com.tr/tr/rss/default?cat=ekonomi` üzerinden en yeni 2 ekonomi haberini `title`, `link`, `pubDate` alanlarıyla JSON döndürür).
- **`index.html`**: Tek dosyalık (inline CSS ve JS) ana web arayüzüdür. Sol sütunda hesap makinesi (ondalık nokta `.`, `C`, `⌫`, `Ans`, `π`, `√`, `^`, `%`, parantezler ve işlem geçmişi), sağ sütunda Saat & Tarih, kompakt Takvim, canlı Döviz Kurları & TL Çevirici (`open.er-api.com`) ve Son Ekonomi Haberleri (`/api/haberler`) yer alır; üst barda ince Tema (Karanlık/Aydınlık) ve Haptic kontrolleri bulunur.
- **`hesap_makinesi.py`**: Rich TUI tabanlı komut satırı hesap makinesi.
- **`server.py`**: Eski statik `8000` portlu basit HTTP sunucusu (ana sunucu `baslat.py` dosyasıdır).
- **`script.js` / `style.css`**: Önceki sürümden kalan bağımsız yardımcı CSS/JS dosyaları (`index.html` şu an kendi gömülü stil ve betiklerini kullanır).
- **`merhaba.txt`**: Basit deneme metin dosyası.
- **`AGENTS.md` / `GEMINI.md`**: Proje kuralları, dosya görevleri ve güncel durum belgeleri.

## Tasarım ve Geliştirme Kuralları
- **Kaydırma ve Kesilme Önleme:** `html`, `body` ve `.app` üzerinde sabit `height: 100vh`, `overflow: hidden` ve dikeyde üstü kesen `align-items: center` kullanılmaz. `min-height: 100dvh`, `overflow-y: auto` ve `align-items: start` kullanılır.
- **Tablet Yatay Uyumluluğu:** Üst bar ince tutulur; hesap makinesi tuşları ~`44px` yüksekliğinde ve 5x5 kompakt ızgaradadır (`C`, `⌫`, `Ans`, `π`, `.` dahil tüm tuşlar tek ekranda görünür). Takvim gün hücreleri `30px` yüksekliğinde kompakt satırlardır.
- **Erişilebilir ve Sakin Tasarım:** Karanlık modda sert siyah yerine koyu arduvaz/antrasit tonları, aydınlık modda temiz açık gri-beyaz yüzeyler, yüksek kontrast, `tabular-nums` rakam hizalaması ve açık Türkçe etiketler korunur.
- **Mevcut İşlevlerin Korunması:** Hesap makinesi, işlem geçmişi, saat/tarih, takvim, canlı döviz, ekonomi haberleri, tema kalıcılığı (`localStorage`) ve haptic geri bildirim bozulmadan sürdürülmelidir.

## Güncel Durum (2026-12-17)
- `index.html` kaydırma/kesilme hatası giderildi (`100dvh`, `overflow-y: auto`, `align-items: start`), üst bar sadeleştirildi, hesap makinesine `.` tuşu eklendi ve `π` / ondalık değerlendirme hataları düzeltildi, tuş yükseklikleri `44px` ve takvim satırları `30px` olarak tablet yatay ekranına uygun kompakt hale getirildi, sakin arduvaz karanlık ve temiz açık gri-beyaz aydınlık temalar uygulandı.
- `baslat.py` içindeki `/api/haberler` ucu port yeniden kullanım desteği (`allow_reuse_address = True`) ve TRT Haber / Anadolu Ajansı RSS uyumlu başlıklarla (`User-Agent`, `Accept`) güncellendi.
- `python3 -m py_compile baslat.py`, `GET /`, `GET /api/haberler` (2 canlı TRT Haber öğesi) ve `open.er-api.com` (`USD/TRY` ve `EUR/TRY`) canlı veri çekimleri test edilerek doğrulandı.
- `index.html` haptic geri bildirimi iPhone Safari'de `<input type="checkbox" switch>` + gizli `<label>` yedeğiyle Taptic Engine titreşimi veren şekilde güncellendi; `navigator.vibrate` desteği korundu, hesap makinesi tuşlarına basıldığında senkron `.click()` tetiklenir ve "Haptic: Açık" geçişinde test titreşimi `localStorage` ile saklanıyor.
- `index.html` içindeki haptic düğmesi, `navigator.vibrate` / iOS gizli switch yedeği, ilgili CSS/olay dinleyicileri ve `localStorage` haptic anahtarı tamamen kaldırılarak üst bar sadeleştirildi; `impeccable` rehber modunda arayüz denetimi (audit) tamamlandı.
- Arayüz/erişilebilirlik denetimindeki 10 madde uygulandı: silme ve yeşil/vurgu kontrastları WCAG AA'ya çekildi, geçmiş öğeleri yerel `<button>` oldu, safe-area (`viewport-fit=cover`), dar ekran döviz taşması/dokunma alanları ve 360px tek sütun düzeni eklendi; odak halkaları, aria etiketleri, `aria-current="date"`, `inputmode="decimal"` ve tipografi/temizlik düzeltmeleri yapıldı.
- `index.html` HTML/JS sözdizimi ve etiket kapanışları statik olarak kontrol edildi; gerçek tarayıcıda test edilmedi.
- 10 maddelik arayüz denetimi güncel `index.html` üzerinde diskten tekrar doğrulandı; tüm maddeler zaten uygulanmış olduğundan ek kod değişikliği gerekmedi, HTML etiket dengesi temiz.
- `AGENTS.md` içine "Kalıcı Çalışma Kuralları" bölümü eklendi; mevcut Güncel Durum ve Ponytail kuralları korundu.
- Uygulama PWA haline getirildi: şeffaflıksız `icon-180.png`, `icon-192.png` ve `icon-512.png` ikonları, GitHub Pages uyumlu `manifest.json`, yalnızca statik dosyaları önbellekleyen Network-First `sw.js` eklendi; `index.html` `<head>` içine manifest/apple-touch-icon bağlantıları ve script sonuna SW kaydı yerleştirildi.

## Kalıcı Çalışma Kuralları
- **Güncel dosyayı oku:** Her kod değişikliğinden önce ilgili dosyanın güncel hâlini diskten oku (diğer ajan değiştirmiş olabilir).
- **Korunan alan:** Kullanıcı özellikle istemedikçe `baslat.py` dosyasına dokunma ve çalışan mevcut özellikleri (hesap makinesi, geçmiş, saat, takvim, döviz, haberler, tema) bozma.
- **İmpeccable kullanımı:** `scripts/impeccable` ikili motorunu veya ağır paket kurulumlarını kullanıcıdan onay almadan çalıştırma; impeccable'ı rehber modunda kullan.
- **Son kontrol:** Değişiklik bittiğinde `index.html` içinde HTML/JS sözdizimi ve kapatılmamış etiket kontrolü yap; gerçek tarayıcıda test edilemediğini 1 satırla belirt.
- **Durum güncellemesi:** Anlamlı her değişiklikten sonra `AGENTS.md` içindeki güncel durum özetini 1-2 satırla güncelle.

## Sade Kodlama Kuralları (Ponytail)
- **Önce kapsamı oku:** Değişiklik yapmadan önce ilgili dosyayı, çağıran yerleri ve bozulabilecek noktaları kontrol et; istenmeyen özellik, seçenek veya soyutlama ekleme.
- **En küçük tam çözüm:** Önce kod tabanındaki mevcut yardımcı/deseni, yoksa standart kütüphaneyi kullan; birkaç satır için yeni bağımlılık ekleme.
- **Gereksiz karmaşıklıktan kaçın:** Kullanılmayan sarmalayıcı, tip dönüşümü, ayar veya "ileride lazım olur" kodu yazma; silmek eklemekten iyidir.
- **Kök neden ve kenar durumları:** Hata düzeltirken tüm çağıranları kontrol edip kök nedeni tek yerde düzelt; doğrulama, veri kaybı önleyen hata yönetimi, güvenlik ve erişilebilirlikten asla ödün verme.
- **Doğrulama ve kısa not:** Önemsiz olmayan yeni mantık için küçük bir kontrol/test bırak; yanıt sonunda nelerin atlandığını/kontrol edilmediğini ve varsa riski 1–2 satırda belirt.
