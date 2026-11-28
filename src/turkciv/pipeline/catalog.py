"""nation.json, lenses.json, sources.json: ülke toplamları, lens tanımları ve kaynak künyesi."""

from __future__ import annotations

YIELDS = [
    {"key": "population", "label": "Nüfus", "emoji": "👥", "color": "#e8d9b0", "unit": "kişi", "year_field": "population_year",
     "field": "population", "source": "eurostat_population",
     "description": "Adrese Dayalı Nüfus Kayıt Sistemi'ne göre ilde ikamet eden nüfus, yıl sonu (TÜİK ADNKS, Eurostat üzerinden)."},
    {"key": "gold", "label": "GSYH", "emoji": "💰", "color": "#f2c94c", "unit": "milyon TL", "money": True, "year_field": "gdp_year",
     "field": "gdp_try_mn", "source": "eurostat_gdp",
     "description": "İl bazında gayrisafi yurt içi hasıla, cari fiyatlarla (TÜİK Bölgesel Hesaplar, Eurostat üzerinden)."},
]

# TÜİK anahtarıyla dolan göstergeler (alan nation.json'da yoksa gösterilmez).
TUIK_YIELDS = [
    {"key": "food", "label": "Yiyecek", "emoji": "🌾", "color": "#9fcf6a", "field": "gva_agri_try_mn", "money": True,
     "year_field": "gdp_year", "source": "tuik_sdmx",
     "description": "Tarım, ormancılık ve balıkçılık katma değeri, cari fiyatlarla (TÜİK Bölgesel Hesaplar)."},
    {"key": "production", "label": "Üretim", "emoji": "⚙️", "color": "#d9a066", "field": "gva_ind_try_mn", "money": True,
     "year_field": "gdp_year", "source": "tuik_sdmx",
     "description": "Sanayi (madencilik, imalat, enerji) ve inşaat katma değeri, cari fiyatlarla (TÜİK Bölgesel Hesaplar)."},
    {"key": "culture", "label": "Kültür", "emoji": "🎭", "color": "#d58fd0", "field": "museum_visitors", "unit": "ziyaretçi",
     "year_field": "museum_year", "source": "tuik_sdmx",
     "description": "Müze ve ören yeri ziyaretçi sayısı (TÜİK Kültür İstatistikleri)."},
]

# Wikidata sayımlarıyla dolan göstergeler.
WIKIDATA_YIELDS = [
    {"key": "science", "label": "Bilim", "emoji": "🔬", "color": "#7fd1c0", "field": "universities", "unit": "üniversite",
     "source": "wikidata_culture",
     "description": "Üniversite sayısı (Wikidata'da koordinatı olan kayıtlar; gerçek sayının altında olabilir)."},
    {"key": "faith", "label": "İnanç", "emoji": "🕌", "color": "#8fc3e8", "field": "historic_worship", "unit": "yapı",
     "source": "wikidata_culture",
     "description": "1900 öncesi yapılmış cami, kilise, sinagog ve manastır sayısı (Wikidata'da kayıtlı olanlar)."},
]

# Planlanan verimler: arayüzde "yakında" olarak görünür (docs/ROADMAP.md).
PLANNED_YIELDS = [
    {"key": "food", "label": "Yiyecek", "emoji": "🌾", "note": "Tarım istihdamı / bitkisel üretim (TÜİK)"},
    {"key": "production", "label": "Üretim", "emoji": "⚙️", "note": "Sanayi + inşaat istihdamı (SGK / TÜİK)"},
    {"key": "science", "label": "Bilim", "emoji": "🔬", "note": "Ar-Ge harcaması, üniversite, patent (TÜİK, YÖK, TÜRKPATENT)"},
    {"key": "culture", "label": "Kültür", "emoji": "🎭", "note": "Müze ziyaretçisi, tescilli kültür varlığı (Kültür ve Turizm Bak.)"},
    {"key": "faith", "label": "İnanç", "emoji": "🕌", "note": "Tarihî ibadet yapıları (Vakıflar Gn. Md.)"},
]

LENSES = [
    {"id": "region", "group": "people", "name": "Bölgeler", "emoji": "🧭", "scope": "province", "field": "region",
     "kind": "category", "source": None,
     "description": "Türkiye'nin 7 coğrafi bölgesi (1941 Birinci Coğrafya Kongresi). İller bölgelerine göre boyanır."},
    {"id": "population", "group": "people", "name": "Nüfus", "emoji": "👥", "scope": "province", "field": "population",
     "kind": "sequential", "scale": "log", "unit": "kişi", "format": "int", "ramp": "people",
     "source": "eurostat_population", "time": "population", "description": "İlin toplam nüfusu (ADNKS, yıl sonu)."},
    {"id": "density", "group": "people", "name": "Yoğunluk", "emoji": "🏙️", "scope": "province", "field": "density",
     "kind": "sequential", "scale": "log", "unit": "kişi / km²", "format": "int", "ramp": "people",
     "source": "eurostat_population", "time": "density",
     "description": "Nüfus (ADNKS) bölü il yüzölçümü (geoBoundaries sınırından, küresel alan)."},
    {"id": "gdp_pc", "group": "economy", "name": "Kişi başı GSYH", "emoji": "💵", "scope": "province",
     "field": "gdp_pc_try", "kind": "sequential", "scale": "linear", "unit": "kişi başı", "format": "money",
     "money": "per_capita", "ramp": "gold", "source": "eurostat_gdp", "time": "gdp_pc_try",
     "description": "İl kişi başı GSYH (TÜİK Bölgesel Hesaplar), üst bardan seçilen para biriminde; kur ve altın için yıllık ortalama (TCMB EVDS)."},
    {"id": "gdp", "group": "economy", "name": "GSYH", "emoji": "💰", "scope": "province", "field": "gdp_try_mn",
     "kind": "sequential", "scale": "log", "unit": "toplam", "format": "money", "money": "total", "ramp": "gold",
     "source": "eurostat_gdp", "time": "gdp_try_mn",
     "description": "İl GSYH (TÜİK Bölgesel Hesaplar), seçilen para biriminde. TL'de renkler her yılın kendi dağılımına göredir (enflasyon); dolar, euro ve altında yıllar karşılaştırılabilir."},
    {"id": "pop_change", "group": "people", "name": "Nüfus değişimi", "emoji": "📈", "scope": "province",
     "field": "population", "kind": "diverging", "scale": "linear", "unit": "%", "format": "pct", "ramp": "diverging",
     "source": "eurostat_population", "time": "pop_change",
     "description": "Seçili yıldaki nüfusun 2007'ye (ADNKS'nin ilk yılı) göre değişimi."},
    {"id": "district_density", "group": "people", "name": "İlçe yoğunluğu", "emoji": "🏘️", "scope": "cell", "field": "district_density",
     "kind": "sequential", "scale": "log", "unit": "kişi / km²", "format": "int", "ramp": "people", "source": "tuik_sdmx",
     "description": "Her altıgen, düştüğü ilçenin nüfus yoğunluğuyla boyanır (TÜİK ADNKS ilçe nüfusu ÷ geoBoundaries ilçe alanı)."},
    {"id": "diaspora", "group": "people", "name": "Memleket bağları", "emoji": "🧳", "scope": "province", "field": "diaspora_share",
     "kind": "sequential", "scale": "linear", "unit": "%", "format": "share", "ramp": "diverging", "source": "tuik_sdmx", "overlay": "registry",
     "description": "İlin nüfusuna kayıtlı olanların başka illerde yaşayan payı (TÜİK). İl seçince en çok hemşehrinin yaşadığı iller oklarla gösterilir."},
    {"id": "birthplace", "group": "people", "name": "Göç (doğum yeri)", "emoji": "🧭", "scope": "province",
     "field": "born_away_share", "kind": "sequential", "scale": "linear", "unit": "%", "format": "share", "ramp": "people",
     "source": "tuik_sdmx", "overlay": "birthplace",
     "description": "İlde doğanların bugün başka illerde yaşayan payı (TÜİK, doğum ili × ikamet ili): ömür boyu iller arası göç. "
                    "Bir il seçince orada doğanların en çok yaşadığı illere oklar çizilir."},
    {"id": "native", "group": "people", "name": "Yerlilik", "emoji": "🏡", "scope": "province", "field": "native_share",
     "kind": "sequential", "scale": "linear", "unit": "%", "format": "share", "ramp": "forest", "source": "tuik_sdmx",
     "description": "İlde yaşayanların o ilin nüfusuna kayıtlı olan payı (TÜİK). Düşük değer çok göç almış ili gösterir."},
    {"id": "hdi", "group": "people", "name": "İnsani gelişme", "emoji": "🎓", "scope": "province", "field": "hdi",
     "kind": "sequential", "scale": "linear", "unit": "endeks", "format": "dec3", "ramp": "people", "source": "tuik_sdmx",
     "description": "İnsani Gelişme Endeksi: eğitim, gelir ve yaşam beklentisi alt endekslerinin bileşimi (TÜİK, il düzeyi)."},
    {"id": "infant", "group": "people", "name": "Bebek ölümü", "emoji": "🍼", "scope": "province", "field": "infant_mortality",
     "kind": "sequential", "scale": "linear", "unit": "‰", "format": "dec1", "ramp": "built", "source": "tuik_sdmx",
     "description": "Bebek ölüm hızı: bin canlı doğumda bir yaşını doldurmadan ölen bebek sayısı (TÜİK Ölüm İstatistikleri)."},
    {"id": "beds", "group": "people", "name": "Hastane yatağı", "emoji": "🏥", "scope": "province", "field": "beds_per_10k",
     "kind": "sequential", "scale": "linear", "unit": "yatak / 10 bin kişi", "format": "dec1", "ramp": "people",
     "source": "saglik_yilligi",
     "description": "10.000 kişiye düşen hastane yatağı (yoğun bakım hariç; Sağlık Bakanlığı Sağlık İstatistikleri Yıllığı). "
                    "Büyük hastanelerin bulunduğu iller komşu illere de hizmet verir."},
    {"id": "physicians", "group": "people", "name": "Hekim", "emoji": "🩺", "scope": "province", "field": "physicians_per_100k",
     "kind": "sequential", "scale": "linear", "unit": "hekim / 100 bin kişi", "format": "dec1", "ramp": "people",
     "source": "saglik_yilligi",
     "description": "100.000 kişiye düşen hekim (uzman, pratisyen ve asistan; Sağlık Bakanlığı yıllığı, nüfus TÜİK aynı yıl)."},
    {"id": "fertility", "group": "people", "name": "Doğurganlık", "emoji": "👶", "scope": "province", "field": "fertility",
     "kind": "sequential", "scale": "linear", "unit": "çocuk", "format": "dec2", "ramp": "people", "source": "tuik_sdmx",
     "description": "Toplam doğurganlık hızı: bir kadının doğurganlık çağı boyunca doğurması beklenen ortalama çocuk sayısı "
                    "(TÜİK Doğum İstatistikleri). Nüfusun kendini yenilemesi için yaklaşık 2,1 gerekir."},
    {"id": "median_age", "group": "people", "name": "Medyan yaş", "emoji": "🧓", "scope": "province", "field": "median_age",
     "kind": "sequential", "scale": "linear", "unit": "yaş", "format": "dec1", "ramp": "built", "source": "tuik_sdmx",
     "description": "Ortanca yaş: nüfusu yaşa göre iki eşit parçaya bölen yaş (TÜİK ADNKS)."},
    {"id": "agri", "group": "economy", "name": "Tarım (Yiyecek)", "emoji": "🌾", "scope": "province", "field": "gva_agri_try_mn",
     "kind": "sequential", "scale": "log", "unit": "toplam", "format": "money", "money": "total", "ramp": "crop",
     "source": "tuik_sdmx", "time": "gva_agri_try_mn",
     "description": "Tarım, ormancılık ve balıkçılık katma değeri (TÜİK Bölgesel Hesaplar), seçilen para biriminde."},
    {"id": "industry", "group": "economy", "name": "Sanayi (Üretim)", "emoji": "⚙️", "scope": "province", "field": "gva_ind_try_mn",
     "kind": "sequential", "scale": "log", "unit": "toplam", "format": "money", "money": "total", "ramp": "built",
     "source": "tuik_sdmx", "time": "gva_ind_try_mn",
     "description": "Sanayi (madencilik, imalat, enerji) ve inşaat katma değeri (TÜİK Bölgesel Hesaplar), seçilen para biriminde."},
    {"id": "exports", "group": "economy", "name": "İhracat", "emoji": "🚢", "scope": "province", "field": "exports_try_mn",
     "kind": "sequential", "scale": "log", "unit": "toplam", "format": "money", "money": "total", "ramp": "gold", "source": "tim_exports", "time": "exports_try_mn",
     "description": "İl ihracatı (TİM, 2019'dan beri; dolar değerleri o yılın ortalama kuruyla çevrilir). Firmanın kanuni merkezinin "
                    "bulunduğu ile yazılır: genel merkezlerin toplandığı iller, özellikle İstanbul, üretimin yapıldığı yerden "
                    "büyük görünür. İl dağılımı Türkiye toplam ihracatının bir kısmını kapsar."},
    {"id": "tourism", "group": "economy", "name": "Turizm", "emoji": "🏨", "scope": "province", "field": "tourism_nights",
     "kind": "sequential", "scale": "log", "unit": "geceleme", "format": "int", "ramp": "people", "source": "ktb_konaklama",
     "description": "Konaklama tesislerinde yıllık geceleme sayısı (Kültür ve Turizm Bakanlığı, Bakanlık belgeli tesisler; "
                    "belediye belgeli tesisler dahil değil). İl panelinde yabancı payı ve doluluk."},
    {"id": "agri_share", "group": "economy", "name": "Tarımın payı", "emoji": "🚜", "scope": "province", "field": "agri_share",
     "kind": "sequential", "scale": "linear", "unit": "%", "format": "share", "ramp": "crop", "source": "tuik_sdmx",
     "description": "Tarımın il katma değeri içindeki payı (TÜİK, son yıl)."},
    {"id": "ind_share", "group": "economy", "name": "Sanayinin payı", "emoji": "🏭", "scope": "province", "field": "ind_share",
     "kind": "sequential", "scale": "linear", "unit": "%", "format": "share", "ramp": "built", "source": "tuik_sdmx",
     "description": "Sanayi ve inşaatın il katma değeri içindeki payı (TÜİK, son yıl)."},
    {"id": "museum_visitors", "group": "culture", "name": "Müze ziyaretçisi", "emoji": "🎭", "scope": "province",
     "field": "museum_visitors", "kind": "sequential", "scale": "log", "unit": "ziyaretçi", "format": "int", "ramp": "gold",
     "source": "tuik_sdmx", "time": "museum_visitors_series",
     "description": "Müze ve ören yeri ziyaretçi sayısı (TÜİK Kültür İstatistikleri). Pandemi yılları (2020-21) belirgin düşüştür."},
    {"id": "museums", "group": "culture", "name": "Müze sayısı", "emoji": "🏛️", "scope": "province", "field": "museums",
     "kind": "sequential", "scale": "sqrt", "unit": "müze", "format": "int", "ramp": "gold", "source": "tuik_sdmx",
     "description": "Bakanlığa bağlı, özel ve Millî Saraylar müzeleri toplamı (TÜİK)."},
    {"id": "universities", "group": "culture", "name": "Üniversiteler", "emoji": "🎓", "scope": "province", "field": "universities",
     "kind": "sequential", "scale": "sqrt", "unit": "üniversite", "format": "int", "ramp": "people", "source": "wikidata_culture",
     "description": "İldeki üniversite sayısı (Wikidata; koordinatı olmayan kayıtlar eksik)."},
    {"id": "heritage", "group": "culture", "name": "Tarihî miras", "emoji": "🏺", "scope": "province", "field": "heritage_sites",
     "kind": "sequential", "scale": "sqrt", "unit": "yer", "format": "int", "ramp": "gold", "source": "wikidata_culture",
     "description": "UNESCO alanları, antik kentler ve 1900 öncesi ibadet yerlerinin toplamı (UNESCO, Wikidata)."},
    {"id": "drive", "group": "transport", "name": "Sürüş süresi", "emoji": "🚙", "scope": "province", "field": "drive_ankara_min",
     "kind": "sequential", "scale": "linear", "unit": "", "format": "duration", "ramp": "fault", "dynamic": "drive",
     "source": "osrm", "description": "İl merkezleri arası karayolu sürüş süresi (OSRM, OpenStreetMap). Seçili il varsa ondan, yoksa Ankara'dan."},
    {"id": "airport_passengers", "group": "transport", "name": "Havalimanı yolcusu", "emoji": "✈️", "scope": "province",
     "field": "airport_passengers", "kind": "sequential", "scale": "sqrt", "unit": "yolcu", "format": "int", "ramp": "people",
     "source": "dhmi", "description": "İldeki havalimanlarının toplam yolcusu (DHMİ, en güncel kümülatif dönem, kesin olmayan)."},
    {"id": "power", "group": "economy", "name": "Kurulu güç", "emoji": "⚡", "scope": "province", "field": "power_mw",
     "kind": "sequential", "scale": "sqrt", "unit": "MW", "format": "int", "ramp": "gold", "source": "osm_overpass",
     "description": "İldeki santrallerin toplam elektrik gücü (OpenStreetMap; kapasitesi girilmemiş santraller sayılmaz, inşaat hâlindekiler dahil olabilir)."},
    {"id": "renewable", "group": "economy", "name": "Yenilenebilir payı", "emoji": "🌱", "scope": "province", "field": "renewable_share",
     "kind": "sequential", "scale": "linear", "unit": "%", "format": "share", "ramp": "forest", "source": "osm_overpass",
     "description": "Kurulu gücün hidroelektrik, rüzgâr, güneş, jeotermal ve biyokütleden gelen payı (OpenStreetMap)."},
    {"id": "techparks", "group": "culture", "name": "Teknoparklar", "emoji": "🧪", "scope": "province", "field": "tech_parks",
     "kind": "sequential", "scale": "sqrt", "unit": "teknopark", "format": "int", "ramp": "people", "source": "osm_overpass",
     "description": "İldeki teknopark/teknokent sayısı (OpenStreetMap adlarından; yakın binalar birleştirildi)."},
    {"id": "geo_indications", "group": "culture", "name": "Coğrafi işaretler", "emoji": "🏷️", "scope": "province",
     "field": "geo_indications", "kind": "sequential", "scale": "sqrt", "unit": "ürün", "format": "int", "ramp": "crop",
     "source": "turkpatent_ci",
     "description": "İlin tescilli coğrafi işaretli ürün sayısı: menşe adı, mahreç işareti ve geleneksel ürün adları "
                    "(TÜRKPATENT). Antep baklavası, Malatya kayısısı, Rize çayı gibi yöresel ürünler; il panelinde örnekler."},
    {"id": "school_life", "group": "culture", "name": "Okullaşma süresi", "emoji": "🏫", "scope": "province", "field": "school_life",
     "kind": "sequential", "scale": "linear", "unit": "yıl", "format": "dec1", "ramp": "people", "source": "tuik_sdmx",
     "description": "Beklenen okullaşma süresi: bugünkü okullaşma oranları sürerse bir çocuğun ilkokuldan yükseköğretime "
                    "kadar okulda geçirmesi beklenen yıl (TÜİK, ISCED 1-8)."},
    {"id": "brain_drain", "group": "culture", "name": "Beyin göçü", "emoji": "✈️", "scope": "province", "field": "brain_drain",
     "kind": "sequential", "scale": "linear", "unit": "%", "format": "share", "ramp": "built", "source": "tuik_sdmx",
     "description": "Yükseköğretim mezunlarından yurt dışına göç edenlerin oranı (TÜİK; her yıl on yıllık bir mezun grubu izlenir, ör. 2025 için 2010-2019 mezunları)."},
    {"id": "vehicles", "group": "transport", "name": "Araç sahipliği", "emoji": "🚗", "scope": "province", "field": "vehicles_per_1000",
     "kind": "sequential", "scale": "linear", "unit": "araç / 1000 kişi", "format": "int", "ramp": "people", "source": "tuik_sdmx",
     "description": "Trafiğe kayıtlı motorlu kara taşıtı sayısı, bin kişi başına (TÜİK, son ay)."},
    {"id": "forest", "group": "land", "name": "Orman", "emoji": "🌲", "scope": "cell", "field": "cover_pct.forest",
     "kind": "sequential", "scale": "linear", "unit": "%", "format": "int", "ramp": "forest", "source": "esa_worldcover",
     "description": "Altıgenin ağaç örtüsüyle kaplı payı (ESA WorldCover 2021, su hariç)."},
    {"id": "crop", "group": "land", "name": "Tarım", "emoji": "🌾", "scope": "cell", "field": "cover_pct.crop",
     "kind": "sequential", "scale": "linear", "unit": "%", "format": "int", "ramp": "crop", "source": "esa_worldcover",
     "description": "Altıgenin ekili tarım arazisi payı (ESA WorldCover 2021, su hariç)."},
    {"id": "built", "group": "land", "name": "Yapılaşma", "emoji": "🏘️", "scope": "cell", "field": "cover_pct.built",
     "kind": "sequential", "scale": "sqrt", "unit": "%", "format": "int", "ramp": "built", "source": "esa_worldcover",
     "description": "Altıgenin bina, yol ve diğer yapay yüzeylerle kaplı payı (ESA WorldCover 2021)."},
    {"id": "climate_temp", "group": "climate", "name": "Sıcaklık", "emoji": "🌡️", "scope": "province", "field": "climate_temp",
     "kind": "sequential", "scale": "linear", "unit": "°C", "format": "dec1", "ramp": "temperature", "source": "nasa_power",
     "description": "Yıllık ortalama sıcaklık, 1991–2020 (NASA POWER, il merkezinin ~50 km'lik ızgara hücresi)."},
    {"id": "climate_prec", "group": "climate", "name": "Yağış", "emoji": "🌧️", "scope": "province", "field": "climate_prec",
     "kind": "sequential", "scale": "sqrt", "unit": "mm / yıl", "format": "int", "ramp": "rain", "source": "nasa_power",
     "description": "Yıllık toplam yağış, 1991–2020 ortalaması (NASA POWER, il merkezi)."},
    {"id": "climate_jan", "group": "climate", "name": "Ocak", "emoji": "❄️", "scope": "province", "field": "climate_jan",
     "kind": "sequential", "scale": "linear", "unit": "°C", "format": "dec1", "ramp": "temperature", "source": "nasa_power",
     "description": "Ocak ayı ortalama sıcaklığı, 1991–2020 (NASA POWER, il merkezi)."},
    {"id": "climate_jul", "group": "climate", "name": "Temmuz", "emoji": "☀️", "scope": "province", "field": "climate_jul",
     "kind": "sequential", "scale": "linear", "unit": "°C", "format": "dec1", "ramp": "temperature", "source": "nasa_power",
     "description": "Temmuz ayı ortalama sıcaklığı, 1991–2020 (NASA POWER, il merkezi)."},
    {"id": "climate_frost", "group": "climate", "name": "Don günü", "emoji": "🧊", "scope": "province", "field": "climate_frost_days",
     "kind": "sequential", "scale": "linear", "unit": "gün / yıl", "format": "int", "ramp": "rain", "source": "nasa_power",
     "description": "En düşük sıcaklığın 0 °C'nin altına indiği gün sayısı, yıllık ortalama (1991–2020, NASA POWER)."},
    {"id": "quake", "group": "hazard", "name": "Deprem", "emoji": "⚠️", "scope": "cell", "field": "quake_mw",
     "kind": "sequential", "scale": "linear", "unit": "eşdeğer büyüklük (Mw)", "format": "mw", "ramp": "quake", "source": "usgs_comcat",
     "overlay": "quakes",
     "description": "1900'den beri M≥4,5 depremlerin altıgen çevresinde (30 km) açığa çıkardığı toplam enerji, tek bir depremin büyüklüğü olarak. Resmî tehlike haritası değildir (bkz. AFAD TDTH)."},
    {"id": "hazard", "group": "hazard", "name": "Deprem tehlikesi", "emoji": "📈", "scope": "cell", "field": "hazard_pga",
     "kind": "sequential", "scale": "linear", "unit": "g", "format": "dec2", "ramp": "quake", "source": "eshm20",
     "overlay": "faults",
     "description": "50 yılda %10 olasılıkla aşılması beklenen en büyük yer ivmesi (PGA, 475 yıllık dönüş periyodu, kaya zemin; "
                    "2020 Avrupa Deprem Tehlike Modeli ESHM20). Türkiye'nin resmî haritası AFAD Türkiye Deprem Tehlike "
                    "Haritası'dır (TDTH); bina tasarımında o kullanılır."},
    {"id": "fault", "group": "hazard", "name": "Diri fay", "emoji": "〰️", "scope": "cell", "field": "fault_km",
     "kind": "sequential", "scale": "sqrt", "unit": "km", "format": "int", "ramp": "fault", "source": "gem_faults",
     "overlay": "faults",
     "description": "Altıgenden en yakın diri fay izine uzaklık (GEM Global Active Faults, altıgen adımıyla ~12 km çözünürlük)."},
    {"id": "fire_cells", "group": "hazard", "name": "Yangınlar", "emoji": "🔥", "scope": "cell", "field": "burned_ha",
     "kind": "sequential", "scale": "sqrt", "unit": "ha", "format": "int", "ramp": "quake", "source": "effis",
     "description": "2016'dan bu yana altıgende yanan toplam alan (Copernicus EFFIS). Orman ve makinin yanında tarım/mera yangınları (anız yakma) da dahildir."},
    {"id": "burned", "group": "hazard", "name": "Yanan alan", "emoji": "🚒", "scope": "province", "field": "burned_ha",
     "kind": "sequential", "scale": "sqrt", "unit": "ha", "format": "int", "ramp": "quake", "source": "effis", "time": "burned_ha",
     "description": "İlde yıl içinde yanan alan (Copernicus EFFIS; orman, maki ve tarım/mera yangınları). Son yıl içinde bulunulan sezondur."},
    {"id": "elevation", "group": "land", "name": "Rakım", "emoji": "⛰️", "scope": "cell", "field": "elev",
     "kind": "sequential", "scale": "linear", "unit": "m", "format": "int", "ramp": "elevation",
     "source": "terrain_tiles", "description": "Altıgenin ortalama kara rakımı (AWS Terrain Tiles, ~1 km örnekler)."},
    {"id": "relief", "group": "land", "name": "Engebe", "emoji": "🏔️", "scope": "cell", "field": "relief",
     "kind": "sequential", "scale": "sqrt", "unit": "m (std. sapma)", "format": "int", "ramp": "relief",
     "source": "terrain_tiles", "description": "Altıgen içindeki rakımın standart sapması: arazinin ne kadar kırıklı olduğu."},
]

LENS_GROUPS = [{"id": "people", "name": "Halk", "emoji": "👥"}, {"id": "economy", "name": "Ekonomi", "emoji": "💰"},
               {"id": "culture", "name": "Kültür ve eğitim", "emoji": "🎭"},
               {"id": "land", "name": "Doğa", "emoji": "🌿"}, {"id": "climate", "name": "İklim", "emoji": "🌡️"},
               {"id": "transport", "name": "Ulaşım", "emoji": "🛣️"}, {"id": "hazard", "name": "Afet", "emoji": "⚠️"}]


def nation_json(cfg: dict, provinces: list[dict], world: dict, stats: dict) -> dict:
    land_cells = sum(1 for w, o in zip(world["water"], world["owner"]) if w == 0 and o >= 0)
    nat, yp, yg = stats["national"], stats["latest_pop"], stats["latest_gdp"]
    regions = [{**r} for r in cfg["regions"]]
    extra, yields = {}, list(YIELDS)
    if stats.get("source") == "tuik":
        extra = {f"gva_{k}_try_mn": round(nat[f"gva_{k}_try_mn"][yg], 1) for k in ("agri", "ind", "serv")}
        extra["museum_visitors"] = sum(p["museum_visitors"] for p in provinces)
        extra["museum_year"] = provinces[0]["museum_year"]
        yields = [{**y, "description": y["description"].replace("TÜİK verisi, Eurostat üzerinden", "TÜİK SDMX").replace(", Eurostat üzerinden", "")}
                  for y in yields] + TUIK_YIELDS
    for y in WIKIDATA_YIELDS:
        if all(y["field"] in p for p in provinces):
            extra[y["field"]] = sum(p[y["field"]] for p in provinces)
            yields.append(y)
    for r in regions:
        members = [p for p in provinces if p["region"] == r["id"]]
        r["provinces"] = len(members)
        r["population"] = sum(p["population"] for p in members)
    return {
        "name": cfg["map"]["name"],
        "population": int(nat["population"][yp]),
        "population_year": yp,
        "area_km2": round(sum(p["area_km2"] for p in provinces)),
        "gdp_try_mn": round(nat["gdp_try_mn"][yg], 1),
        "gdp_eur_mn": round(nat["gdp_eur_mn"][yg], 1),
        "gdp_pc_eur": round(nat["gdp_pc_eur"][yg]),
        "gdp_year": yg,
        "data_source": stats.get("source", "eurostat"),
        "provinces": len(provinces),
        "land_cells": land_cells,
        **extra,
        "yields": yields,
        "planned_yields": [y for y in PLANNED_YIELDS if y["key"] not in {t["key"] for t in yields}],
        "regions": regions,
    }


def lenses_json(provinces: list[dict], world: dict) -> dict:
    """Verisi olan katmanlar (ör. TÜİK anahtarı yoksa TÜİK'e özgü katmanlar düşer)."""
    def has(lens):
        if lens["scope"] == "province":
            return all(p.get(lens["field"]) is not None for p in provinces)
        head = lens["field"].split(".")[0]
        return head in world
    return {"groups": LENS_GROUPS, "lenses": [lens for lens in LENSES if has(lens)]}


def sources_json(catalog: dict, provenance: dict[str, list[dict]]) -> list[dict]:
    out = []
    for sid, src in catalog.items():
        files = provenance.get(sid, [])
        entry = {k: src[k] for k in ("title", "publisher", "homepage", "license", "vintage", "used_for") if k in src}
        entry = {"id": sid, **entry, "file_count": len(files), "bytes": sum(f["bytes"] for f in files)}
        # Rakım karoları onlarca dosya: künyeye ilk birkaçı yeter, toplamlar yukarıda.
        entry["files"] = files if len(files) <= 5 else files[:3] + [{"note": f"… ve {len(files) - 3} dosya daha"}]
        out.append(entry)
    return out


def per_capita_try(stats: dict) -> dict:
    """Kişi başı GSYH (TL) serisi: GSYH ÷ yıllık ortalama nüfus; nüfusun olmadığı yıllarda Eurostat'ın kişi başı
    euro değeri × (TL GSYH ÷ euro GSYH)."""
    def series(gdp_try, gdp_eur, pc_eur, pop):
        out = {}
        for y, g in gdp_try.items():
            if y - 1 in pop and y in pop:
                out[y] = g * 1e6 / ((pop[y - 1] + pop[y]) / 2)
            elif y in pc_eur and gdp_eur.get(y):
                out[y] = pc_eur[y] * g / gdp_eur[y]
        return out

    by_plate = {plate: series(stats["gdp_try_mn"][plate], stats["gdp_eur_mn"][plate], stats["gdp_pc_eur"][plate],
                              stats["population"][plate]) for plate in stats["gdp_try_mn"]}
    nat = stats["national"]
    return {"by_plate": by_plate,
            "national": series(nat["gdp_try_mn"], nat["gdp_eur_mn"], nat["gdp_pc_eur"], nat["population"])}


def timeseries_json(provinces: list[dict], stats: dict, rates: dict | None = None) -> dict:
    """Zaman makinesi serileri: her alan için {years, values: [il][yıl], national: [yıl]} (il sırası provinces.json)."""
    out = {"note": "Nüfus yılı ADNKS yıl sonudur (Eurostat 1 Ocak Y = ADNKS Y-1). GSYH cari fiyatlarla."}
    if "gdp_pc_try" not in stats:
        pc = per_capita_try(stats)
        stats = {**stats, "gdp_pc_try": pc["by_plate"], "national": {**stats["national"], "gdp_pc_try": pc["national"]}}
    keys = ["population", "gdp_try_mn", "gdp_eur_mn", "gdp_pc_eur", "gdp_pc_try"]
    keys += [k for k in ("gva_agri_try_mn", "gva_ind_try_mn", "gva_serv_try_mn", "museum_visitors_series") if k in stats]
    for key in keys:
        series = stats[key]
        years = sorted(set.intersection(*(set(series[p["plate"]]) for p in provinces)))
        nat = stats["national"][key]
        digits = 0 if key in ("population", "gdp_pc_eur", "gdp_pc_try", "museum_visitors_series") else 1
        out[key] = {
            "years": years,
            "values": [[round(series[p["plate"]][y], digits) for y in years] for p in provinces],
            "national": [round(nat[y], digits) if y in nat else None for y in years],
        }
    if rates:
        out["rates"] = rates
    return out
