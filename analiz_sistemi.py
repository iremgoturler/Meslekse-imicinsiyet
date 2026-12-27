"""
Meslek Seçimlerinde Cinsiyet Rolleri ve Etkileri - Analiz Sistemi
Yazar: Fatma İrem Götürler (Marmara Üniversitesi, Bilgisayar Programcılığı, 361526036)
Bu modül, makaledeki Şekil 3 UML Sınıf Diyagramı ile birebir örtüşen sınıfları içerir:
  - VeriYoneticisi
  - AnalizMotoru
  - Gorsellestirici
  - TestKosucu
"""

from __future__ import annotations

import os
from typing import Dict, List, Optional
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


class VeriYoneticisi:
    """CSV veri setlerini yükleme, temizleme ve şema doğrulama işlemlerini yönetir."""

    GEREKLI_SUTUNLAR = [
        "kategori",
        "gosterge",
        "kadin_orani",
        "erkek_orani",
        "yil",
        "kaynak",
    ]

    def __init__(self, kaynak_yolu: str) -> None:
        self.kaynak_yolu: str = kaynak_yolu
        self.ham_veri: pd.DataFrame = pd.DataFrame()

    def veri_yukle(self) -> bool:
        """Belirtilen CSV dosyasını belleğe yükler."""
        if not os.path.exists(self.kaynak_yolu):
            raise FileNotFoundError(f"Veri dosyası bulunamadı: {self.kaynak_yolu}")
        self.ham_veri = pd.read_csv(self.kaynak_yolu, encoding="utf-8")
        return not self.ham_veri.empty

    def eksik_deger_temizle(self) -> pd.DataFrame:
        """Eksik ve mükerrer kayıtları temizler, metin sütunlarını normalize eder."""
        if self.ham_veri.empty:
            raise ValueError("Temizleme öncesinde veri yüklenmelidir.")
        temiz = self.ham_veri.copy()
        temiz = temiz.drop_duplicates().dropna(subset=["kadin_orani", "erkek_orani"])
        for col in ["kategori", "gosterge", "kaynak"]:
            if col in temiz.columns:
                temiz[col] = temiz[col].astype(str).str.strip()
        temiz["kadin_orani"] = pd.to_numeric(temiz["kadin_orani"], errors="raise")
        temiz["erkek_orani"] = pd.to_numeric(temiz["erkek_orani"], errors="raise")
        return temiz.reset_index(drop=True)

    def semayi_dogrula(self) -> bool:
        """Veri setinin gerekli sütunlara ve sayısal tiplere sahip olduğunu doğrular."""
        if self.ham_veri.empty:
            return False
        eksik_sutunlar = [s for s in self.GEREKLI_SUTUNLAR if s not in self.ham_veri.columns]
        if eksik_sutunlar:
            return False
        if not (
            pd.api.types.is_numeric_dtype(self.ham_veri["kadin_orani"])
            and pd.api.types.is_numeric_dtype(self.ham_veri["erkek_orani"])
        ):
            raise TypeError("Oran sütunları sayısal (float/int) olmalıdır.")
        return True


class AnalizMotoru:
    """Temizlenmiş veri üzerinden cinsiyet oranı, ayrışma ve ücret farkı hesaplar."""

    def __init__(self, temiz_veri: pd.DataFrame) -> None:
        self.temiz_veri: pd.DataFrame = temiz_veri.copy()
        self.metrikler: Dict[str, object] = {}

    def cinsiyet_orani_hesapla(self) -> Dict[str, float]:
        """Kategori ve genel ortalama kadın/erkek oranlarını hesaplar."""
        kadin_ort = float(self.temiz_veri["kadin_orani"].mean())
        erkek_ort = float(self.temiz_veri["erkek_orani"].mean())
        oran_sonuc = {
            "kayit_sayisi": float(len(self.temiz_veri)),
            "kadin_genel_ortalama": round(kadin_ort, 2),
            "erkek_genel_ortalama": round(erkek_ort, 2),
            "ortalama_puan_farki": round(erkek_ort - kadin_ort, 2),
        }
        self.metrikler["cinsiyet_oranlari"] = oran_sonuc
        return oran_sonuc

    def ayrisma_indeksi_hesapla(self) -> float:
        """
        Ortalama mutlak cinsiyet temsil açığını (puan) hesaplar.
        0 değeri tam eşitliği, yüksek değer daha derin ayrışmayı gösterir.
        """
        farklar = np.abs(
            self.temiz_veri["erkek_orani"].to_numpy()
            - self.temiz_veri["kadin_orani"].to_numpy()
        )
        indeks = round(float(np.mean(farklar)), 2)
        self.metrikler["ayrisma_indeksi"] = indeks
        return indeks

    def ucret_farki_ozetle(self, ucret_df: pd.DataFrame) -> Dict[str, float]:
        """TÜİK kazanç yapısı verisinden temel ücret farkı özetini üretir."""
        ozet = {
            "yillik_kadin_tl": float(
                ucret_df.loc[ucret_df["gosterge"].str.contains("Yillik"), "kadin_deger"].iloc[0]
            ),
            "yillik_erkek_tl": float(
                ucret_df.loc[ucret_df["gosterge"].str.contains("Yillik"), "erkek_deger"].iloc[0]
            ),
            "yillik_fark_yuzde": float(
                ucret_df.loc[ucret_df["gosterge"].str.contains("Yillik"), "fark_yuzde"].iloc[0]
            ),
            "en_yuksek_fark_yuzde": float(ucret_df["fark_yuzde"].max()),
            "en_dusuk_fark_yuzde": float(ucret_df["fark_yuzde"].min()),
        }
        self.metrikler["ucret_ozeti"] = ozet
        return ozet


class Gorsellestirici:
    """Analiz çıktılarından yüksek çözünürlüklü grafikler ve özet tablolar üretir."""

    def __init__(self, tema: str = "academic", cikti_dizini: str = "outputs") -> None:
        self.tema: str = tema
        self.cikti_dizini: str = cikti_dizini
        os.makedirs(self.cikti_dizini, exist_ok=True)
        plt.rcParams["font.family"] = "DejaVu Sans"
        plt.rcParams["axes.unicode_minus"] = False

    def cubuk_grafik_ciz(self, df: pd.DataFrame, dosya_adi: str) -> str:
        """Seçilmiş göstergeler için kadın-erkek karşılaştırmalı yatay çubuk grafik çizer."""
        etiket_haritasi = {
            "Isgucune Katilma Orani (15+ yas)": "İşgücüne Katılma (15+)",
            "Istihdam Orani (15+ yas)": "İstihdam Oranı (15+)",
            "3 Yas Alti Cocuklu Istihdam (25-49 yas)": "3 Yaş Altı Çocuklu İstihdam",
            "Ust ve Orta Duzey Yonetici": "Üst/Orta Düzey Yönetici",
            "BIST 50 Yonetim Kurulu Uyesi": "BİST 50 Yönetim Kurulu",
            "Buyukelci Orani": "Büyükelçi Oranı",
            "TBMM Milletvekili Orani": "TBMM Milletvekili",
            "Profesor Kadrolari": "Profesör Kadroları",
            "Docent Kadrolari": "Doçent Kadroları",
            "Ar-Ge Personeli (TZE - Toplam)": "Ar-Ge Personeli (Toplam)",
        }
        alt = df[df["gosterge"].isin(etiket_haritasi.keys())].copy()
        alt["etiket"] = alt["gosterge"].map(etiket_haritasi)
        alt = alt.iloc[::-1].reset_index(drop=True)

        y = np.arange(len(alt))
        h = 0.38
        fig, ax = plt.subplots(figsize=(9.2, 5.3), dpi=300)
        bars_k = ax.barh(y - h / 2, alt["kadin_orani"], h, label="Kadın (%)", color="#2B6CB0")
        bars_e = ax.barh(y + h / 2, alt["erkek_orani"], h, label="Erkek (%)", color="#C53030")

        for b in bars_k:
            w = b.get_width()
            ax.text(w + 0.8, b.get_y() + b.get_height() / 2, f"%{w:.1f}".replace(".", ","), va="center", fontsize=7.5, color="#1A365D")
        for b in bars_e:
            w = b.get_width()
            ax.text(w + 0.8, b.get_y() + b.get_height() / 2, f"%{w:.1f}".replace(".", ","), va="center", fontsize=7.5, color="#742A2A")

        ax.set_yticks(y)
        ax.set_yticklabels(alt["etiket"], fontsize=8.8)
        ax.set_xlim(0, 105)
        ax.set_xlabel("Oran (%)", fontsize=9.5, fontweight="bold")
        ax.set_title("Türkiye'de Cinsiyete Göre İstihdam ve Karar Alma Göstergeleri (TÜİK 2025)", fontsize=10.5, fontweight="bold", pad=10)
        ax.legend(loc="lower right", frameon=True, fontsize=8.5)
        ax.grid(axis="x", linestyle="--", alpha=0.45)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        plt.tight_layout()

        hedef = os.path.join(self.cikti_dizini, dosya_adi)
        fig.savefig(hedef, dpi=300, bbox_inches="tight", pad_inches=0.25)
        plt.close(fig)
        return hedef

    def arge_ve_esitsizlik_ciz(self, df: pd.DataFrame, dosya_adi: str) -> str:
        """Ar-Ge dağılımı ve yarı zamanlı/yoksulluk göstergelerini iki panelli çizer."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.8, 3.7), dpi=300)

        arge = df[df["kategori"] == "Ar-Ge"].copy()
        arge_etiket = {
            "Ar-Ge Personeli (TZE - Toplam)": "Toplam",
            "Ar-Ge Personeli (Yuksekogretim)": "Yükseköğretim",
            "Ar-Ge Personeli (Genel Devlet)": "Genel Devlet",
            "Ar-Ge Personeli (Sirketler)": "Şirketler",
        }
        arge["etiket"] = arge["gosterge"].map(arge_etiket)
        x1 = np.arange(len(arge))
        w = 0.36
        ax1.bar(x1 - w / 2, arge["kadin_orani"], w, label="Kadın (%)", color="#2B6CB0")
        ax1.bar(x1 + w / 2, arge["erkek_orani"], w, label="Erkek (%)", color="#C53030")
        for i, (_, row) in enumerate(arge.iterrows()):
            ax1.text(i - w / 2, row["kadin_orani"] + 1.2, f"{row['kadin_orani']:.1f}".replace(".", ","), ha="center", fontsize=7.5)
            ax1.text(i + w / 2, row["erkek_orani"] + 1.2, f"{row['erkek_orani']:.1f}".replace(".", ","), ha="center", fontsize=7.5)
        ax1.set_xticks(x1)
        ax1.set_xticklabels(arge["etiket"], fontsize=8.2, rotation=12)
        ax1.set_ylim(0, 88)
        ax1.set_ylabel("Oran (%)", fontsize=9)
        ax1.set_title("(a) Ar-Ge Personeli (TZE, 2024)", fontsize=9.8, fontweight="bold")
        ax1.grid(axis="y", linestyle="--", alpha=0.45)
        ax1.spines["top"].set_visible(False)
        ax1.spines["right"].set_visible(False)

        secim = df[df["gosterge"].isin(["Yari Zamanli Calisma Orani", "Yoksulluk/Sosyal Dislanma Riski (18-64)"])].copy()
        sec_etiket = {
            "Yari Zamanli Calisma Orani": "Yarı Zamanlı\nÇalışma (2024)",
            "Yoksulluk/Sosyal Dislanma Riski (18-64)": "Yoksulluk/Dışlanma\nRiski (18-64, 2025)",
        }
        secim["etiket"] = secim["gosterge"].map(sec_etiket)
        x2 = np.arange(len(secim))
        ax2.bar(x2 - w / 2, secim["kadin_orani"], w, label="Kadın (%)", color="#2B6CB0")
        ax2.bar(x2 + w / 2, secim["erkek_orani"], w, label="Erkek (%)", color="#C53030")
        for i, (_, row) in enumerate(secim.iterrows()):
            ax2.text(i - w / 2, row["kadin_orani"] + 0.9, f"{row['kadin_orani']:.1f}".replace(".", ","), ha="center", fontsize=7.5)
            ax2.text(i + w / 2, row["erkek_orani"] + 0.9, f"{row['erkek_orani']:.1f}".replace(".", ","), ha="center", fontsize=7.5)
        ax2.set_xticks(x2)
        ax2.set_xticklabels(secim["etiket"], fontsize=8.5)
        ax2.set_ylim(0, 40)
        ax2.set_title("(b) Çalışma Biçimi ve Refah Riski", fontsize=9.8, fontweight="bold")
        ax2.legend(loc="upper left", frameon=True, fontsize=8)
        ax2.grid(axis="y", linestyle="--", alpha=0.45)
        ax2.spines["top"].set_visible(False)
        ax2.spines["right"].set_visible(False)

        plt.tight_layout()
        hedef = os.path.join(self.cikti_dizini, dosya_adi)
        fig.savefig(hedef, dpi=300, bbox_inches="tight", pad_inches=0.25)
        plt.close(fig)
        return hedef

    def tablo_kaydet(self, df: pd.DataFrame, dosya_adi: str) -> None:
        """Özet veri tablosunu CSV formatında hedef dizine kaydeder."""
        hedef = os.path.join(self.cikti_dizini, dosya_adi)
        df.to_csv(hedef, index=False, encoding="utf-8")


class TestKosucu:
    """VeriYoneticisi, AnalizMotoru ve Gorsellestirici sınıflarını test eden koşucu."""

    def __init__(self, senaryo_listesi: Optional[List[str]] = None) -> None:
        self.senaryo_listesi: List[str] = senaryo_listesi or [
            "TC-01: Geçerli CSV yükleme ve şema doğrulama",
            "TC-02: Eksik/boş alan temizleme",
            "TC-03: Yanlış veri tipi girişi doğrulaması",
            "TC-04: Oran ve ayrışma indeksi hesabı",
            "TC-05: Grafik ve rapor dışa aktarma",
        ]
        self.sonuclar: Dict[str, str] = {}

    def birim_testleri_calistir(self) -> Dict[str, str]:
        """Tanımlı tüm test senaryolarını çalıştırır ve sonuçları kaydeder."""
        import unittest
        import test_analiz_sistemi

        suite = unittest.defaultTestLoader.loadTestsFromModule(test_analiz_sistemi)
        runner = unittest.TextTestRunner(verbosity=2)
        res = runner.run(suite)
        durum = "GEÇTİ" if res.wasSuccessful() else "BAŞARISIZ"
        for senaryo in self.senaryo_listesi:
            self.sonuclar[senaryo] = durum
        return self.sonuclar

    def test_raporu_uret(self) -> Dict[str, object]:
        """Koşulan testlerin özet raporunu sözlük olarak döndürür."""
        toplam = len(self.sonuclar)
        gecen = sum(1 for v in self.sonuclar.values() if v == "GEÇTİ")
        return {
            "toplam_senaryo": toplam,
            "gecen": gecen,
            "basarisiz": toplam - gecen,
            "detaylar": self.sonuclar,
        }


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    vy = VeriYoneticisi(os.path.join(base, "data", "tuik_cinsiyet_gostergeleri_2025.csv"))
    vy.veri_yukle()
    assert vy.semayi_dogrula(), "Şema doğrulama başarısız!"
    temiz_df = vy.eksik_deger_temizle()

    ucret_df = pd.read_csv(os.path.join(base, "data", "tuik_ucret_farki_2023.csv"))
    am = AnalizMotoru(temiz_df)
    oranlar = am.cinsiyet_orani_hesapla()
    indeks = am.ayrisma_indeksi_hesapla()
    ucret = am.ucret_farki_ozetle(ucret_df)

    gorsel = Gorsellestirici(tema="academic", cikti_dizini=os.path.join(base, "outputs"))
    p1 = gorsel.cubuk_grafik_ciz(temiz_df, "fig_istihdam_karar_alma.png")
    p2 = gorsel.arge_ve_esitsizlik_ciz(temiz_df, "fig_arge_ve_zaman.png")
    gorsel.tablo_kaydet(temiz_df, "ozet_gostergeler.csv")

    print("=== ANALİZ SONUÇLARI ===")
    print("Genel Oranlar:", oranlar)
    print("Ortalama Mutlak Ayrışma İndeksi (puan):", indeks)
    print("Ücret Farkı Özeti:", ucret)
    print("Grafikler:", p1, p2)
