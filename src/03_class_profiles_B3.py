# =============================================================================
#  TON_IoT — B3: SINIF PROFİLLERİ (yalnızca EĞİTİM setinden)
#  Colab'da TEK HÜCREYE yapıştırıp çalıştırın.
#
#  Girdi : GNIoTS - PROJE/ton_iot.csv
#          GNIoTS - PROJE/MODEL/bolme_indeksleri.csv   (RF kodunun eğitim/test bölmesi)
#          GNIoTS - PROJE/MODEL/on_isleme.joblib       (modelin 33 özniteliği)
#  Çıktı : GNIoTS - PROJE/bilgi_tabani/B_katmani/B3_sinif_profilleri/
#          - B3_sinif_profilleri.md   (İngilizce; class card'lar buradan yazılacak)
#          - sayisal_profiller.csv    (sınıf x sayısal öznitelik: medyan, IQR, p05-p95, sıfır oranı ...)
#          - kategorik_profiller.csv  (sınıf x kategorik öznitelik x değer: oran)
#          - ayirt_edici.csv          (sınıfı diğerlerinden ayıran değerler)
#          - B3_ozet.txt              (kontroller ve sayılar)
#  Not   : Test seti hiç kullanılmaz (sızıntı olmasın diye).
# =============================================================================
DRIVE_KLASOR = "GNIoTS - PROJE"
CSV_ADI      = "ton_iot.csv"
MODEL_KLASOR = "MODEL"
HEDEF        = "type"
BEKLENEN_EGITIM = 74639          # RF ozet.txt'deki eğitim satırı sayısı (kontrol için)

import os, glob, time
import numpy as np
import pandas as pd
import joblib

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
        return adaylar[0], "/content/drive"
    except ImportError:
        k = os.environ.get("TON_BASE", ".")
        return k, k

KOK, DRIVE_KOK = proje_klasoru()

# bilgi_tabani klasörünü bul (önce proje klasörünün içinde, yoksa Drive'da ara)
bt = os.path.join(KOK, "bilgi_tabani")
if not os.path.isdir(os.path.join(bt, "A_katmani")):
    bulunan = [p for p in glob.glob(os.path.join(DRIVE_KOK, "**", "bilgi_tabani"), recursive=True)
               if os.path.isdir(os.path.join(p, "A_katmani"))]
    if bulunan:
        bt = bulunan[0]
    else:
        print("UYARI: A_katmani içeren bir bilgi_tabani klasörü bulunamadı; proje klasöründe oluşturuluyor.")
CIKTI = os.path.join(bt, "B_katmani", "B3_sinif_profilleri")
os.makedirs(CIKTI, exist_ok=True)
print("bilgi_tabani:", bt)
print("Çıktı       :", CIKTI)

# ----------------------------------------------------------------- veri
ham = pd.read_csv(os.path.join(KOK, CSV_ADI), encoding="utf-8-sig", low_memory=False)
ham.columns = [c.strip() for c in ham.columns]
bolme = pd.read_csv(os.path.join(KOK, MODEL_KLASOR, "bolme_indeksleri.csv"))
pp = joblib.load(os.path.join(KOK, MODEL_KLASOR, "on_isleme.joblib"))
OZN, KAT, TIRE = pp["oznitelikler"], pp["kategorik"], pp["tire_sayisal"]
SAY = [c for c in OZN if c not in KAT]

egitim_satir = bolme.loc[bolme["bolum"] == "egitim", "orijinal_satir"].values
tr = ham.iloc[egitim_satir].copy()
OZET = [f"B3 sınıf profilleri — {time.strftime('%Y-%m-%d %H:%M')}",
        f"Eğitim satırı: {len(tr):,} (beklenen {BEKLENEN_EGITIM:,}) -> "
        + ("TAMAM" if len(tr) == BEKLENEN_EGITIM else "FARKLI! RF kodu farklı bir bölme üretmiş olabilir"),
        f"Test satırı kullanılmadı: {int((bolme['bolum'] == 'test').sum()):,}",
        f"Öznitelik: {len(OZN)} (sayısal {len(SAY)}, kategorik {len(KAT)})", ""]

# '-' içeren sayısal metin sütunları: '-' = uygulanamaz -> NaN (istatistiğe girmez, ayrıca oranı raporlanır)
for c in TIRE:
    tr[c] = pd.to_numeric(tr[c].astype(str).str.strip().replace("-", np.nan), errors="coerce")
for c in KAT:
    tr[c] = tr[c].astype(str).str.strip()

SINIFLAR = sorted(tr[HEDEF].unique())
n_sinif = tr[HEDEF].value_counts()
OZET.append("Sınıf başına eğitim akışı: " + ", ".join(f"{s} {n_sinif[s]:,}" for s in SINIFLAR))

# ----------------------------------------------------------------- sayısal profiller
say_satir = []
for s in SINIFLAR:
    g = tr[tr[HEDEF] == s]
    for c in SAY:
        x = g[c].dropna()
        say_satir.append(dict(
            sinif=s, oznitelik=c, n=len(g), uygulanabilir_oran=len(x) / len(g),
            medyan=x.median(), q25=x.quantile(.25), q75=x.quantile(.75),
            p05=x.quantile(.05), p95=x.quantile(.95), ortalama=x.mean(),
            sifir_oran=(x == 0).mean() if len(x) else np.nan))
say = pd.DataFrame(say_satir)
say.to_csv(os.path.join(CIKTI, "sayisal_profiller.csv"), index=False, encoding="utf-8-sig")

# ----------------------------------------------------------------- kategorik profiller
kat_satir = []
for s in SINIFLAR:
    g = tr[tr[HEDEF] == s]
    for c in KAT:
        vc = g[c].value_counts()
        for deger, sayi in vc.items():
            kat_satir.append(dict(sinif=s, oznitelik=c, deger=deger, sayi=int(sayi), oran=sayi / len(g)))
kat = pd.DataFrame(kat_satir)
kat.to_csv(os.path.join(CIKTI, "kategorik_profiller.csv"), index=False, encoding="utf-8-sig")

# ----------------------------------------------------------------- ayırt edici değerler
# Kategorik: sınıftaki oranı >= %20 ve diğer sınıflardaki oranının en az 2 katı olan değerler.
# Sayısal  : sınıfın medyanı, diğer sınıfların birleşik IQR'ının dışında kalan öznitelikler.
ayirt = []
for s in SINIFLAR:
    g, d = tr[tr[HEDEF] == s], tr[tr[HEDEF] != s]
    for c in KAT:
        po = g[c].value_counts(normalize=True)
        pd_ = d[c].value_counts(normalize=True)
        for deger, p in po.items():
            q = pd_.get(deger, 0.0)
            if p >= 0.20 and (q == 0 or p / q >= 2):
                ayirt.append(dict(sinif=s, oznitelik=c, tur="kategorik", deger=deger,
                                  sinif_degeri=p, diger_siniflar=q,
                                  aciklama=f"{c} = {deger}: {p:.0%} of {s} flows vs {q:.0%} of other flows"))
    for c in SAY:
        xg, xd = g[c].dropna(), d[c].dropna()
        if len(xg) == 0 or len(xd) == 0:
            continue
        m, lo, hi = xg.median(), xd.quantile(.25), xd.quantile(.75)
        if m < lo or m > hi:
            ayirt.append(dict(sinif=s, oznitelik=c, tur="sayisal", deger=m,
                              sinif_degeri=m, diger_siniflar=f"[{lo:g}, {hi:g}]",
                              aciklama=f"median {c} = {m:g} in {s} vs other flows' IQR [{lo:g}, {hi:g}]"))
ayirt = pd.DataFrame(ayirt)
ayirt.to_csv(os.path.join(CIKTI, "ayirt_edici.csv"), index=False, encoding="utf-8-sig")

# ----------------------------------------------------------------- Markdown (İngilizce, card'lar için)
def f(v):
    if pd.isna(v):
        return "–"
    v = float(v)
    if v == int(v) and abs(v) < 1e12:
        return f"{int(v):,}"
    return f"{v:,.4g}"

md = ["<!-- B katmanı / B3 — TON_IoT sınıf profilleri. YALNIZCA eğitim setinden hesaplandı "
      f"({len(tr):,} akış; kopyalar ve çelişkili satırlar silinmiş, RF ile aynı bölme). Test seti kullanılmadı.",
      "Kaynak: ton_iot.csv + MODEL/bolme_indeksleri.csv. Üreten kod: 03_class_profiles_B3.py. -->", "",
      "# TON_IoT class profiles (training split only)", "",
      f"Computed from the {len(tr):,} training flows after removing duplicates and contradictory records. "
      "Numeric values: median [interquartile range] and the share of flows where the value is 0. "
      "'n/a share' is the share of flows where the field does not apply ('-'). "
      "Categorical features show the most frequent values; features that are '-' in at least 99% of the "
      "class's flows are listed as not applicable.", ""]
for s in SINIFLAR:
    g = tr[tr[HEDEF] == s]
    md += [f"## {s} ({len(g):,} training flows)", ""]
    a = ayirt[ayirt["sinif"] == s] if len(ayirt) else ayirt
    if len(a):
        md += ["Distinctive compared with all other classes:"] + [f"- {t}" for t in a["aciklama"]] + [""]
    md += ["| Numeric feature | median [IQR] | share = 0 | n/a share |", "|---|---|---|---|"]
    uyg_degil, hep_sifir = [], []
    for _, r in say[say["sinif"] == s].iterrows():
        if r["uygulanabilir_oran"] < 0.01:
            uyg_degil.append(r["oznitelik"]); continue
        if r["sifir_oran"] == 1:
            hep_sifir.append(r["oznitelik"]); continue
        md.append(f"| {r['oznitelik']} | {f(r['medyan'])} [{f(r['q25'])} – {f(r['q75'])}] | "
                  f"{r['sifir_oran']:.0%} | {1 - r['uygulanabilir_oran']:.0%} |")
    if hep_sifir:
        md += ["", "Always 0 in this class: " + ", ".join(hep_sifir)]
    md += ["", "| Categorical feature | most frequent values (share) |", "|---|---|"]
    for c in KAT:
        vc = g[c].value_counts(normalize=True)
        if vc.get("-", 0) >= 0.99:
            uyg_degil.append(c)
            continue
        md.append(f"| {c} | " + ", ".join(f"{k} ({v:.0%})" for k, v in vc.head(4).items()) + " |")
    if uyg_degil:
        md += ["", "Not applicable in this class (≥99% '-'): " + ", ".join(uyg_degil)]
    md.append("")
open(os.path.join(CIKTI, "B3_sinif_profilleri.md"), "w", encoding="utf-8").write("\n".join(md))

OZET += ["", f"Ayırt edici kayıt sayısı: {len(ayirt)}",
         "Dosyalar: B3_sinif_profilleri.md, sayisal_profiller.csv, kategorik_profiller.csv, ayirt_edici.csv, B3_ozet.txt"]
open(os.path.join(CIKTI, "B3_ozet.txt"), "w", encoding="utf-8").write("\n".join(OZET) + "\n")
print("\n".join(OZET))
print("\nÖrnek (ddos, ayırt edici):")
print(ayirt[ayirt["sinif"] == "ddos"][["aciklama"]].to_string(index=False) if len(ayirt) else "-")
