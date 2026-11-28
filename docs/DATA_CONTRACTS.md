# Veri sözleşmeleri (`app/data/*.json`)

Site yalnızca bu dosyaları okur; veri hattı (`turkciv build`) yalnızca bunları yazar. Yeni bir katman eklerken önce
buraya şemasını yazın, sonra hem üreticiyi (`src/turkciv/pipeline/`) hem tüketiciyi (`app/js/`) güncelleyin.

Koordinatlar **dünya km'si** cinsindendir: Lambert konik konform projeksiyon (bkz. `config/settings.yaml`), başlangıç
ızgaranın sol üst köşesi, x doğuya, **y güneye** doğru artar.

## world.json

| Alan | Tip | Açıklama |
|---|---|---|
| `version` | int | Şema sürümü (şu an 1). |
| `grid` | obje | `{orientation: "pointy", offset: "odd-r", radius, cols, rows, width, height}`. `radius` merkezden köşeye km. |
| `projection` | obje | `{kind, lat0, lon0, lat1, lat2, origin_km: [x, y]}`. lon/lat → dünya km dönüşümü için. |
| `bbox` | [4] | Haritanın kapsadığı lon/lat alanı. |
| `owner` | int[N] | Hücrenin ili: `provinces.json` dizisindeki indeks; yurt dışı ve deniz -1. |
| `water` | int[N] | 0 kara, 1 deniz, 2 göl. |
| `terrain` | int[N] | Arazi sınıfı (`tables.terrain` indeksi); su hücrelerinde -1. |
| `elev` | int[N] | Ortalama rakım (m). Karada kara örnekleri, denizde ortalama derinlik (≤ 0). |
| `elev_max` | int[N] | Hücredeki en yüksek kara rakımı (m). |
| `relief` | int[N] | Hücre içi rakımın standart sapması (m). |
| `lake` | int[N] | Göl hücrelerinde `lake_names` indeksi, diğerlerinde -1. |
| `quake_mw` | float[N] | Tarihsel deprem enerjisi, Mw eşdeğeri (1900+, M≥4,5, 30 km Gauss çekirdeği); denizde 0. |
| `fault_km` | int[N] | En yakın diri fay izine uzaklık (km, altıgen adımıyla); denizde -1. |
| `cover` | int[N] | Baskın arazi örtüsü (`tables.cover` indeksi); kara dışında -1. |
| `cover_pct` | obje | `{forest, shrub, grass, crop, built, bare, snow, wetland, moss}`: her biri int[N], sınıfın yüzdesi (su hariç, 0-100). |
| `hazard_pga` | float[N] | ESHM20 deprem tehlikesi: 475 yıllık PGA (g), kaya zemin, en yakın 0,1° ızgara noktası; su hücrelerinde 0. |
| `district` | int[N] | Hücrenin ilçesi: `districts.json` `districts[]` indeksi; ilçesiz -1. |
| `district_density` | int[N] | Hücrenin düştüğü ilçenin yoğunluğu (kişi/km²); ilçesiz -1. |
| `burned_ha` | int[N] | 2016'dan bu yana hücrede yanan toplam alan (ha, EFFIS poligon merkezi). |
| `lake_names` | string[] | Göl adları. |
| `tables` | obje | `water`, `terrain` (`{id, key, name, rule}`), `cover` (`{id, key, name, color}`) ve `notes`. |

Hücre indeksi `i = row * cols + col`. Merkez: `x = √3·R·(col + 0.5·(row & 1)) + √3·R/2`, `y = 1.5·R·row + R`.
Komşu sırası `[D, GD, GB, B, KB, KD]`: `src/turkciv/geo/hexgrid.py` ve `app/js/hex.js` aynı sırayı kullanır.

## provinces.json

Plaka koduna göre sıralı 81 il. Dizideki indeks `world.owner` değeridir.

| Alan | Açıklama |
|---|---|
| `plate`, `iso`, `name` | `"06"`, `"TR-06"`, `"Ankara"` |
| `region`, `nuts3` | Coğrafi bölge kimliği (`nation.regions[].id`); Eurostat NUTS 3 kodu (`TR510`). |
| `capital` | `{name, qid, lon, lat, x, y, cell}`: il merkezi (Wikidata) ve altıgeni. |
| `cells` | İle ait altıgen sayısı. |
| `population`, `population_year` | TÜİK ADNKS yıl sonu nüfusu (Eurostat 1 Ocak verisinden). |
| `area_km2`, `density` | Sınır poligonundan küresel alan; kişi/km². |
| `gdp_try_mn`, `gdp_eur_mn`, `gdp_year` | İl GSYH, cari fiyatlarla (milyon TL / milyon €). |
| `gdp_pc_try`, `gdp_pc_eur`, `gdp_pc_year` | Kişi başı GSYH = GSYH ÷ yıllık ortalama nüfus. |
| `elev_mean`, `elev_max` | Kara altıgenlerinin ortalama rakımı; en yüksek nokta (m). |
| `terrain_share` | `{mountain, hills, plateau, plain}` kara altıgeni payları. |
| `cover_share`, `forest_pct`, `crop_pct` | Kara altıgenlerinde arazi örtüsü payları (0-1); orman ve tarım yüzdesi. |
| `gva_agri_try_mn`, `gva_ind_try_mn`, `gva_serv_try_mn`, `agri_share`, `ind_share`, `serv_share` | TÜİK: tarım, sanayi+inşaat, hizmet katma değeri (milyon TL) ve payları (yalnız TÜİK anahtarıyla). |
| `hdi`, `hdi_edu`, `hdi_income`, `hdi_life`, `hdi_year` | TÜİK İnsani Gelişme Endeksi ve alt endeksleri. |
| `museums`, `museum_visitors`, `museum_year` | Müze sayısı ve müze/ören yeri ziyaretçisi. |
| `infant_mortality`, `infant_year` | Bebek ölüm hızı (‰). |
| `exports_try_mn`, `exports_usd_mn`, `exports_year`, `exports_share`, `exports_change` | TİM il ihracatı (firmanın kanuni merkezine göre): milyon TL (yıllık ortalama kurla) ve milyon $, il toplamı içindeki pay, önceki yıla göre değişim. |
| `hazard_pga_mean`, `hazard_pga_max` | ESHM20 475 yıllık PGA'nın il kara altıgenleri üzerinde ortalaması ve en yükseği (g). |
| `air_pm10`, `air_stations`, `air_year` | EEA: ildeki istasyonların yıllık PM10 ortalaması (µg/m³; istasyon yoksa `null`) ve istasyon sayısı. |
| `beds_per_10k`, `hospital_beds`, `hospitals`, `icu_beds`, `physicians`, `physicians_per_100k`, `specialists`, `nurses`, `health_year` | Sağlık Bakanlığı yıllığı (Tablo 7.20, 10.12): 10.000 kişiye yatak (yoğun bakım hariç), hastane ve yoğun bakım yatağı sayısı, hekim (uzman+pratisyen+asistan) ve 100.000 kişiye hekim (TÜİK aynı yıl nüfusu). |
| `tourism_nights`, `tourism_arrivals`, `tourism_foreign_share`, `tourism_occupancy`, `tourism_year` | Kültür ve Turizm Bakanlığı (Bakanlık belgeli tesisler): yıllık geceleme ve geliş, gecelemelerde yabancı payı ve doluluk oranı (0-1). |
| `geo_indications`, `geo_origin`, `geo_top` | TÜRKPATENT tescilli coğrafi işaret sayısı, bunların menşe adı olanları, öne çıkan ürünler `[{name, kind, category}]` (önce menşe adları, sonra en eski tescil). |
| `fertility`, `median_age`, `school_life`, `brain_drain` (+ `_year`), `brain_drain_cohort` | TÜİK: toplam doğurganlık hızı (çocuk), medyan yaş, beklenen okullaşma süresi (yıl, ISCED 1-8), yükseköğretim mezunlarından yurt dışına göç edenlerin oranı (0-1) ve izlenen mezun grubu (`2010-2019`). |
| `vehicles_per_1000`, `cars_per_1000`, `vehicles_month` | Bin kişi başına motorlu kara taşıtı ve otomobil (son ay). |
| `quakes_m5`, `quake_max`, `quake_mw_max`, `fault_km_min` | Merkez üssü il içinde M≥5 deprem sayısı, en büyüğü `{mag, date}`, en yüksek Mw eşdeğeri, en yakın faya uzaklık. |
| `climate_temp`, `climate_prec`, `climate_jan`, `climate_jul`, `climate_frost_days`, `climate_monthly` | NASA POWER 1991–2020 normalleri: yıllık ortalama sıcaklık (°C), yağış (mm), ocak/temmuz ortalaması, don günü; aylık `{t: [12], p: [12]}`. |
| `coastal` | Denize kıyısı var mı. |
| `unesco`, `heritage_sites`, `ancient_cities`, `historic_worship`, `universities` | Kültür simgelerinin il içindeki sayıları (UNESCO alanı, tarihî miras toplamı, antik kent, tarihî ibadet yeri, üniversite). |
| `airports`, `airport_passengers`, `airport_period` | Havalimanı sayısı ve DHMİ yolcu sayısı (dönem etiketiyle). |
| `drive_ankara_min`, `drive_mean_min` | OSRM: il merkezinden Ankara'ya ve diğer il merkezlerine ortalama sürüş süresi (dk). |
| `power_plants`, `power_mw`, `renewable_share`, `mine_sites`, `mine_commodities`, `tech_parks`, `dams` | Santral sayısı, kurulu güç (MW), yenilenebilir payı (0-1), maden yatakları ve başlıca madenler, teknoparklar, Wikidata'daki baraj sayısı. |
| `districts`, `top_districts` | İlçe sayısı; en kalabalık ilçeler `[{name, population}]`. |
| `born_pop`, `born_away_share`, `born_here_share` | Doğum yeri matrisi: ilde doğanlar; bunların başka ilde yaşayan payı; ilde yaşayanlar içinde o ilde doğanların payı (0-1). |
| `registered_pop`, `diaspora_share`, `native_share` | İl nüfusuna kayıtlı kişi sayısı; bunların başka ilde yaşayan payı; ilde yaşayanlar içinde il nüfusuna kayıtlı olanların payı (0-1). |
| `burned_ha`, `burned_years`, `burned_worst_year`, `largest_fire` | EFFIS: tamamlanmış yıllarda toplam yanan alan (ha), yıl aralığı, en kötü yıl, en büyük yangın `{date, ha}`. |
| `ranks` | 81 il içinde sıra (1 = en yüksek); `ranks` içindeki her anahtar aynı adlı alanın sırasıdır (nüfus, GSYH, iklim, kültür, yangın…). |

## quakes.json

`{version, range: {start, end, min_mag, marker_min_mag}, kernel_km, count, events: [...], faults: [...]}`.
`events`: M ≥ `marker_min_mag` depremler `{date, year, mag, depth, x, y, cell, prov, place, usgs, name?}` (`prov` il indeksi
ya da -1; `name` config'teki yaygın ad). `faults`: `{slip, rate, pts: [x0, y0, x1, y1, …]}` dünya km (sadeleştirilmiş).

## districts.json

`{version, year, districts: [...]}`: TÜİK ADNKS ilçe nüfusları, geoBoundaries ADM2 sınırlarıyla eşlenmiş.
İlçe: `{code, name, prov, population, center_pop, rural_pop, area_km2, density, x, y, cells}` (`prov` il indeksi,
`x, y` dünya km, `cells` ilçeye düşen altıgen sayısı; küçük ilçelerde 0 olabilir). İlçe toplamları il nüfusuna eşittir
(derlemede doğrulanır).

## registry.json

`{version, year, matrix}`: `matrix[a][b]`, `a` ilinin nüfusuna kayıtlı olup `b` ilinde yaşayan kişi sayısı
(TÜİK ADNKS "nüfusa kayıtlı olunan il × ikamet ili"). Satır toplamı `registered_pop`, sütun toplamı ikamet nüfusudur.

## birthplace.json

`{version, year, matrix}`: `matrix[a][b]`, `a` ilinde doğup `b` ilinde yaşayan kişi (TÜİK ADNKS doğum ili × ikamet ili;
yurt dışı doğumlular ve bilinmeyenler dahil değil). Ömür boyu iller arası göçün göstergesi; biçim `registry.json` ile aynı.

## drive.json

`{version, source, minutes, km}`: il merkezleri arasında 81×81 OSRM sürüş süresi (dk) ve mesafe (km).

## markers.json

`{version, layers: [...]}`. Katman: `{id, kind: "point" | "line", name, emoji, color, group_name, description, source}`
ve `point` için `items: [{n, x, y, p, pn, v?, d?, u?}]` (ad, dünya km, il indeksi, il adı, büyüklük, ayrıntı, bağlantı),
`line` için `width` ve `lines` (her biri düz `[x0, y0, x1, y1, …]` dünya km dizisi).

## timeseries.json

Zaman makinesi serileri. Her alan (`population`, `gdp_try_mn`, `gdp_eur_mn`, `gdp_pc_eur`, `gdp_pc_try`,
`gva_agri_try_mn`, `gva_ind_try_mn`, `gva_serv_try_mn`, `museum_visitors_series`, `exports_try_mn`, `burned_ha`) için
`{years: [..], values: [il][yıl], national: [yıl], note?}`; il sırası `provinces.json` ile aynı. Nüfus yılı ADNKS yıl sonudur.
`burned_ha` serisinin son yılı içinde bulunulan (tamamlanmamış) yangın sezonudur (`note`).
`gdp_pc_try` = GSYH ÷ yıllık ortalama nüfus.

`rates`: `{source: "tcmb_evds" | "ecb_rates", years, usd_try, eur_try, gold_try_gram}`: yıllık ortalama TL karşılıkları
(1 $, 1 €, 1 gram altın; ECB yedeğinde altın `null`). Para lensleri TL serisini bu kurlarla çevirir.

## nation.json

`{name, population, population_year, area_km2, gdp_try_mn, gdp_usd_mn, gdp_year, provinces, land_cells,
yields[], planned_yields[], regions[]}`. `yields[]` üst bardaki verimlerdir (`{key, label, emoji, color, unit, field,
source, description}`; `field` provinces.json'daki alan). `regions[]`: `{id, name, color, provinces, population}`.

## lenses.json

`{groups: [{id, name}], lenses: [...]}`. Lens:

| Alan | Açıklama |
|---|---|
| `id`, `group`, `name`, `emoji`, `description`, `source` | Kimlik ve metinler; `source` sources.json kimliği. |
| `scope` | `province` (değer `provinces[].field`) ya da `cell` (değer `world[field][i]`). |
| `field` | Okunacak alan; noktalı yol olabilir (`cover_pct.forest`). |
| `overlay` | `quakes` ya da `faults`: `quakes.json`'dan deprem daireleri ve/veya fay çizgileri; `registry` / `birthplace`: seçili ilden memleket ya da doğum yeri okları. |
| `dynamic` | `drive`: değer seçili ile göre `drive.json`'dan hesaplanır (sürüş süresi). |
| `kind` | `sequential`, `diverging` (0 ortada, simetrik alan) ya da `category` (kategori: bölge rengi). |
| `time` | Varsa lens zaman makinesini destekler: `timeseries.json` anahtarı (`population`, `gdp_try_mn`, `burned_ha`…) ya da `density`, `pop_change`. |
| `time_domain` | `year`: renk alanı yalnız seçili yıldan (nominal TL); yoksa tüm yıllardan (yıllar karşılaştırılabilir). |
| `money` | `total` ya da `per_capita`: değer TL'dir, arayüz seçilen para birimine (₺, $, €, gram altın) çevirir; TL'de ölçek yıl içidir. Çeviri yıla göre yapıldığından parasal katmanın `time` serisi olmalıdır (test edilir). |
| `scale` | `linear`, `log`, `sqrt`. |
| `unit`, `format` | Gösterim: `int`, `eur`, `usd`, `try_mn`, `pct` (işaretli yüzde), `money` (para birimine göre). |
| `ramp` | Renk rampası adı (`RAMPS`, `app/js/render/palette.js`). |

## sources.json

`[{id, title, publisher, homepage, license, vintage, used_for[], file_count, bytes, files[]}]`. `files[]`:
`{file, url, retrieved, sha256, bytes, revision?}`. Onlarca dosyalı kaynaklarda (rakım karoları) ilk 3 dosya ve
bir özet satırı.
