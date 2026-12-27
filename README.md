# Meslek Seçimlerinde Cinsiyet Rolleri ve Etkileri

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/iremgoturler/Meslekse-imicinsiyet/blob/main/Meslek_Secimlerinde_Cinsiyet_Analizi.ipynb)

Marmara Üniversitesi — Bilgisayar Programcılığı  
**Araştırma Yöntem ve Teknikleri Dersi Final Projesi**

## Hazırlayan
- **Ad Soyad:** Fatma İrem Götürler
- **Öğrenci Numarası:** 361526036
- **Bölüm:** Bilgisayar Programcılığı
- **E-posta:** iremgoturler@gmail.com

## Proje Amacı
Bu proje, toplumsal cinsiyet rollerinin bireylerin meslek seçimleri ve iş gücü piyasasındaki konumları üzerindeki etkilerini kuramsal olarak inceler ve resmî TÜİK verileri üzerinde tekrarlanabilir, test edilebilir bir Python veri analiz sistemi sunar.

## Klasör ve Dosya Yapısı
```text
Meslekse-imicinsiyet/
├── analiz_sistemi.py                          # Ana analiz sistemi (VeriYoneticisi, AnalizMotoru, Gorsellestirici, TestKosucu)
├── test_analiz_sistemi.py                     # Otomatik test paketi (TC-01 – TC-05, pytest & unittest uyumlu)
├── Meslek_Secimlerinde_Cinsiyet_Analizi.ipynb # Google Colab / Jupyter analiz defteri
├── requirements.txt                           # Kullanılan Python kütüphaneleri
├── README.md                                  # Proje açıklaması ve kullanım talimatları
├── data/
│   ├── tuik_cinsiyet_gostergeleri_2025.csv    # TÜİK İstatistiklerle Kadın, 2025 (16 gösterge)
│   └── tuik_ucret_farki_2023.csv              # TÜİK Kazanç Yapısı İstatistikleri, 2023 (6 gösterge)
├── docs/
│   └── Makale.pdf                             # IEEE LaTeX formatında hazırlanmış final makalesi
└── outputs/
    ├── fig_istihdam_karar_alma.png            # İstihdam ve karar alma grafiği
    ├── fig_arge_ve_zaman.png                  # Ar-Ge, yarı zamanlı çalışma ve yoksulluk riski grafiği
    ├── ozet_gostergeler.csv                   # Üretilen özet istatistik tablosu
    ├── test_ekran_goruntusu.png               # Otomatik test konsol çıktısı görseli
    └── test_output.txt                        # unittest metin raporu
```

## Kullanılan Kütüphaneler
`requirements.txt`:
- `pandas>=2.0.0`
- `numpy>=1.24.0`
- `matplotlib>=3.7.0`
- `pytest>=7.4.0`

## Kurulum ve Çalıştırma
```bash
git clone https://github.com/iremgoturler/Meslekse-imicinsiyet.git
cd Meslekse-imicinsiyet
pip install -r requirements.txt

# Analiz sistemini çalıştır (grafikler ve özet CSV outputs/ içine üretilir)
python3 analiz_sistemi.py

# Otomatik testleri çalıştır (TC-01 – TC-05)
pytest -v test_analiz_sistemi.py
# veya Python standart test koşucusu ile:
python3 -m unittest -v test_analiz_sistemi.py
```

## Veri Kaynakları
- **TÜİK** — *İstatistiklerle Kadın, 2025* (Haber Bülteni, Sayı: 58272, 6 Mart 2026) — https://veriportali.tuik.gov.tr/tr/press/58272
- **TÜİK** — *Kazanç Yapısı İstatistikleri, 2023* (Haber Bülteni, Sayı: 53700, 25 Aralık 2024) — https://veriportali.tuik.gov.tr/tr/press/53700

## Temel Bulgular
- **16 göstergenin genel ortalaması:** Kadınlarda **%29,61**, erkeklerde **%61,26** (ortalama mutlak fark: **33,64 puan**).
- **3 yaş altında çocuğu olan 25–49 yaş istihdam oranı:** Kadınlarda **%26,9**, erkeklerde **%90,9**.
- **2023 yıllık ortalama brüt kazanç farkı:** Kadınlarda **289.720 TL**, erkeklerde **314.242 TL** (**%7,80** erkekler lehine).

## Örnek Çıktılar ve Test Sonuçları
### İstihdam ve Karar Alma Göstergeleri
![İstihdam ve Karar Alma Göstergeleri](outputs/fig_istihdam_karar_alma.png)

### Ar-Ge Personeli, Yarı Zamanlı Çalışma ve Yoksulluk Riski
![Ar-Ge ve Çalışma Biçimi](outputs/fig_arge_ve_zaman.png)

### Otomatik Yazılım Testleri (TC-01 – TC-05)
| ID | Test Türü / Yaklaşım | Senaryo | Durum |
| :--- | :--- | :--- | :--- |
| TC-01 | Birim / Kara Kutu | Geçerli CSV yükleme ve 6 sütunluk şema doğrulama | GEÇTİ |
| TC-02 | Birim / Beyaz Kutu | Eksik ve mükerrer kayıt temizleme, metin kırpma | GEÇTİ |
| TC-03 | Birim / Kara Kutu | Sayısal olmayan sütunda `TypeError` üretimi | GEÇTİ |
| TC-04 | Entegrasyon / Beyaz Kutu | Oran, ayrışma indeksi ve ücret farkı özeti | GEÇTİ |
| TC-05 | Sistem / Kara Kutu | Uçtan uca grafik ve CSV rapor dışa aktarma | GEÇTİ |

![Test Konsol Çıktısı](outputs/test_ekran_goruntusu.png)
