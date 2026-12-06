# =============================================================================
#  TON_IoT (ağ verisi) — Random Forest, ÇOK SINIFLI (sütun: "type")
#  Colab'da TEK HÜCREYE yapıştırıp çalıştırın.
#
#  Akış:
#   1) Drive'ı bağla, "GNIoTS - PROJE/ton_iot.csv" dosyasını oku
#   2) Ağ kimliklerini (IP/port/ts), serbest metin alanlarını ve binary
#      etiketi ("label") at
#   3) Öznitelik elemeden SONRA tam kopyaları sil; aynı öznitelik vektörü
#      farklı sınıflara etiketlenmişse (çelişki) o satırları sil
#   4) %80 eğitim / %20 test (sınıfa göre tabakalı, seed 42)
#   5) Random Forest eğit (OOB açık)
#   6) "GNIoTS - PROJE/MODEL" klasörüne model + metrikler + confusion matrix
#      + kayıp/başarı özeti kaydet
# =============================================================================

# ----------------------------- BÖLÜM 1: AYARLAR ------------------------------
DRIVE_KLASOR     = "GNIoTS - PROJE"   # Drive'daki proje klasörü
CSV_ADI          = "ton_iot.csv"
CIKTI_ALT_KLASOR = "MODEL"
SEED             = 42
TEST_ORANI       = 0.20
HEDEF            = "type"            # çok sınıflı etiket

# Ağ kimlikleri: modeli belirli makinelere/portlara bağlar (sızıntı) -> atılır
AG_KIMLIKLERI = ["ts", "src_ip", "src_port", "dst_ip", "dst_port"]
# Serbest metin / kimlik niteliğinde alanlar (alan adı, URI, sertifika, user-agent):
# testbed'e özgü kısayol olur ve sıralı kodlamaya uygun değildir -> atılır.
# İsterseniz listeden çıkarıp modele katabilirsiniz.
SERBEST_METIN = ["dns_query", "ssl_subject", "ssl_issuer", "http_uri", "http_user_agent"]
# "label" (0/1) çok sınıflı görevde hedefi ele verir -> atılır
ETIKET_SIZINTISI = ["label"]

CELISKILERI_AT     = True   # aynı vektör + farklı sınıf olan satırları sil
PERMUTASYON_ONEMI  = True   # test setinde permütasyon önemi (~1-3 dk)

# Random Forest ayarları (gerekçeler ozet.txt'ye de yazılır)
RF_PARAMS = dict(
    n_estimators=200,                 # 100-200 ağaç sonrası kazanç azalır (Oshiro vd., 2012)
    criterion="gini",                 # Breiman (2001) CART ölçütü
    max_features="sqrt",              # sınıflandırmada önerilen m = sqrt(p) (Breiman, 2001)
    max_depth=None,                   # ağaçlar tam büyür; varyansı topluluk düşürür
    min_samples_split=2,
    min_samples_leaf=1,
    bootstrap=True,
    oob_score=True,                   # torba dışı (OOB) doğrulama kestirimi
    class_weight="balanced_subsample",# kopyalar silinince sınıflar dengesiz (Chen, Liaw, Breiman, 2004)
    n_jobs=-1,
    random_state=SEED,
)

# ----------------------------- BÖLÜM 2: KURULUM ------------------------------
import os, sys, glob, time, json, platform, warnings
import numpy as np
import pandas as pd
import joblib
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OrdinalEncoder
from sklearn.metrics import (confusion_matrix, accuracy_score, balanced_accuracy_score,
                             matthews_corrcoef, cohen_kappa_score, log_loss,
                             classification_report, f1_score)
from sklearn.inspection import permutation_importance
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore", category=UserWarning)
pd.set_option("display.width", 200)

def yollari_bul():
    """Colab'da Drive'ı bağlar ve proje klasörünü bulur; Colab dışında
    TON_BASE ortam değişkenini kullanır (yerel test için)."""
    try:
        from google.colab import drive  # noqa
        drive.mount("/content/drive")
        adaylar = [os.path.join("/content/drive/MyDrive", DRIVE_KLASOR)]
        adaylar += glob.glob(os.path.join("/content/drive/MyDrive", "*", DRIVE_KLASOR))
        adaylar += glob.glob(os.path.join("/content/drive/MyDrive", "*", "*", DRIVE_KLASOR))
        adaylar += glob.glob(os.path.join("/content/drive/Shareddrives", "*", DRIVE_KLASOR))
        adaylar = [a for a in adaylar if os.path.isfile(os.path.join(a, CSV_ADI))]
        if not adaylar:
            raise FileNotFoundError(
                f"Drive'da '{DRIVE_KLASOR}/{CSV_ADI}' bulunamadı. DRIVE_KLASOR ayarını kontrol edin.")
        kok = adaylar[0]
    except ImportError:
        kok = os.environ.get("TON_BASE", ".")
    return os.path.join(kok, CSV_ADI), os.path.join(kok, CIKTI_ALT_KLASOR)

CSV_YOLU, CIKTI = yollari_bul()
os.makedirs(CIKTI, exist_ok=True)
print("Veri   :", CSV_YOLU)
print("Çıktı  :", CIKTI)

OZET = []          # ozet.txt satırları
def yaz(*satirlar):
    for s in satirlar:
        print(s)
        OZET.append(str(s))

def bolum(baslik):
    yaz("", "=" * 78, baslik, "=" * 78)

# ----------------------------- BÖLÜM 3: VERİ ---------------------------------
t0_genel = time.time()
df = pd.read_csv(CSV_YOLU, encoding="utf-8-sig", low_memory=False)
df.columns = [c.strip() for c in df.columns]
df.insert(0, "orijinal_satir", np.arange(len(df)))   # 0 tabanlı veri satırı no

bolum("1. VERİ HAZIRLAMA")
yaz(f"Ham veri: {len(df):,} satır, {df.shape[1]-1} sütun")
sinif_tablosu = pd.DataFrame({"ham": df[HEDEF].value_counts()})

atilan_kimlik = [c for c in AG_KIMLIKLERI if c in df.columns]
atilan_metin  = [c for c in SERBEST_METIN if c in df.columns]
atilan_etiket = [c for c in ETIKET_SIZINTISI if c in df.columns]
atilanlar = atilan_kimlik + atilan_metin + atilan_etiket
yaz(f"Atılan ağ kimlikleri      : {atilan_kimlik}",
    f"Atılan serbest metin      : {atilan_metin}",
    f"Atılan etiket sızıntısı   : {atilan_etiket}")

OZNITELIKLER = [c for c in df.columns if c not in atilanlar + [HEDEF, "orijinal_satir"]]
df = df[["orijinal_satir"] + OZNITELIKLER + [HEDEF]].copy()

# Tip belirleme: sayısal sütunlar; "-" dışındaki tüm değerleri sayı olan metin
# sütunları sayısala çevrilir ("-" = uygulanamaz -> -1); kalanlar kategorik.
SAYISAL, KATEGORIK, TIRE_SAYISAL = [], [], []
for c in OZNITELIKLER:
    if pd.api.types.is_numeric_dtype(df[c]):
        SAYISAL.append(c)
        continue
    s = df[c].astype(str).str.strip()
    dolu = s[s != "-"]
    if len(dolu) > 0 and pd.to_numeric(dolu, errors="coerce").notna().all():
        df[c] = pd.to_numeric(s.replace("-", np.nan), errors="coerce").fillna(-1.0)
        SAYISAL.append(c); TIRE_SAYISAL.append(c)
    else:
        df[c] = s
        KATEGORIK.append(c)
yaz(f"Öznitelik sayısı: {len(OZNITELIKLER)} (sayısal {len(SAYISAL)}, kategorik {len(KATEGORIK)})",
    f"  Sayısal  : {SAYISAL}",
    f"  Kategorik: {KATEGORIK}",
    f"  '-' -> -1 yapılan metin sütunları: {TIRE_SAYISAL}")

# Kopyalar (öznitelik eleme SONRASI): öznitelikler + sınıf aynı olan satırlar
n0 = len(df)
kopya = df.duplicated(subset=OZNITELIKLER + [HEDEF], keep="first")
df = df[~kopya].copy()
yaz(f"Tam kopya silindi: {kopya.sum():,} satır ({kopya.mean():.1%}) -> kalan {len(df):,}")
sinif_tablosu["kopyasiz"] = df[HEDEF].value_counts()

# Çelişkiler: aynı öznitelik vektörü, farklı sınıf
grup_sinif = df.groupby(OZNITELIKLER, dropna=False, sort=False)[HEDEF].transform("nunique")
celiskili = grup_sinif > 1
n_celiski = int(celiskili.sum())
yaz(f"Çelişkili satır (aynı vektör, farklı sınıf): {n_celiski:,}")
if CELISKILERI_AT and n_celiski:
    yaz("  Çelişkilerin sınıf dağılımı: " + str(df.loc[celiskili, HEDEF].value_counts().to_dict()))
    df = df[~celiskili].copy()
    yaz(f"  Silindi -> kalan {len(df):,}")
sinif_tablosu["temiz"] = df[HEDEF].value_counts()

# ----------------------------- BÖLÜM 4: BÖLME --------------------------------
idx_tr, idx_te = train_test_split(df.index, test_size=TEST_ORANI,
                                  stratify=df[HEDEF], random_state=SEED)
tr, te = df.loc[idx_tr], df.loc[idx_te]
sinif_tablosu["egitim"] = tr[HEDEF].value_counts()
sinif_tablosu["test"] = te[HEDEF].value_counts()
sinif_tablosu = sinif_tablosu.fillna(0).astype(int).sort_values("ham", ascending=False)
sinif_tablosu.loc["TOPLAM"] = sinif_tablosu.sum()
yaz("", "Sınıf dağılımı (ham -> kopyasız -> çelişkisiz -> eğitim / test):",
    sinif_tablosu.to_string())

pd.DataFrame({"orijinal_satir": np.r_[tr["orijinal_satir"].values, te["orijinal_satir"].values],
              "bolum": ["egitim"] * len(tr) + ["test"] * len(te)}) \
  .sort_values("orijinal_satir").to_csv(os.path.join(CIKTI, "bolme_indeksleri.csv"), index=False)

# Kategorik kodlama (yalnızca eğitimde fit; testte görülmeyen kategori -> -1)
kodlayici = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1, dtype=np.float64)
def matris(parca, fit=False):
    X = parca[OZNITELIKLER].copy()
    if KATEGORIK:
        X[KATEGORIK] = kodlayici.fit_transform(X[KATEGORIK]) if fit else kodlayici.transform(X[KATEGORIK])
    return X.astype(np.float32)
X_tr, X_te = matris(tr, fit=True), matris(te)
y_tr, y_te = tr[HEDEF].astype(str).values, te[HEDEF].astype(str).values

# ----------------------------- BÖLÜM 5: EĞİTİM -------------------------------
bolum("2. RANDOM FOREST")
for k, v in RF_PARAMS.items():
    yaz(f"  {k:<20}: {v}")
rf = RandomForestClassifier(**RF_PARAMS)
t0 = time.time(); rf.fit(X_tr, y_tr); t_egitim = time.time() - t0
SINIFLAR = list(rf.classes_)
t0 = time.time(); p_te = rf.predict_proba(X_te); t_tahmin = time.time() - t0
p_tr = rf.predict_proba(X_tr)
yhat_te = rf.classes_[p_te.argmax(1)]
yhat_tr = rf.classes_[p_tr.argmax(1)]
p_oob = rf.oob_decision_function_
oob_ok = ~np.isnan(p_oob).any(1)
yhat_oob = rf.classes_[p_oob[oob_ok].argmax(1)]

derinlik = [e.get_depth() for e in rf.estimators_]
yaprak = [e.get_n_leaves() for e in rf.estimators_]
dugum = [e.tree_.node_count for e in rf.estimators_]
yaz(f"Eğitim süresi: {t_egitim:.1f} s | Test tahmin süresi: {t_tahmin:.2f} s "
    f"({1e6 * t_tahmin / len(X_te):.1f} µs/akış)",
    f"Ağaç derinliği ort {np.mean(derinlik):.1f} (min {min(derinlik)}, maks {max(derinlik)}); "
    f"yaprak ort {np.mean(yaprak):,.0f}; düğüm ort {np.mean(dugum):,.0f}")

# ----------------------------- BÖLÜM 6: METRİKLER ----------------------------
def bol(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return np.divide(a, b, out=np.zeros_like(a), where=b > 0)

def metrikler(y, yhat, siniflar):
    cm = confusion_matrix(y, yhat, labels=siniflar)
    TP = np.diag(cm).astype(float); FP = cm.sum(0) - TP; FN = cm.sum(1) - TP
    TN = cm.sum() - TP - FP - FN
    destek = TP + FN
    P, R = bol(TP, TP + FP), bol(TP, TP + FN)
    F1 = bol(2 * P * R, P + R)
    sinif = pd.DataFrame({
        "precision": P, "recall(TPR)": R, "f1": F1,
        "FPR": bol(FP, FP + TN), "FNR": bol(FN, FN + TP), "TNR(specificity)": bol(TN, TN + FP),
        "TP": TP.astype(int), "FP": FP.astype(int), "FN": FN.astype(int), "TN": TN.astype(int),
        "destek": destek.astype(int)}, index=siniflar)
    oran = ["precision", "recall(TPR)", "f1", "FPR", "FNR", "TNR(specificity)"]
    makro = sinif[oran].mean()
    agirlikli = (sinif[oran].mul(destek, axis=0)).sum() / destek.sum()
    sTP, sFP, sFN, sTN = TP.sum(), FP.sum(), FN.sum(), TN.sum()
    mP, mR = sTP / (sTP + sFP), sTP / (sTP + sFN)
    mikro = pd.Series({"precision": mP, "recall(TPR)": mR, "f1": 2 * mP * mR / (mP + mR),
                       "FPR": sFP / (sFP + sTN), "FNR": sFN / (sFN + sTP),
                       "TNR(specificity)": sTN / (sTN + sFP)})
    ort = pd.DataFrame({"macro": makro, "micro": mikro, "weighted": agirlikli}).T
    genel = {"accuracy": accuracy_score(y, yhat),
             "balanced_accuracy": balanced_accuracy_score(y, yhat),
             "MCC": matthews_corrcoef(y, yhat),
             "cohen_kappa": cohen_kappa_score(y, yhat)}
    return cm, sinif, ort, genel

cm_te, sinif_te, ort_te, genel_te = metrikler(y_te, yhat_te, SINIFLAR)

# Çapraz kontrol: elle hesaplanan F1'ler sklearn ile aynı olmalı
for avg in ["macro", "micro", "weighted"]:
    fark = abs(f1_score(y_te, yhat_te, average=avg, labels=SINIFLAR) - ort_te.loc[avg, "f1"])
    assert fark < 1e-9, f"{avg} F1 uyuşmazlığı: {fark}"

def ll(y, p):
    return log_loss(y, np.clip(p, 1e-15, 1.0), labels=SINIFLAR)

kayip = pd.DataFrame({
    "log_loss":        [ll(y_tr, p_tr), ll(y_tr[oob_ok], p_oob[oob_ok]), ll(y_te, p_te)],
    "accuracy":        [accuracy_score(y_tr, yhat_tr), accuracy_score(y_tr[oob_ok], yhat_oob), genel_te["accuracy"]],
    "balanced_acc":    [balanced_accuracy_score(y_tr, yhat_tr), balanced_accuracy_score(y_tr[oob_ok], yhat_oob), genel_te["balanced_accuracy"]],
    "macro_f1":        [f1_score(y_tr, yhat_tr, average="macro"), f1_score(y_tr[oob_ok], yhat_oob, average="macro"), ort_te.loc["macro", "f1"]],
    "weighted_f1":     [f1_score(y_tr, yhat_tr, average="weighted"), f1_score(y_tr[oob_ok], yhat_oob, average="weighted"), ort_te.loc["weighted", "f1"]],
    "n":               [len(y_tr), int(oob_ok.sum()), len(y_te)],
}, index=["egitim", "OOB (dogrulama)", "test"])

bolum("3. KAYIP VE BAŞARI (eğitim / OOB / test)")
yaz(kayip.to_string(float_format=lambda v: f"{v:.6f}"),
    "",
    "Not: Random Forest epoch'la eğitilmez; 'kayıp' burada çok sınıflı log loss'tur.",
    "Eğitim kaybı tam büyüyen ağaçlar yüzünden ~0'a yakındır (ezber göstergesi değildir);",
    "genelleme kestirimi için OOB ve test satırlarına bakın.",
    f"Aşırı öğrenme farkı (eğitim - test macro F1): {kayip.loc['egitim','macro_f1'] - kayip.loc['test','macro_f1']:.4f}",
    f"OOB skoru (sklearn oob_score_, accuracy): {rf.oob_score_:.6f}")

# ----------------------------- BÖLÜM 7: DOSYALAR -----------------------------
# 7a. metrikler.txt + CSV
with open(os.path.join(CIKTI, "metrikler.txt"), "w", encoding="utf-8") as f:
    f.write("TON_IoT - Random Forest - ÇOK SINIFLI - TEST SETİ METRİKLERİ\n")
    f.write(f"Test akış sayısı: {len(y_te):,}\n\n")
    f.write("GENEL\n")
    for k, v in genel_te.items():
        f.write(f"  {k:<18}: {v:.6f}\n")
    f.write(f"  {'log_loss':<18}: {kayip.loc['test','log_loss']:.6f}\n\n")
    f.write("ORTALAMALAR (macro = sınıfların düz ortalaması; micro = TP/FP/FN/TN toplamlarından;\n"
            "             weighted = sınıf desteğiyle ağırlıklı ortalama)\n")
    f.write(ort_te.to_string(float_format=lambda v: f"{v:.6f}") + "\n\n")
    f.write("Not: Tek etiketli çok sınıflı görevde micro precision = micro recall = micro F1 = accuracy.\n"
            "     macro F1 = sınıf F1'lerinin ortalaması (sklearn tanımı).\n\n")
    f.write("SINIF BAZINDA\n")
    f.write(sinif_te.to_string(float_format=lambda v: f"{v:.6f}") + "\n\n")
    f.write("sklearn classification_report (kontrol)\n")
    f.write(classification_report(y_te, yhat_te, labels=SINIFLAR, digits=6, zero_division=0))
sinif_te.to_csv(os.path.join(CIKTI, "metrikler_sinif_bazli.csv"))
ort_te.to_csv(os.path.join(CIKTI, "metrikler_ortalamalar.csv"))
kayip.to_csv(os.path.join(CIKTI, "kayip_basari.csv"))

# 7b. Confusion matrix (sayı + satır yüzdesi) txt/csv/png
cm_df = pd.DataFrame(cm_te, index=[f"gercek_{s}" for s in SINIFLAR], columns=[f"tahmin_{s}" for s in SINIFLAR])
cm_norm = pd.DataFrame(bol(cm_te, cm_te.sum(1, keepdims=True)) * 100, index=cm_df.index, columns=cm_df.columns)
cm_df.to_csv(os.path.join(CIKTI, "confusion_matrix.csv"))
cm_norm.to_csv(os.path.join(CIKTI, "confusion_matrix_satir_yuzde.csv"))
with open(os.path.join(CIKTI, "confusion_matrix.txt"), "w", encoding="utf-8") as f:
    f.write("Satır = gerçek sınıf, sütun = tahmin\n\nSAYILAR\n")
    f.write(pd.DataFrame(cm_te, index=SINIFLAR, columns=SINIFLAR).to_string() + "\n\n")
    f.write("SATIR YÜZDESİ (%; köşegen = recall)\n")
    f.write(pd.DataFrame(cm_norm.values, index=SINIFLAR, columns=SINIFLAR).to_string(float_format=lambda v: f"{v:6.2f}") + "\n")

fig, eks = plt.subplots(1, 2, figsize=(20, 8.5))
for ax, M, baslik, fmt in [(eks[0], cm_te, "Confusion matrix (sayı)", "{:d}"),
                           (eks[1], cm_norm.values, "Confusion matrix (satır %)", "{:.1f}")]:
    goster = cm_norm.values  # renk her iki panelde satır yüzdesine göre
    im = ax.imshow(goster, cmap="Blues", vmin=0, vmax=100)
    ax.set_xticks(range(len(SINIFLAR))); ax.set_xticklabels(SINIFLAR, rotation=45, ha="right")
    ax.set_yticks(range(len(SINIFLAR))); ax.set_yticklabels(SINIFLAR)
    ax.set_xlabel("Tahmin"); ax.set_ylabel("Gerçek"); ax.set_title(baslik)
    for i in range(len(SINIFLAR)):
        for j in range(len(SINIFLAR)):
            v = M[i, j]
            if v:
                ax.text(j, i, fmt.format(int(v)) if fmt == "{:d}" else fmt.format(v),
                        ha="center", va="center", fontsize=8,
                        color="white" if goster[i, j] > 60 else "black")
fig.colorbar(im, ax=eks, fraction=0.025, label="satır %")
fig.suptitle(f"TON_IoT - Random Forest - test ({len(y_te):,} akış) | "
             f"macro F1 {ort_te.loc['macro','f1']:.4f} | accuracy {genel_te['accuracy']:.4f}")
fig.savefig(os.path.join(CIKTI, "confusion_matrix.png"), dpi=150, bbox_inches="tight")
plt.close(fig)

# 7c. Öznitelik önemleri (MDI + test setinde permütasyon, macro F1)
onem = pd.DataFrame({"MDI": rf.feature_importances_}, index=OZNITELIKLER)
if PERMUTASYON_ONEMI:
    t0 = time.time()
    pi = permutation_importance(rf, X_te, y_te, scoring="f1_macro", n_repeats=5,
                                random_state=SEED, n_jobs=-1)
    onem["perm_macroF1_ort"] = pi.importances_mean
    onem["perm_macroF1_std"] = pi.importances_std
    yaz(f"Permütasyon önemi süresi: {time.time() - t0:.1f} s")
onem = onem.sort_values(onem.columns[-2] if PERMUTASYON_ONEMI else "MDI", ascending=False)
onem.to_csv(os.path.join(CIKTI, "oznitelik_onemleri.csv"))

# 7d. Test tahminleri (LLM aşamasında akış seçmek için)
tahmin = pd.DataFrame({"orijinal_satir": te["orijinal_satir"].values,
                       "gercek": y_te, "tahmin": yhat_te, "dogru": y_te == yhat_te})
for j, s in enumerate(SINIFLAR):
    tahmin[f"p_{s}"] = p_te[:, j]
tahmin.to_csv(os.path.join(CIKTI, "test_tahminleri.csv"), index=False)

# 7e. Model + ön işleme
joblib.dump(rf, os.path.join(CIKTI, "rf_model.joblib"), compress=3)
joblib.dump({"oznitelikler": OZNITELIKLER, "sayisal": SAYISAL, "kategorik": KATEGORIK,
             "tire_sayisal": TIRE_SAYISAL, "kodlayici": kodlayici, "siniflar": SINIFLAR,
             "atilanlar": atilanlar, "hedef": HEDEF, "rf_params": RF_PARAMS, "seed": SEED},
            os.path.join(CIKTI, "on_isleme.joblib"))
boyut_mb = os.path.getsize(os.path.join(CIKTI, "rf_model.joblib")) / 2**20

# 7f. ozet.txt (ana rapor)
bolum("4. TEST ÖZETİ")
yaz(f"accuracy {genel_te['accuracy']:.6f} | balanced acc {genel_te['balanced_accuracy']:.6f} | "
    f"MCC {genel_te['MCC']:.6f} | kappa {genel_te['cohen_kappa']:.6f}",
    "", ort_te.to_string(float_format=lambda v: f"{v:.6f}"),
    "", "Sınıf bazında F1 / FPR / FNR:",
    sinif_te[["f1", "FPR", "FNR", "destek"]].to_string(float_format=lambda v: f"{v:.6f}"),
    "", "En önemli 10 öznitelik:", onem.head(10).to_string(float_format=lambda v: f"{v:.5f}"))

bolum("5. ORTAM VE DOSYALAR")
yaz(f"Python {platform.python_version()} | scikit-learn {sklearn.__version__} | "
    f"pandas {pd.__version__} | numpy {np.__version__}",
    f"Model dosyası: {boyut_mb:.1f} MB | Toplam süre: {time.time() - t0_genel:.1f} s",
    "Dosyalar: ozet.txt, metrikler.txt, metrikler_sinif_bazli.csv, metrikler_ortalamalar.csv,",
    "  kayip_basari.csv, confusion_matrix.{txt,csv,png}, confusion_matrix_satir_yuzde.csv,",
    "  oznitelik_onemleri.csv, test_tahminleri.csv, bolme_indeksleri.csv,",
    "  rf_model.joblib, on_isleme.joblib",
    "Yükleme: rf = joblib.load('rf_model.joblib'); pp = joblib.load('on_isleme.joblib')")

with open(os.path.join(CIKTI, "ozet.txt"), "w", encoding="utf-8") as f:
    f.write("TON_IoT - Random Forest - ÇOK SINIFLI - ANA RAPOR\n")
    f.write(f"Tarih: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
    f.write("\n".join(OZET) + "\n")
print("\nBitti. Çıktılar:", CIKTI)
