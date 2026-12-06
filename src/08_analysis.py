# =============================================================================
#  TON_IoT — 08: İSTATİSTİKSEL ANALİZ (hakem + insan puanları)
#  CPU yeterli. Colab'da tek hücre olarak ya da yerelde, depo kökünden çalışır.
#
#  Girdi : results/eval/hakem_puanlari.csv                (07_llm_judges.py)
#          results/eval/insan_puanlari.csv  [isteğe bağlı] (puanlama sayfası: rapor_id, R1..R4, not)
#          eval_page/insan_anahtar.csv      [insan puanı varsa]  (build_scoring_page.py)
#  Çıktı : results/eval/analiz.txt, analiz_testler.csv
#
#  Her puanlayıcı ve ölçüt için:
#    - Friedman testi: üç koşul (norag / kart / rag), akış başına eşli (n = 20)
#    - Wilcoxon işaretli sıralar testi, üç ikili karşılaştırma, Holm düzeltmesi;
#      etki büyüklüğü: eşli sıra-iki-serili korelasyon (matched-pairs rank-biserial, r_rb)
#    - Puan dağılımı (tavan etkisi: 5 verilen puanların payı)
#  Puanlayıcılar arası uyum: Krippendorff alfa (sıralı) ve Spearman korelasyonu.
# =============================================================================
import os, itertools
import numpy as np
import pandas as pd
from scipy import stats

try:
    import krippendorff
except ImportError:
    import subprocess, sys
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "krippendorff"], check=True)
    import krippendorff

KOK = os.environ.get("REPO", ".")
EV = os.path.join(KOK, "results", "eval")
KOSUL = ["norag", "kart", "rag"]
OLCUT = ["R1_attack", "R2_grounding", "R3_specificity", "R4_actionability"]
KISA = {"prometheus-eval/prometheus-7b-v2.0": "Prometheus-2-7B", "microsoft/phi-4": "Phi-4",
        "Qwen/Qwen3-32B": "Qwen3-32B", "insan": "İnsan"}

h = pd.read_csv(os.path.join(EV, "hakem_puanlari.csv"))
h = h[["hakem", "akis_id", "kosul", "olcut", "puan"]].rename(columns={"hakem": "puanlayici"})
uzun = [h]
ip, ak = os.path.join(EV, "insan_puanlari.csv"), os.path.join(KOK, "eval_page", "insan_anahtar.csv")
if os.path.isfile(ip) and os.path.isfile(ak):
    i = pd.read_csv(ip).merge(pd.read_csv(ak), on="rapor_id")
    i = i.melt(id_vars=["akis_id", "kosul"], value_vars=OLCUT, var_name="olcut", value_name="puan")
    i["puanlayici"] = "insan"
    uzun.append(i[["puanlayici", "akis_id", "kosul", "olcut", "puan"]])
df = pd.concat(uzun, ignore_index=True)
df["puanlayici"] = df["puanlayici"].map(lambda x: KISA.get(x, x))
PUANLAYICI = [p for p in ["İnsan", "Prometheus-2-7B", "Phi-4", "Qwen3-32B"] if p in df["puanlayici"].unique()]

def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); m = len(p); out = np.empty(m); run = 0
    for k, j in enumerate(o):
        run = max(run, min(1, (m - k) * p[j])); out[j] = run
    return out

def rank_biserial(a, b):
    d = np.asarray(a, float) - np.asarray(b, float); d = d[d != 0]
    if len(d) == 0:
        return 0.0
    r = stats.rankdata(np.abs(d))
    return (r[d > 0].sum() - r[d < 0].sum()) / r.sum()

satir, OZ = [], []
OZ.append("ANALİZ — koşullar: norag / kart / rag · eşli birim: akış (n = 20)\n")
for p in PUANLAYICI:
    for o in OLCUT:
        t = df[(df.puanlayici == p) & (df.olcut == o)].pivot_table(index="akis_id", columns="kosul", values="puan")
        t = t.reindex(columns=KOSUL).dropna()
        n = len(t)
        ort = t.mean()
        try:
            fr = stats.friedmanchisquare(*[t[k] for k in KOSUL]).pvalue
        except ValueError:
            fr = np.nan                                     # tüm puanlar eşitse test tanımsız
        ciftler = list(itertools.combinations(KOSUL, 2))
        pw = []
        for a, b in ciftler:
            d = t[b] - t[a]
            pw.append(stats.wilcoxon(t[b], t[a], zero_method="wilcox").pvalue if (d != 0).any() else 1.0)
        ph = holm(pw)
        for (a, b), p_ham, p_holm in zip(ciftler, pw, ph):
            satir.append(dict(puanlayici=p, olcut=o, n=n, karsilastirma=f"{b} - {a}",
                              ort_fark=round((t[b] - t[a]).mean(), 3), r_rb=round(rank_biserial(t[b], t[a]), 3),
                              p=round(p_ham, 4), p_holm=round(p_holm, 4), friedman_p=round(fr, 4) if fr == fr else np.nan,
                              **{f"ort_{k}": round(ort[k], 2) for k in KOSUL},
                              tavan_5=round((t.values == 5).mean(), 2)))
test = pd.DataFrame(satir)
test.to_csv(os.path.join(EV, "analiz_testler.csv"), index=False, encoding="utf-8-sig")

OZ.append("1) Ortalama puan, Friedman p ve 5 verilen puanların payı (tavan etkisi):")
ozet = test.drop_duplicates(["puanlayici", "olcut"])[["puanlayici", "olcut", "n", "ort_norag", "ort_kart", "ort_rag",
                                                       "friedman_p", "tavan_5"]]
OZ.append(ozet.to_string(index=False))
OZ.append("\n2) İkili karşılaştırmalar (Wilcoxon, Holm düzeltmeli p; r_rb > 0 ilk koşul lehine):")
OZ.append(test[["puanlayici", "olcut", "karsilastirma", "ort_fark", "r_rb", "p", "p_holm"]].to_string(index=False))
anlamli = test[test.p_holm < 0.05]
OZ.append("\nHolm düzeltmesinden sonra p < 0,05 olan karşılaştırma: " +
          ("yok" if anlamli.empty else "; ".join(f"{r.puanlayici} {r.olcut} {r.karsilastirma} (fark {r.ort_fark}, r_rb {r.r_rb}, p {r.p_holm})"
                                                 for r in anlamli.itertuples())))

OZ.append("\n3) Puanlayıcılar arası uyum (aynı rapor + ölçüt):")
gen = df.pivot_table(index=["akis_id", "kosul", "olcut"], columns="puanlayici", values="puan").reindex(columns=PUANLAYICI)
alfa = krippendorff.alpha(reliability_data=gen.T.values.astype(float), level_of_measurement="ordinal")
OZ.append(f"Krippendorff alfa (sıralı), tüm puanlayıcılar: {alfa:.3f}")
for a, b in itertools.combinations(PUANLAYICI, 2):
    ab = gen[[a, b]].dropna()
    al = krippendorff.alpha(reliability_data=ab.T.values.astype(float), level_of_measurement="ordinal")
    rho = stats.spearmanr(ab[a], ab[b]).statistic
    OZ.append(f"  {a} – {b}: alfa {al:.3f}, Spearman {rho:.2f} (n = {len(ab)})")
OZ.append("\n4) Puan dağılımı (her puanlayıcının verdiği 1-5 puanların payı):")
OZ.append((df.groupby("puanlayici")["puan"].value_counts(normalize=True).unstack().reindex(PUANLAYICI)
           .reindex(columns=[1, 2, 3, 4, 5]).fillna(0).round(2)).to_string())
OZ.append(f"\nEksik puan: {int(df.puan.isna().sum())} (Friedman/Wilcoxon ilgili akışı o ölçütte dışarıda bırakır)")
open(os.path.join(EV, "analiz.txt"), "w", encoding="utf-8").write("\n".join(OZ) + "\n")
print("\n".join(OZ))
