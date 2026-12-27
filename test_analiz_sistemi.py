"""
PyTest ve unittest uyumlu test paketi (TC-01 - TC-05)
Çalıştırma:
  pytest -v test_analiz_sistemi.py
  veya
  python3 -m unittest -v test_analiz_sistemi.py
"""

import os
import tempfile
import unittest
import pandas as pd

from analiz_sistemi import VeriYoneticisi, AnalizMotoru, Gorsellestirici

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "data", "tuik_cinsiyet_gostergeleri_2025.csv")
UCRET_PATH = os.path.join(BASE_DIR, "data", "tuik_ucret_farki_2023.csv")


class TestCinsiyetAnalizSistemi(unittest.TestCase):
    """TC-01 ile TC-05 arasındaki birim, entegrasyon ve sistem testleri."""

    def test_tc01_gecerli_csv_yukleme(self) -> None:
        """TC-01 (Birim / Kara Kutu): Geçerli CSV dosyası yükleme ve şema doğrulama."""
        vy = VeriYoneticisi(CSV_PATH)
        yuklendi = vy.veri_yukle()
        self.assertTrue(yuklendi)
        self.assertTrue(vy.semayi_dogrula())
        self.assertEqual(len(vy.ham_veri), 16)

    def test_tc02_eksik_deger_temizleme(self) -> None:
        """TC-02 (Birim / Beyaz Kutu): Eksik ve mükerrer kayıtların temizlenmesi."""
        with tempfile.TemporaryDirectory() as tmpdir:
            ornek = os.path.join(tmpdir, "eksik.csv")
            df = pd.DataFrame([
                {"kategori": " Isgucu ", "gosterge": "Test A", "kadin_orani": 30.0, "erkek_orani": 70.0, "yil": "2024", "kaynak": "TUIK"},
                {"kategori": " Isgucu ", "gosterge": "Test A", "kadin_orani": 30.0, "erkek_orani": 70.0, "yil": "2024", "kaynak": "TUIK"},
                {"kategori": "Isgucu", "gosterge": "Test B", "kadin_orani": None, "erkek_orani": 60.0, "yil": "2024", "kaynak": "TUIK"},
            ])
            df.to_csv(ornek, index=False)
            vy = VeriYoneticisi(ornek)
            vy.veri_yukle()
            temiz = vy.eksik_deger_temizle()
            self.assertEqual(len(temiz), 1)
            self.assertEqual(temiz.loc[0, "kategori"], "Isgucu")

    def test_tc03_yanlis_veri_tipi_dogrulama(self) -> None:
        """TC-03 (Birim / Kara Kutu): Sayısal olmayan oran sütununda TypeError üretimi."""
        with tempfile.TemporaryDirectory() as tmpdir:
            hatali = os.path.join(tmpdir, "hatali.csv")
            df = pd.DataFrame([
                {"kategori": "Isgucu", "gosterge": "Bozuk", "kadin_orani": "abc", "erkek_orani": 50.0, "yil": "2024", "kaynak": "TUIK"}
            ])
            df.to_csv(hatali, index=False)
            vy = VeriYoneticisi(hatali)
            vy.veri_yukle()
            with self.assertRaises(TypeError):
                vy.semayi_dogrula()

    def test_tc04_oran_ve_ayrisma_indeksi(self) -> None:
        """TC-04 (Entegrasyon / Beyaz Kutu): Oran, ayrışma indeksi ve ücret farkı özeti."""
        vy = VeriYoneticisi(CSV_PATH)
        vy.veri_yukle()
        temiz = vy.eksik_deger_temizle()
        ucret_df = pd.read_csv(UCRET_PATH)

        am = AnalizMotoru(temiz)
        oranlar = am.cinsiyet_orani_hesapla()
        indeks = am.ayrisma_indeksi_hesapla()
        ucret = am.ucret_farki_ozetle(ucret_df)

        self.assertEqual(int(oranlar["kayit_sayisi"]), 16)
        self.assertAlmostEqual(oranlar["kadin_genel_ortalama"], 29.61, delta=0.05)
        self.assertAlmostEqual(oranlar["erkek_genel_ortalama"], 61.26, delta=0.05)
        self.assertAlmostEqual(indeks, 33.64, delta=0.01)
        self.assertAlmostEqual(ucret["yillik_fark_yuzde"], 7.80, delta=0.01)

    def test_tc05_grafik_ve_rapor_disa_aktarma(self) -> None:
        """TC-05 (Sistem / Kara Kutu): Uçtan uca grafik ve CSV rapor dışa aktarma."""
        vy = VeriYoneticisi(CSV_PATH)
        vy.veri_yukle()
        temiz = vy.eksik_deger_temizle()
        with tempfile.TemporaryDirectory() as tmpdir:
            gorsel = Gorsellestirici(tema="academic", cikti_dizini=tmpdir)
            grafik_yolu = gorsel.cubuk_grafik_ciz(temiz, "test_grafik.png")
            gorsel.tablo_kaydet(temiz, "test_ozet.csv")
            self.assertTrue(os.path.exists(grafik_yolu))
            self.assertGreater(os.path.getsize(grafik_yolu), 10000)
            self.assertTrue(os.path.exists(os.path.join(tmpdir, "test_ozet.csv")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
