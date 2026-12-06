# =============================================================================
#  TON_IoT — Modelin DOĞRU bildiği test akışlarından her sınıftan 2'şer tane seç
#  Colab'da TEK HÜCREYE yapıştırıp çalıştırın.
#  Girdi : GNIoTS - PROJE/ton_iot.csv  +  GNIoTS - PROJE/MODEL/test_tahminleri.csv
#  Çıktı : GNIoTS - PROJE/secilmis_2ser_flowlar.csv
# =============================================================================
DRIVE_KLASOR = "GNIoTS - PROJE"
CSV_ADI      = "ton_iot.csv"
MODEL_KLASOR = "MODEL"
CIKTI_ADI    = "secilmis_2ser_flowlar.csv"
SINIF_BASINA = 2
SEED         = 42

import os, glob
import numpy as np
import pandas as pd

def proje_klasoru():
    try:
        from google.colab import drive  # noqa
        drive.mount("/content/drive")
        adaylar = [os.path.join("/content/drive/MyDrive", DRIVE_KLASOR)]
        adaylar += glob.glob(os.path.join("/content/drive/MyDrive", "*", DRIVE_KLASOR))
        adaylar += glob.glob(os.path.join("/content/drive/MyDrive", "*", "*", DRIVE_KLASOR))
        adaylar += glob.glob(os.path.join("/content/drive/Shareddrives", "*", DRIVE_KLASOR))
        adaylar = [a for a in adaylar if os.path.isfile(os.path.join(a, CSV_ADI))]
        if not adaylar:
            raise FileNotFoundError(f"Drive'da '{DRIVE_KLASOR}/{CSV_ADI}' bulunamadı.")
        return adaylar[0]
    except ImportError:
        return os.environ.get("TON_BASE", ".")

KOK = proje_klasoru()
tahmin_yolu = os.path.join(KOK, MODEL_KLASOR, "test_tahminleri.csv")
if not os.path.isfile(tahmin_yolu):
    raise FileNotFoundError(f"{tahmin_yolu} yok. Önce Random Forest kodunu çalıştırın.")

ham = pd.read_csv(os.path.join(KOK, CSV_ADI), encoding="utf-8-sig", low_memory=False)
ham.columns = [c.strip() for c in ham.columns]
tah = pd.read_csv(tahmin_yolu)

# Yalnızca TEST setindeki ve modelin DOĞRU bildiği akışlar
dogru = tah[tah["dogru"].astype(str).str.lower() == "true"].copy()
p_sutunlari = [c for c in tah.columns if c.startswith("p_")]
dogru["p_tahmin"] = [r[f"p_{r['tahmin']}"] for _, r in dogru.iterrows()]

parcalar = []
for sinif in sorted(dogru["gercek"].unique()):
    g = dogru[dogru["gercek"] == sinif]
    parcalar.append(g.sample(n=min(SINIF_BASINA, len(g)), random_state=SEED))
secim = pd.concat(parcalar).sort_values(["gercek", "orijinal_satir"])

# Ham satırların TÜM sütunları (modelden çıkarılan IP/port/metin alanları dahil;
# LLM aşamasında bağlam olarak kullanılabilir)
ham_sec = ham.iloc[secim["orijinal_satir"].values].reset_index(drop=True)
assert (ham_sec["type"].values == secim["gercek"].values).all(), "Satır eşleşmesi bozuk!"

cikti = pd.concat([
    secim[["orijinal_satir", "gercek", "tahmin", "p_tahmin"]].reset_index(drop=True),
    ham_sec,
    secim[p_sutunlari].reset_index(drop=True),
], axis=1)
cikti.insert(1, "csv_satir_no", cikti["orijinal_satir"] + 2)  # Excel'de başlık = 1. satır

yol = os.path.join(KOK, CIKTI_ADI)
cikti.to_csv(yol, index=False, encoding="utf-8-sig")

print(f"Kaydedildi: {yol}")
print(f"{len(cikti)} akış ({cikti['gercek'].nunique()} sınıf x {SINIF_BASINA})\n")
print(cikti[["orijinal_satir", "gercek", "tahmin", "p_tahmin", "proto", "service",
             "conn_state", "duration", "src_bytes", "dst_bytes", "src_pkts", "dst_pkts"]]
      .to_string(index=False, float_format=lambda v: f"{v:.4f}"))
