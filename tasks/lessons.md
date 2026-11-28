# Dersler

Her düzeltmeden sonra buraya kural olarak eklenir. Oturum başında ilgili bölümleri oku.
Biçim: **Kural** · neden (yaşanan olay).

## Güvenlik ve gizlilik

- **Kullanıcı e-postasını hiçbir isteğe koyma.** · Wikidata isteğinde User-Agent'a e-posta yazılmıştı; engellendi. Genel UA kullan.
- **`.env` içeriğini asla yazdırma.** · Anahtarlar yalnız başlık/POST gövdesinde; gösterim için `sed -E 's/=.*/=<gizli>/'`.

## Veri

- **Kaynağın en güncel yılını varsayma, kontrol et.** · Eurostat il nüfusu 2024'te kalmıştı; TÜİK SDMX'te 2025 vardı.
  Kullanıcı "veriler niye 2024'e kadar" diye sordu.
- **HTTP 200 başarı demek değil.** · TÜİK hata sayfasını 200 + HTML döndürdü, önbelleğe HTML yazıldı. İçerik türünü doğrula.
- **Toplam satırı olmayabilir.** · TÜİK müze verisinde il düzeyinde `_T` yok; türleri topla.
- **Payları sınırla ve yuvarlamayı tutarlı yap.** · `renewable_share` 1'i aştı.
- **Sınır komşusu birimler çoğunluk oyuyla yanlış ile düşer.** · Çerkezköy İstanbul'a, Gülyalı Giresun'a atanmıştı;
  hücre çoğunluğu yerine poligon noktalarının ADM1 halkalarına oyu kullanıldı.
- **Sessizce atlama.** · Kıyı/ada ilçeleri (Adalar, Marmara) hiç hücresi olmadığı için kayboluyordu. Eşleşmeyenleri topla,
  tek hatayla raporla; toplamları (ilçe toplamı = il nüfusu) doğrula.
- **Kaynağın kapsamını adında doğru söyle.** · EFFIS "orman yangını" değil; tarım/mera yangınlarını da içeriyor (Mardin ilk sırada).
  Katman adını "Yangınlar" yaptık, açıklamaya ekledik.
- **Kota hesabını önce yap.** · Open-Meteo 81 il × günlük seri ≈ 25k ağırlık > 10k/gün; 429 aldık. NASA POWER'a geçildi.
- **Lisansı indirmeden önce oku.** · WorldClim yeniden dağıtıma izin vermiyor.
- **Eski veri setini güncel sanma.** · GPPD 51 GW gösteriyordu (gerçek ~115 GW); OSM'e geçildi.

## Türkçe metin

- **`.title()` / `.lower()` Türkçe İ/ı'yı bozar.** · DHMİ dönem etiketi ve ilçe adları; `tr_title`, `period_label`, `normalize`.
- **Sayıya ek bağlama.** · "%86,3'ı" yanlış (doğrusu sayıya göre değişir). Cümleyi eksiz kur: "payı %86,3".
- **Çeviri kokan terim kullanma.** · "Almanak" → Rehber, "Lensler" → Katmanlar (kullanıcı düzeltmesi).

## Arayüz

- **Referans siteye bakarak karar ver.** · Kullanıcı üst çubuktaki verim adlarının yalnız üzerine gelince görünmesini istemedi;
  usaciv'de etiketler kalıcı. Kalıcı küçük etiket + tıklanınca rapor paneli.
- **İl adları her zaman görünür.** · Gümüşhane, Antalya, Sinop, Artvin adları yalnız üzerine gelince çıkıyordu.
- **Yeni katman/çubuk eklenince göstergeyi kontrol et.** · Gösterge Artvin'i örttü; zaman çubuğu + grup satırı açıkken çakıştı.
- **Tarayıcı testinde gerçek tıklama (`t.click`) kullan ve sonucu doğrula.** · Raporda "Kişi başı" ve "81 ilin tümünü göster"
  paneli kapatıyordu (yeniden çizilen düğme DOM'dan kalkınca "dışarı tıklama" sanılıyordu); test `element.click()` ile
  yalnız metne baktığı için yakalamadı, kullanıcı buldu. Dışarı tıklama denetiminde `e.composedPath()` kullan.
- **Aynı büyüklüğü iki yerde farklı hesaplama.** · Rapor kişi başı GSYH'yi güncel nüfusla, il paneli yıllık ortalama
  nüfusla bölüyordu (829.829 ₺ / 825.863 ₺). Tek yöntem: veri hattının yöntemi.
- **Ekran görüntüsüne bakmadan "çalışıyor" deme.** · Konsol hatası olmaması görsel doğruluk değildir.

## Araçlar ve ortam

- **Bash heredoc'ta regex ve kesme işareti yazma.** · `\b` geri silme karakterine dönüştü (districts.py). Betiği dosyaya yaz.
- **Windows'ta 1970 öncesi tarih.** · `datetime.fromtimestamp` hata verir; `epoch + timedelta`.
- **Yayın düşünce aynı run'ı tekrar tekrar çalıştırma; hata mesajını oku ve araştır.** · Pages "paket bulunamadı" hatası
  geçici sanıldı; yeniden çalıştırmalar aynı run'a paket biriktirip "2 paket" hatası verdi. Kalıcı çözüm build → deploy ayrı
  işler ve `actions: read`. Canlı siteyi sürümden sonra mutlaka test et (Pages yalnız `main`'den yayınlar).
- **`git add -A` kullanma; dosyaları adıyla ekle ve `git status`'a bak.** · Kullanıcının o sırada kök klasöre koyduğu
  `claudemd.jpg` yangın commit'ine girip herkese açık depoya push edildi.
- **Test sonucunu çıkış koduyla kontrol et, `grep` ile süzme.** · `run.mjs … | grep … && git commit` zincirinde grep başarılı
  olduğu için düşen senaryoya rağmen commit atıldı. Önce testi çalıştır, çıkış kodu 0 ise ayrı komutla commit et.
- **Tarayıcı testinde tek seferlik `ERR_CONNECTION_REFUSED` olabilir.** · Yerel sunucu anlık reddetti; tekrar çalıştır,
  ikinci kez düşerse gerçek hatadır.
