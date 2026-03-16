import pandas as pd
from datetime import datetime
import os

os.makedirs("raporlar", exist_ok=True)

def rapor_olustur(arizalar, atamalar):
    """Excel operasyon raporu oluşturur"""
    dosya = f"raporlar/operasyon_raporu_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

    with pd.ExcelWriter(dosya, engine="openpyxl") as writer:

        # ── Tüm Arızalar ──
        arizalar.to_excel(writer, sheet_name="Tum Arizalar", index=False)
        print("✅ Tüm arızalar sayfası oluşturuldu")

        # ── Atamalar ──
        atamalar.to_excel(writer, sheet_name="Ekip Atamalari", index=False)
        print("✅ Ekip atamaları sayfası oluşturuldu")

        # ── Öncelik Dağılımı ──
        oncelik_ozet = arizalar["oncelik"].value_counts().reset_index()
        oncelik_ozet.columns = ["Oncelik", "Adet"]
        oncelik_ozet.to_excel(writer, sheet_name="Oncelik Dagilimi", index=False)
        print("✅ Öncelik dağılımı sayfası oluşturuldu")

        # ── Arıza Tipi Dağılımı ──
        tip_ozet = arizalar["tip"].value_counts().reset_index()
        tip_ozet.columns = ["Ariza Tipi", "Adet"]
        tip_ozet.to_excel(writer, sheet_name="Ariza Tipleri", index=False)
        print("✅ Arıza tipleri sayfası oluşturuldu")

        # ── Ekip Performansı ──
        ekip_perf = atamalar[atamalar["ekip_id"] != "BEKLEMEDE"].copy()
        ekip_perf = ekip_perf.groupby("ekip_adi").size().reset_index()
        ekip_perf.columns = ["Ekip", "Atanan Is Sayisi"]
        ekip_perf.to_excel(writer, sheet_name="Ekip Performansi", index=False)
        print("✅ Ekip performansı sayfası oluşturuldu")

        # ── Özet ──
        ozet = pd.DataFrame({
            "Bilgi": [
                "Rapor Tarihi",
                "Toplam Arıza",
                "Atanan",
                "Beklemede",
                "Acil Arıza",
                "Yüksek Öncelikli",
                "En Yoğun Bölge",
                "En Sık Arıza",
            ],
            "Deger": [
                datetime.now().strftime("%d.%m.%Y %H:%M"),
                len(arizalar),
                len(atamalar[atamalar["ekip_id"] != "BEKLEMEDE"]),
                len(atamalar[atamalar["ekip_id"] == "BEKLEMEDE"]),
                len(arizalar[arizalar["oncelik"] == "🔴 ACİL"]),
                len(arizalar[arizalar["oncelik"] == "🟠 YÜKSEK"]),
                arizalar["mahalle"].value_counts().idxmax(),
                arizalar["tip"].value_counts().idxmax(),
            ]
        })
        ozet.to_excel(writer, sheet_name="Ozet", index=False)
        print("✅ Özet sayfası oluşturuldu")

    print(f"\n📁 Rapor kaydedildi: {dosya}")
    return dosya


if __name__ == "__main__":
    from ariza_yonetici import ariza_verisi_uret, ekip_ata, ozet_yazdir

    print("=" * 55)
    print("RAPOR URETİCİ CALISIYOR")
    print("=" * 55)

    arizalar = ariza_verisi_uret(15)
    atamalar = ekip_ata(arizalar)
    ozet_yazdir(arizalar, atamalar)
    rapor_olustur(arizalar, atamalar)