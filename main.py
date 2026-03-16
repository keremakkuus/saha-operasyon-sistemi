import schedule
import time
import logging
import os
from datetime import datetime

from ariza_yonetici import ariza_verisi_uret, ekip_ata, ozet_yazdir
from rapor_uretici import rapor_olustur

os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    filename=f"logs/log_{datetime.now().strftime('%Y%m%d')}.txt",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

def pipeline_calistir():
    print("\n" + "=" * 55)
    print(f"PIPELINE BASLADI: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 55)

    # 1. Arıza Verileri
    print("\n ADIM 1: Ariza Bildirimleri Aliniyor...")
    arizalar = ariza_verisi_uret(15)

    # 2. Ekip Atama
    print("\n ADIM 2: Ekipler Ataniyor...")
    atamalar = ekip_ata(arizalar)
    ozet_yazdir(arizalar, atamalar)

    # 3. Rapor
    print("\n ADIM 3: Rapor Olusturuluyor...")
    rapor = rapor_olustur(arizalar, atamalar)

    # 4. Özet
    acil = len(arizalar[arizalar["oncelik"] == "🔴 ACİL"])
    atanan = len(atamalar[atamalar["ekip_id"] != "BEKLEMEDE"])
    bekleyen = len(atamalar[atamalar["ekip_id"] == "BEKLEMEDE"])

    print("\n" + "=" * 55)
    print("PIPELINE TAMAMLANDI!")
    print(f"   Toplam Arıza : {len(arizalar)}")
    print(f"   Acil         : {acil} adet")
    print(f"   Atanan       : {atanan} adet")
    print(f"   Bekleyen     : {bekleyen} adet")
    print(f"   Rapor        : {rapor}")
    print("=" * 55)

    logging.info(f"Pipeline tamamlandi. {len(arizalar)} ariza, {acil} acil.")


schedule.every().hour.do(pipeline_calistir)

if __name__ == "__main__":
    print("=" * 55)
    print("  SAHA OPERASYON YONETİM SİSTEMİ")
    print("     v1.0 - Mehmet Kerem Akkus")
    print("=" * 55)
    print("\n Sistem her saat otomatik calisacak")
    print(" Simdi ilk calistirma yapiliyor...\n")

    pipeline_calistir()

    print("\n Sistem beklemede... (durdurmak icin Ctrl+C)")
    while True:
        schedule.run_pending()
        time.sleep(60)