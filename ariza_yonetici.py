import pandas as pd
import random
from datetime import datetime, timedelta
import os

os.makedirs("veri", exist_ok=True)
os.makedirs("raporlar", exist_ok=True)
os.makedirs("logs", exist_ok=True)

# ── Saha Ekipleri ──
EKIPLER = [
    {"id": "EKP-01", "ad": "Ahmet Yılmaz",   "uzmanlik": "elektrik",  "bolge": "Selçuklu"},
    {"id": "EKP-02", "ad": "Mehmet Demir",   "uzmanlik": "su",        "bolge": "Meram"},
    {"id": "EKP-03", "ad": "Ali Kaya",       "uzmanlik": "yol",       "bolge": "Karatay"},
    {"id": "EKP-04", "ad": "Hasan Çelik",    "uzmanlik": "elektrik",  "bolge": "Selçuklu"},
    {"id": "EKP-05", "ad": "Mustafa Arslan", "uzmanlik": "su",        "bolge": "Meram"},
    {"id": "EKP-06", "ad": "İbrahim Yıldız", "uzmanlik": "yol",       "bolge": "Karatay"},
]

# ── Arıza Tipleri ──
ARIZA_TIPLERI = [
    {"tip": "Elektrik Kesintisi",    "uzmanlik": "elektrik", "sure_dk": 45},
    {"tip": "Su Borusu Patlaması",   "uzmanlik": "su",       "sure_dk": 90},
    {"tip": "Yol Çökmesi",           "uzmanlik": "yol",      "sure_dk": 120},
    {"tip": "Aydınlatma Arızası",    "uzmanlik": "elektrik", "sure_dk": 30},
    {"tip": "Kanalizasyon Tıkanması","uzmanlik": "su",       "sure_dk": 60},
    {"tip": "Kaldırım Hasarı",       "uzmanlik": "yol",      "sure_dk": 75},
    {"tip": "Trafo Arızası",         "uzmanlik": "elektrik", "sure_dk": 120},
    {"tip": "Su Kaçağı",             "uzmanlik": "su",       "sure_dk": 45},
]

MAHALLELER = [
    "Horozluhan", "Musalla", "Yazır", "Bosna", "Çarşamba",
    "Karapınar", "Nalçacı", "Fevzi Çakmak", "Sille", "Küçük Kayacık"
]

def oncelik_hesapla(ariza_tipi, bildirim_saati):
    """Arıza tipine ve bekleme süresine göre öncelik belirler"""
    kritik_arizalar = ["Su Borusu Patlaması", "Trafo Arızası", "Yol Çökmesi"]
    bekleme = (datetime.now() - bildirim_saati).seconds // 3600

    if ariza_tipi in kritik_arizalar:
        return "🔴 ACİL"
    elif bekleme >= 4:
        return "🟠 YÜKSEK"
    elif bekleme >= 2:
        return "🟡 ORTA"
    else:
        return "🟢 NORMAL"

def ariza_verisi_uret(adet=15):
    """Gerçekçi arıza bildirimleri üretir"""
    arizalar = []
    for i in range(adet):
        ariza = random.choice(ARIZA_TIPLERI)
        bildirim_saati = datetime.now() - timedelta(
            hours=random.randint(0, 8),
            minutes=random.randint(0, 59)
        )
        arizalar.append({
            "ariza_id":       f"ARZ-{1000 + i}",
            "tip":            ariza["tip"],
            "uzmanlik":       ariza["uzmanlik"],
            "mahalle":        random.choice(MAHALLELER),
            "adres":          f"{random.choice(MAHALLELER)} Mah. {random.randint(1,50)}. Sokak No:{random.randint(1,100)}",
            "bildirim_saati": bildirim_saati.strftime("%Y-%m-%d %H:%M"),
            "tahmini_sure":   ariza["sure_dk"],
            "durum":          "BEKLIYOR",
            "oncelik":        oncelik_hesapla(ariza["tip"], bildirim_saati),
            "atanan_ekip":    None,
        })

    df = pd.DataFrame(arizalar)
    df = df.sort_values("oncelik")
    print(f"✅ {adet} arıza bildirimi oluşturuldu")
    return df

def ekip_ata(arizalar):
    """Her arızaya uygun ekip atar"""
    ekip_durumu = {e["id"]: {"mesgul": False, "ekip": e} for e in EKIPLER}
    atamalar = []

    for _, ariza in arizalar.iterrows():
        uygun_ekipler = [
            e for eid, e in ekip_durumu.items()
            if not e["mesgul"] and e["ekip"]["uzmanlik"] == ariza["uzmanlik"]
        ]

        if uygun_ekipler:
            secilen = uygun_ekipler[0]
            ekip_durumu[secilen["ekip"]["id"]]["mesgul"] = True
            atamalar.append({
                "ariza_id":    ariza["ariza_id"],
                "ekip_id":     secilen["ekip"]["id"],
                "ekip_adi":    secilen["ekip"]["ad"],
                "bolge":       secilen["ekip"]["bolge"],
                "atama_saati": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "tahmini_bitis": (
                    datetime.now() + timedelta(minutes=ariza["tahmini_sure"])
                ).strftime("%H:%M"),
            })
        else:
            atamalar.append({
                "ariza_id":    ariza["ariza_id"],
                "ekip_id":     "BEKLEMEDE",
                "ekip_adi":    "Müsait ekip yok",
                "bolge":       "-",
                "atama_saati": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "tahmini_bitis": "-",
            })

    return pd.DataFrame(atamalar)

def ozet_yazdir(arizalar, atamalar):
    """Operasyon özetini yazdırır"""
    print("\n" + "=" * 55)
    print("SAHA OPERASYON YONETİM SİSTEMİ — GUNLUK OZET")
    print("=" * 55)
    print(f"Toplam Arıza   : {len(arizalar)}")
    print(f"Atanan         : {len(atamalar[atamalar['ekip_id'] != 'BEKLEMEDE'])}")
    print(f"Beklemede      : {len(atamalar[atamalar['ekip_id'] == 'BEKLEMEDE'])}")

    print("\n--- ÖNCELİKLİ ARIZALAR ---")
    acil = arizalar[arizalar["oncelik"] == "🔴 ACİL"]
    for _, a in acil.iterrows():
        atama = atamalar[atamalar["ariza_id"] == a["ariza_id"]].iloc[0]
        print(f"  [{a['ariza_id']}] {a['tip']} — {a['adres']}")
        print(f"  Atanan: {atama['ekip_adi']} | Bitiş: {atama['tahmini_bitis']}")
        print()

if __name__ == "__main__":
    print("=" * 55)
    print("ARIZA YONETİM SİSTEMİ CALISIYOR")
    print("=" * 55)

    arizalar = ariza_verisi_uret(15)
    atamalar = ekip_ata(arizalar)
    ozet_yazdir(arizalar, atamalar)