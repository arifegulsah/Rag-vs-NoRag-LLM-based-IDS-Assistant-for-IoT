# =============================================================================
#  TON_IoT — RAG DİZİNİ + İSTEM ÜRETİMİ (LLM'e henüz gönderilmez)
#  Colab'da TEK HÜCREYE yapıştırıp çalıştırın.
#
#  Girdi : GNIoTS - PROJE/secilmis_2ser_flowlar.csv          (20 akış)
#          GNIoTS - PROJE/MODEL/on_isleme.joblib, oznitelik_onemleri.csv
#          GNIoTS - PROJE/bilgi_tabani/  (class_cards/, A_katmani/, ortak_istem/)
#  Çıktı : GNIoTS - PROJE/RAG/
#          - parcalar.csv        bilgi tabanının parçaları (chunk) + hangi sınıfa ait oldukları
#          - gomme.npy           parçaların MiniLM vektörleri
#          - istemler.jsonl      her akış x koşul için system + user istemi (LLM adımı bunu okuyacak)
#          - getirme.csv         RAG koşulunda hangi parça getirildi, benzerlik skoru, kaynağı
#          - ornek_istemler/     her akış x koşul için okunabilir .txt
#          - ozet.txt
#  Koşullar: norag (bağlam yok) · kart (tahmin sınıfının kartı tamamı) · rag (sınıfa filtreli vektör araması)
# =============================================================================
DRIVE_KLASOR = "GNIoTS - PROJE"
AKIS_CSV     = "secilmis_2ser_flowlar.csv"
MODEL_KLASOR = "MODEL"
CIKTI_KLASOR = "RAG"
GOMME_MODELI = "sentence-transformers/all-MiniLM-L6-v2"
KOTA         = {"B-card": 2, "A": 2, "A-shared": 2}   # RAG: her havuzdan en ilgili kaç parça (toplam K=6)
PARCA_KELIME = 150    # bir parçanın en fazla kelime sayısı (MiniLM 256 token sınırının altında kalsın)
ORTUSME      = 30     # uzun bölümler bölünürken parçalar arası örtüşme (kelime)
SORGU_OZN    = 10     # sorguya girecek en önemli öznitelik sayısı (yalnız '-' olmayanlar)
KOSULLAR     = ["norag", "kart", "rag"]

import os, sys, re, glob, json, time, subprocess
import numpy as np
import pandas as pd
import joblib

# ----------------------------------------------------------------- klasörler
def proje_klasoru():
    try:
        from google.colab import drive  # noqa
        drive.mount("/content/drive")
        adaylar = [os.path.join("/content/drive/MyDrive", DRIVE_KLASOR)]
        adaylar += glob.glob(os.path.join("/content/drive/MyDrive", "*", DRIVE_KLASOR))
        adaylar += glob.glob(os.path.join("/content/drive/MyDrive", "*", "*", DRIVE_KLASOR))
        adaylar += glob.glob(os.path.join("/content/drive/Shareddrives", "*", DRIVE_KLASOR))
        adaylar = [a for a in adaylar if os.path.isfile(os.path.join(a, AKIS_CSV))]
        if not adaylar:
            raise FileNotFoundError(f"Drive'da '{DRIVE_KLASOR}/{AKIS_CSV}' bulunamadı.")
        return adaylar[0], "/content/drive"
    except ImportError:
        k = os.environ.get("TON_BASE", ".")
        return k, k

KOK, DRIVE_KOK = proje_klasoru()
BT = os.path.join(KOK, "bilgi_tabani")
if not os.path.isdir(os.path.join(BT, "A_katmani")):
    bulunan = [p for p in glob.glob(os.path.join(DRIVE_KOK, "**", "bilgi_tabani"), recursive=True)
               if os.path.isdir(os.path.join(p, "A_katmani"))]
    if not bulunan:
        raise FileNotFoundError("A_katmani içeren bilgi_tabani klasörü bulunamadı.")
    BT = bulunan[0]
KART_DIR = os.path.join(BT, "class_cards")
if not glob.glob(os.path.join(KART_DIR, "*.md")):
    raise FileNotFoundError(f"Kartlar bulunamadı: {KART_DIR}  (class_cards.zip içeriğini buraya koyun)")
CIKTI = os.path.join(KOK, CIKTI_KLASOR)
os.makedirs(os.path.join(CIKTI, "ornek_istemler"), exist_ok=True)
print("Proje       :", KOK)
print("bilgi_tabani:", BT)
print("Çıktı       :", CIKTI)

pp = joblib.load(os.path.join(KOK, MODEL_KLASOR, "on_isleme.joblib"))
OZN, SINIFLAR = list(pp["oznitelikler"]), list(pp["siniflar"])
onem = pd.read_csv(os.path.join(KOK, MODEL_KLASOR, "oznitelik_onemleri.csv"), index_col=0)
ONEM_SIRASI = onem.sort_values("perm_macroF1_ort", ascending=False).index.tolist()

# ================================================================= 1) PARÇALAMA
BASLIK_TR_EN = {"Tanım": "Description", "Önkoşullar": "Prerequisites", "Sonuçlar": "Consequences",
                "Yürütme akışı": "Execution flow", "Tespit (ATT&CK detection strategies)": "Detection",
                "Önlemler (ATT&CK mitigations)": "Mitigations", "Önlemler (CAPEC mitigations)": "Mitigations"}
META = re.compile(r"^(Kaynak|Lisans|Taktik|Soyutlama|Eşleme kuralı|_Eşleşme)\b")
ORTAK_AD = {"cisa_ddos_2024.txt": "CISA/FBI/MS-ISAC, Understanding and Responding to DDoS Attacks (2024)",
            "cisa_stopransomware_2023.txt": "CISA/FBI/NSA/MS-ISAC, #StopRansomware Guide (2023)",
            "nist_sp800-115.txt": "NIST SP 800-115, Technical Guide to Information Security Testing and Assessment",
            "nist_sp800-61r3.txt": "NIST SP 800-61r3, Incident Response Recommendations",
            "rfc2827.txt": "RFC 2827 (BCP 38), Network Ingress Filtering",
            "rfc4987.txt": "RFC 4987, TCP SYN Flooding Attacks and Common Mitigations"}

def pencereler(kelimeler):
    if len(kelimeler) <= PARCA_KELIME:
        return [kelimeler]
    adim, out = PARCA_KELIME - ORTUSME, []
    for i in range(0, len(kelimeler), adim):
        out.append(kelimeler[i:i + PARCA_KELIME])
        if i + PARCA_KELIME >= len(kelimeler):
            break
    return out

COP_BASLIK = re.compile(r"References|Related Articles|Acknowledg|Authors' Addresses|Full Copyright|"
                        r"Intellectual Property|Table of Contents|^Contents|Status of this Memo|Copyright Notice", re.I)
def cop_mu(baslik, metin):
    """Bilgi taşımayan parçalar: kaynakça/telif/içindekiler bölümleri, link yığınları, nokta dizili içindekiler sayfaları"""
    if COP_BASLIK.search(baslik.split(" — ")[-1].split(", §")[-1]):
        return True
    k = metin.split()
    linkler = sum(1 for w in k if "http" in w or w.startswith("[RFC") or w.startswith("[http"))
    return linkler >= 3 and linkler / max(len(k), 1) > 0.03 or metin.count("....") >= 5

PARCALAR, ATILAN = [], []
def ekle(siniflar, katman, dosya, baslik, metin):
    k = metin.split()
    if len(k) < 15:            # neredeyse boş bölümler atlanır
        return
    if cop_mu(baslik, metin):
        ATILAN.append(f"{dosya} :: {baslik}")
        return
    for j, w in enumerate(pencereler(k)):
        PARCALAR.append(dict(siniflar=";".join(siniflar), katman=katman, dosya=dosya,
                             baslik=baslik + (f" (part {j+1})" if len(k) > PARCA_KELIME else ""),
                             kelime=len(w), metin=" ".join(w)))

def md_bolumler(metin):
    """Markdown'ı başlıklarına göre (## / ###) bölümlere ayırır; [(başlık_yolu, metin)]"""
    metin = re.sub(r"<!--.*?-->", "", metin, flags=re.S)
    baslik1, yol, buf, out = "", [], [], []
    def bosalt():
        if buf:
            out.append((" — ".join([b for b in [baslik1] + yol if b]), "\n".join(buf)))
    for satir in metin.splitlines():
        m = re.match(r"^(#{1,4})\s+(.*)", satir)
        if m:
            bosalt(); buf.clear()
            seviye, ad = len(m.group(1)), BASLIK_TR_EN.get(m.group(2).strip(), m.group(2).strip())
            if seviye == 1:
                baslik1, yol = ad, []
            else:
                yol = yol[:seviye - 2] + [ad]
            continue
        if META.match(satir.strip()):
            continue
        buf.append(satir)
    bosalt()
    return out

# --- class card'lar (B katmanı): bölüm başına bir parça, "Sources" hariç
KART_METIN = {}
for p in sorted(glob.glob(os.path.join(KART_DIR, "*.md"))):
    s = os.path.splitext(os.path.basename(p))[0]
    KART_METIN[s] = []
    for baslik, metin in md_bolumler(open(p, encoding="utf-8").read()):
        if baslik.endswith("Sources"):
            continue
        KART_METIN[s].append((baslik, " ".join(metin.split())))
        ekle([s], "B-card", f"class_cards/{s}.md", baslik, metin)

# --- A katmanı: her sınıfın klasöründeki ATT&CK / CAPEC / D3FEND / OWASP dosyaları
ORTAK_SINIF = {}
for d in sorted(glob.glob(os.path.join(BT, "A_katmani", "*"))):
    s = os.path.basename(d)
    if s.startswith("_") or not os.path.isdir(d):
        continue
    readme = os.path.join(d, "README.md")
    if os.path.isfile(readme):            # README'de listelenen ortak belgeler bu sınıfa etiketlenir
        for ad in re.findall(r"^- (\S+\.txt)", open(readme, encoding="utf-8").read(), flags=re.M):
            ORTAK_SINIF.setdefault(ad, []).append(s)
    for p in sorted(glob.glob(os.path.join(d, "*.md"))):
        if os.path.basename(p) == "README.md":
            continue
        for baslik, metin in md_bolumler(open(p, encoding="utf-8").read()):
            ekle([s], "A", f"A_katmani/{s}/{os.path.basename(p)}", baslik, metin)

# --- ortak belgeler: PDF kaynaklılar sayfa sayfa, RFC'ler bölüm bölüm
for ad, sinif_listesi in ORTAK_SINIF.items():
    p = os.path.join(BT, "A_katmani", "_ortak_belgeler", ad)
    if not os.path.isfile(p):
        print("UYARI: ortak belge yok:", ad); continue
    ham = re.sub(r"(?m)^# .*$", "", open(p, encoding="utf-8").read())   # dosya başlığındaki kaynak satırları
    ham = re.sub(r"TLP:CLEAR|Page \| \d+", " ", ham)
    if "\f" in ham:
        for i, sayfa in enumerate(ham.split("\f"), start=1):
            ekle(sinif_listesi, "A-shared", f"_ortak_belgeler/{ad}", f"{ORTAK_AD.get(ad, ad)}, p.{i}", sayfa)
    else:
        bolum, buf = "front matter", []
        for satir in ham.splitlines():
            m = re.match(r"^(\d+(?:\.\d+)*)\.?\s{1,3}([A-Z].*)", satir)
            if m and len(satir) < 80:
                ekle(sinif_listesi, "A-shared", f"_ortak_belgeler/{ad}", f"{ORTAK_AD.get(ad, ad)}, §{bolum}", "\n".join(buf))
                bolum, buf = f"{m.group(1)} {m.group(2).strip()}", []
            buf.append(satir)
        ekle(sinif_listesi, "A-shared", f"_ortak_belgeler/{ad}", f"{ORTAK_AD.get(ad, ad)}, §{bolum}", "\n".join(buf))

parca_df = pd.DataFrame(PARCALAR)
parca_df.insert(0, "parca_id", [f"P{i:04d}" for i in range(len(parca_df))])
parca_df.to_csv(os.path.join(CIKTI, "parcalar.csv"), index=False, encoding="utf-8-sig")
print(f"\nParça sayısı: {len(parca_df):,}  (bilgi taşımadığı için atılan parça: {len(ATILAN)})")
print(parca_df.groupby("katman").size().to_string())

# ================================================================= 2) GÖMME + FAISS
def gom(metinler):
    if os.environ.get("RAG_TEST_GOMME"):            # yalnızca internetsiz yerel test için
        from sklearn.feature_extraction.text import HashingVectorizer
        v = HashingVectorizer(n_features=384, alternate_sign=False, norm="l2").transform(metinler)
        return v.toarray().astype("float32")
    from sentence_transformers import SentenceTransformer
    global _MODEL
    if "_MODEL" not in globals():
        _MODEL = SentenceTransformer(GOMME_MODELI)
    return _MODEL.encode(metinler, batch_size=64, normalize_embeddings=True,
                         show_progress_bar=False).astype("float32")

try:
    import faiss
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "faiss-cpu"], check=True)
    import faiss

# gömülen metin = "başlık: metin" (başlık, parçanın neyle ilgili olduğunu modele söyler)
t0 = time.time()
E = gom((parca_df["baslik"] + ": " + parca_df["metin"]).tolist())
np.save(os.path.join(CIKTI, "gomme.npy"), E)
print(f"Gömme: {E.shape} ({time.time()-t0:.0f} sn)")

# Havuz = (sınıf, katman). Arama yalnızca tahmin edilen sınıfın havuzlarında yapılır ve her havuzdan
# KOTA kadar parça alınır; böylece büyük belgeler (NIST, OWASP) kartı ve ATT&CK/CAPEC'i bastıramaz.
# Bir havuz kotasını dolduramazsa (ör. normal'in A katmanı yok) eksik kalan yer, kalan en iyi parçalarla doldurulur.
K = sum(KOTA.values())
INDEKS = {}
sinif_maske = {s: parca_df["siniflar"].str.split(";").apply(lambda l, s=s: s in l).values for s in SINIFLAR}
for s in SINIFLAR:
    for katman in KOTA:
        satirlar = np.where(sinif_maske[s] & (parca_df["katman"] == katman).values)[0]
        if len(satirlar):
            ix = faiss.IndexFlatIP(E.shape[1])      # normalize vektörlerde iç çarpım = kosinüs benzerliği
            ix.add(E[satirlar])
            INDEKS[(s, katman)] = (ix, satirlar)

def getir(sinif, q):
    qv = gom([q])
    adaylar = []                                   # (skor, satır, havuz içi sıra)
    for katman in KOTA:
        if (sinif, katman) not in INDEKS:
            continue
        ix, satirlar = INDEKS[(sinif, katman)]
        skor, sira = ix.search(qv, min(K, len(satirlar)))
        adaylar += [(float(sk), int(satirlar[j]), n, katman) for n, (sk, j) in enumerate(zip(skor[0], sira[0]))]
    secilen = [a for a in adaylar if a[2] < KOTA[a[3]]]
    kalan = sorted([a for a in adaylar if a[2] >= KOTA[a[3]]], reverse=True)
    secilen += kalan[:max(0, K - len(secilen))]
    return sorted(secilen, reverse=True)[:K]       # isteme benzerlik sırasıyla girer

# ================================================================= 3) İSTEM ŞABLONU
sozluk = open(os.path.join(BT, "ortak_istem", "oznitelik_sozlugu.md"), encoding="utf-8").read()
sozluk = re.sub(r"<!--.*?-->", "", sozluk, flags=re.S)
sozluk = sozluk.split("## Fields present in the raw record")[0].strip()   # ham kimlik alanları isteme girmez
CONN = dict(re.findall(r"^- \*\*(\w+)\*\*: (.+)$", sozluk.split("## conn_state codes")[1], flags=re.M))

SYSTEM = """You are a network security assistant that helps a network administrator understand alerts raised by a machine-learning intrusion detection system (IDS) in an IoT network.

For each alert you receive one network flow (a Zeek connection record described by 33 features), the attack class predicted by a Random Forest classifier, and the classifier's confidence. A feature dictionary explains every feature.

Write a short report in English with exactly these three sections:
1. What this attack is: explain the predicted class in 2-4 sentences.
2. Why this flow was classified this way: point to the specific feature values of this flow that are consistent with the predicted class and explain what each value means. Quote the values exactly as given. If some values do not fit the predicted class, say so.
3. What the administrator should do: concrete actions under the headings Immediately, Short term and Long term.

Rules:
- Use only the feature values given for this flow. Do not invent values; IP addresses, ports, payloads and host names are not available to you.
- If a REFERENCE CONTEXT section is provided, base your answer on it where it is relevant and cite the passages you use by their IDs in square brackets, e.g. [C2]. Do not cite anything else.
- Keep the report under 350 words."""

def deger_yaz(v):
    if isinstance(v, float):
        return f"{v:g}"
    return str(v).strip()

def akis_blogu(r):
    satir, yok = [], []
    for c in OZN:
        v = deger_yaz(r[c])
        if v == "-":
            yok.append(c)
        elif c == "conn_state" and v in CONN:
            satir.append(f"- {c}: {v}  ({CONN[v]})")
        else:
            satir.append(f"- {c}: {v}")
    blok = "\n".join(satir)
    if yok:
        blok += "\n- Not applicable in this flow ('-'): " + ", ".join(yok)
    return blok

def sorgu(r, sinif):
    parcalar = []
    for c in ONEM_SIRASI:
        v = deger_yaz(r[c])
        if v == "-":
            continue
        parcalar.append(f"{c} = {v}" + (f" ({CONN[v]})" if c == "conn_state" and v in CONN else ""))
        if len(parcalar) == SORGU_OZN:
            break
    return f"{sinif} attack. Network flow with " + "; ".join(parcalar)

def baglam_blogu(liste):
    # liste: [(başlık, metin)] -> [C1] (başlık) metin
    return "## REFERENCE CONTEXT\n\n" + "\n\n".join(f"[C{i}] ({b})\n{m}" for i, (b, m) in enumerate(liste, 1))

def user_istemi(r, sinif, p, baglam=None):
    u = (f"## Feature dictionary\n\n{sozluk}\n\n"
         f"## Alert\n\nPredicted class: {sinif}\nClassifier confidence: {p:.2f}\n\n"
         f"Flow features:\n{akis_blogu(r)}\n\n")
    if baglam:
        u += baglam + "\n\n"
    return u + "Write the report."

# ================================================================= 4) AKIŞLAR -> İSTEMLER
akis = pd.read_csv(os.path.join(KOK, AKIS_CSV), encoding="utf-8-sig", low_memory=False)
akis.columns = [c.strip() for c in akis.columns]
eksik = [c for c in OZN if c not in akis.columns]
assert not eksik, f"Akış dosyasında eksik öznitelik: {eksik}"

kayitlar, getirme = [], []
for _, r in akis.iterrows():
    sinif, p = str(r["tahmin"]), float(r["p_tahmin"])
    aid = f"{int(r['orijinal_satir'])}_{sinif}"
    for kosul in KOSULLAR:
        meta = []
        if kosul == "norag":
            baglam = None
        elif kosul == "kart":
            baglam = baglam_blogu([(f"Class card: {sinif} — {b}", m) for b, m in KART_METIN[sinif]])
        else:
            q = sorgu(r, sinif)
            sec = getir(sinif, q)
            secilen = parca_df.iloc[[a[1] for a in sec]]
            baglam = baglam_blogu(list(zip(secilen["baslik"], secilen["metin"])))
            for i, ((_, pr), sk) in enumerate(zip(secilen.iterrows(), [a[0] for a in sec]), 1):
                meta.append(pr["parca_id"])
                getirme.append(dict(akis_id=aid, gercek=r["gercek"], tahmin=sinif, sira=i, etiket=f"C{i}",
                                    parca_id=pr["parca_id"], skor=round(float(sk), 4), katman=pr["katman"],
                                    dosya=pr["dosya"], baslik=pr["baslik"], sorgu=q))
        u = user_istemi(r, sinif, p, baglam)
        kayitlar.append(dict(akis_id=aid, orijinal_satir=int(r["orijinal_satir"]), gercek=r["gercek"],
                             tahmin=sinif, p_tahmin=p, kosul=kosul, getirilen=meta,
                             system=SYSTEM, user=u, kelime=len((SYSTEM + " " + u).split())))
        with open(os.path.join(CIKTI, "ornek_istemler", f"{aid}__{kosul}.txt"), "w", encoding="utf-8") as f:
            f.write("=== SYSTEM ===\n" + SYSTEM + "\n\n=== USER ===\n" + u + "\n")

with open(os.path.join(CIKTI, "istemler.jsonl"), "w", encoding="utf-8") as f:
    for k in kayitlar:
        f.write(json.dumps(k, ensure_ascii=False) + "\n")
get_df = pd.DataFrame(getirme)
get_df.to_csv(os.path.join(CIKTI, "getirme.csv"), index=False, encoding="utf-8-sig")

# ================================================================= 5) ÖZET
ist = pd.DataFrame(kayitlar)
OZET = [f"RAG dizini + istem üretimi — {time.strftime('%Y-%m-%d %H:%M')}",
        f"Gömme modeli: {GOMME_MODELI if not os.environ.get('RAG_TEST_GOMME') else 'TEST (hashing)'} · K={K} {KOTA} · "
        f"parça ≤{PARCA_KELIME} kelime, örtüşme {ORTUSME}",
        f"Parça: {len(parca_df):,}  ({', '.join(f'{k}={v}' for k, v in parca_df['katman'].value_counts().items())})"
        f" · atılan (kaynakça/link/içindekiler): {len(ATILAN)}",
        "Sınıf başına aranabilir parça (kart/A/ortak): " + ", ".join(
            f"{s}=" + "/".join(str(len(INDEKS[(s, k)][1])) if (s, k) in INDEKS else "0" for k in KOTA) for s in SINIFLAR),
        f"Akış: {akis['orijinal_satir'].nunique()}  · istem: {len(ist)} ({len(KOSULLAR)} koşul)", "",
        "İstem uzunluğu (kelime, ortalama [min-max]):"]
for kosul in KOSULLAR:
    w = ist.loc[ist.kosul == kosul, "kelime"]
    OZET.append(f"  {kosul:6s} {w.mean():6.0f} [{w.min()}-{w.max()}]")
OZET += ["", "RAG'de getirilen parçaların katmanı (pay):"]
OZET += ["  " + l for l in (get_df["katman"].value_counts(normalize=True).round(3)).to_string().splitlines()]
OZET += ["", "Akış başına kart parçası sayısı (RAG):"]
kartli = get_df.assign(kart=get_df.katman.eq("B-card")).groupby("akis_id")["kart"].sum()
OZET += ["  " + l for l in kartli.to_string().splitlines()]
OZET += ["", "İlk akışın getirdiği parçalar:"]
ilk = get_df[get_df.akis_id == get_df.akis_id.iloc[0]]
OZET += [f"  sorgu: {ilk.sorgu.iloc[0]}"]
OZET += [f"  {r.etiket} {r.skor:.3f} {r.katman:8s} {r.baslik}" for r in ilk.itertuples()]
open(os.path.join(CIKTI, "ozet.txt"), "w", encoding="utf-8").write("\n".join(OZET) + "\n")
print("\n" + "\n".join(OZET))
print("\nBitti. Çıktılar:", CIKTI)
