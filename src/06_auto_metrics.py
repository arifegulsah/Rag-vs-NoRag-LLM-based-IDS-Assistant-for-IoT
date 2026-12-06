# =============================================================================
#  TON_IoT — 06: OTOMATİK ÖLÇÜTLER (hakem gerektirmeyen, kodla doğrulanabilen ölçümler)
#  CPU yeterli. Colab'da tek hücre olarak ya da yerelde (TON_BASE ile) çalışır.
#
#  Her rapor için:
#    - deger_atif / deger_yanlis : raporun "öznitelik = değer" diye andığı değer sayısı ve akıştaki gerçek değere
#                                  uymayanlar (uydurma ya da yanlış okunmuş değer)
#    - ip_port_atif              : modele VERİLMEYEN kimliklere atıf: 'IP address', 'source IP', 'port number', host adı,
#                                  somut IP. Hata sayılmaz (yönetici IP'yi görür); modelin ne kadar genel önerdiğinin göstergesi.
#    - atif_sayisi, uydurma_atif : [C#] atıfları; bağlamda olmayan parçaya (norag'da her [C#]) yapılan atıf
#    - veri_farkindaligi         : TON_IoT'ye özgü bilgi (testbed araçları, 'TON_IoT', 'training data') anılması
#    - yuzde_istatistik          : '%' ile verilen istatistik sayısı (B3 profilinden alıntı göstergesi)
#    - syn_flood                 : ddos raporlarının 2. bölümünde ('neden bu sınıf') ders kitabı SYN flood /
#                                  half-open tarifine başvurma (önlem bölümündeki SYN cookie önerileri sayılmaz)
#  Girdi : GNIoTS - PROJE/secilmis_2ser_flowlar.csv, RAG/istemler.jsonl, RAG/llm_Qwen3-8B/yanitlar.jsonl
#  Çıktı : GNIoTS - PROJE/RAG/degerlendirme/otomatik_olcutler.csv, otomatik_ozet.txt
# =============================================================================
DRIVE_KLASOR = "GNIoTS - PROJE"
LLM_KLASOR   = "llm_Qwen3-8B"

import os, re, glob, json, time
import numpy as np
import pandas as pd

def proje_klasoru():
    try:
        from google.colab import drive  # noqa
        drive.mount("/content/drive")
        adaylar = [os.path.join("/content/drive/MyDrive", DRIVE_KLASOR)]
        adaylar += glob.glob(os.path.join("/content/drive/MyDrive", "*", DRIVE_KLASOR))
        adaylar = [a for a in adaylar if os.path.isdir(os.path.join(a, "RAG", LLM_KLASOR))]
        return adaylar[0]
    except ImportError:
        return os.environ.get("TON_BASE", ".")

KOK = proje_klasoru()
CIKTI = os.path.join(KOK, "RAG", "degerlendirme")
os.makedirs(CIKTI, exist_ok=True)

OZN = ["proto", "service", "duration", "src_bytes", "dst_bytes", "conn_state", "missed_bytes", "src_pkts",
       "src_ip_bytes", "dst_pkts", "dst_ip_bytes", "dns_qclass", "dns_qtype", "dns_rcode", "dns_AA", "dns_RD",
       "dns_RA", "dns_rejected", "ssl_version", "ssl_cipher", "ssl_resumed", "ssl_established", "http_trans_depth",
       "http_method", "http_version", "http_request_body_len", "http_response_body_len", "http_status_code",
       "http_orig_mime_types", "http_resp_mime_types", "weird_name", "weird_addl", "weird_notice"]
CONN = {"S0", "S1", "S2", "S3", "SF", "REJ", "RSTO", "RSTR", "RSTOS0", "RSTRH", "SH", "SHR", "OTH"}
# B1'deki testbed / saldırı üretim bilgisi (raporda geçerse veri setine özgü bilgi kullanılmış demektir)
VERI_TERIM = ["TON_IoT", "testbed", "training data", "training flows", "Scapy", "ufonet", "LOIC", "Nmap", "Nessus",
              "Metasploit", "EternalBlue", "Meterpreter", "sqlmap", "DVWA", "Security Shepherd", "XSSer", "Hydra",
              "CeWL", "Ettercap", "192.168.1."]

akis = pd.read_csv(os.path.join(KOK, "secilmis_2ser_flowlar.csv"), encoding="utf-8-sig", low_memory=False)
akis.columns = [c.strip() for c in akis.columns]
akis = akis.set_index("orijinal_satir")
istem = {(d["akis_id"], d["kosul"]): d for d in map(json.loads, open(os.path.join(KOK, "RAG", "istemler.jsonl"), encoding="utf-8"))}
yanit = [json.loads(l) for l in open(os.path.join(KOK, "RAG", LLM_KLASOR, "yanitlar.jsonl"), encoding="utf-8")]

ADI = "|".join(sorted(OZN, key=len, reverse=True))
BAGLAC = {"is", "=", ":", "of", "was", "are", "value", "at", "only", "just", "a", "an", "the", "equals", "set", "to",
          "with", "shows", "indicates", "being"}
SAYI = re.compile(r"^-?\d+(?:[.,]\d+)?$")

def temiz(t):
    return re.sub(r"[*`\"'“”()\[\]]", " ", t)

SOZ_SAYI = {"zero": "0", "one": "1", "two": "2", "three": "3"}
KAT_DEGER = {"T", "F", "tcp", "udp", "icmp", "-"}
KAT_KUCUK = {"dns", "http", "ssl", "ftp", "smb", "dhcp", "none", "get", "post"}

def deger_gibi(k):
    return bool(SAYI.match(k)) or k in CONN or k in KAT_DEGER or k.lower() in KAT_KUCUK

def degerleri_bul(metin):
    """'öznitelik ... değer' iddialarını yakalar: [(öznitelik, iddia edilen değer)]"""
    t = temiz(metin)
    out = []
    # "A and B are x and y (respectively)" kalıbı: değerler sırayla eşlenir
    ikili = re.compile(rf"\b({ADI})\b\s+and\s+\b({ADI})\b\s+(?:are|were|=)\s+(?:both\s+)?"
                       r"([A-Za-z0-9_.\-]+)(?:\s+and\s+([A-Za-z0-9_.\-]+))?")
    maske = []
    for m in ikili.finditer(t):
        a, b, va, vb = m.group(1), m.group(2), m.group(3).rstrip(".,"), (m.group(4) or m.group(3)).rstrip(".,")
        va, vb = SOZ_SAYI.get(va.lower(), va), SOZ_SAYI.get(vb.lower(), vb)
        if not (deger_gibi(va) and deger_gibi(vb)):
            continue
        out += [(a, va), (b, vb)]
        maske.append((m.start(), m.end()))
    for m in re.finditer(rf"(?<![-\w])({ADI})\b", t):
        if any(s0 <= m.start() < s1 for s0, s1 in maske):
            continue
        pencere = t[m.end(): m.end() + 45]
        sonraki = re.search(rf"\b({ADI})\b", pencere)          # pencere bir sonraki öznitelikte biter
        if sonraki:
            pencere = pencere[:sonraki.start()]
        baglac_goruldu = False
        for k in re.findall(r"[A-Za-z0-9_.\-/]+|=|:|,", pencere):
            k = SOZ_SAYI.get(k.rstrip(".").lower(), k.rstrip("."))
            if k == ",":
                break                                          # virgül: liste, değer iddiası değil
            if not k or k.lower() in BAGLAC:
                baglac_goruldu = True
                continue
            if SAYI.match(k):
                out.append((m.group(1), k))
            elif baglac_goruldu and deger_gibi(k):
                out.append((m.group(1), k))
            break                                              # yalnızca ilk anlamlı sözcüğe bakılır
    return out

def bolum2(t):
    """Raporun 2. bölümü ('Why this flow was classified ...'): 2. başlıktan 3. başlığa kadar"""
    m = re.search(r"(?:^|\n)\W*2\W.*?(?=\n\W*3\W)", t, flags=re.S)
    return m.group(0) if m else ""

def ayni_mi(iddia, gercek):
    g = str(gercek).strip()
    if SAYI.match(iddia.replace(",", ".")):
        try:
            gv = float(g)
        except ValueError:
            return False                                       # '-' (uygulanamaz) olan öznitelik için sayı iddiası
        iv = float(iddia.replace(",", "."))
        ondalik = len(iddia.split(".")[1]) if "." in iddia else 0
        return abs(round(gv, ondalik) - iv) < 1e-9 or abs(gv - iv) <= 1e-9 or \
               (gv != 0 and abs(gv - iv) / abs(gv) < 0.01)
    return iddia.lower() == g.lower()

satirlar = []
for y in yanit:
    r = akis.loc[y["orijinal_satir"]]
    t = y["yanit"]
    iddialar = degerleri_bul(t)
    yanlis = [(f, v, str(r[f]).strip()) for f, v in iddialar if not ayni_mi(v, r[f])]
    baglam = istem[(y["akis_id"], y["kosul"])]["user"]
    n_baglam = len(re.findall(r"^\[C\d+\] ", baglam, flags=re.M))
    atiflar = [int(x) for x in re.findall(r"C(\d+)", " ".join(re.findall(r"\[C\d+(?:\s*[,;]\s*C?\d+)*\]", t)))]
    ip_port = len(re.findall(r"\bIP address(?:es)?\b|\b(?:source|destination|src|dst|attacker'?s?|originating|offending|remote)"
                             r"\s+IPs?\b|\bIPs\b|\bport numbers?\b|\b(?:source|destination)\s+ports?\b|\bhost ?names?\b|"
                             r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", t, flags=re.I))
    satirlar.append(dict(
        akis_id=y["akis_id"], kosul=y["kosul"], tahmin=y["tahmin"], kelime=len(t.split()),
        deger_atif=len(iddialar), deger_yanlis=len(yanlis),
        yanlis_ornek="; ".join(f"{f}: dedi {v}, gerçek {g}" for f, v, g in yanlis[:3]),
        ip_port_atif=ip_port,
        atif_sayisi=len(atiflar), uydurma_atif=sum(1 for a in atiflar if a > n_baglam or a < 1),
        veri_farkindaligi=sum(len(re.findall(re.escape(k), t, flags=re.I)) for k in VERI_TERIM),
        yuzde_istatistik=len(re.findall(r"\d+(?:\.\d+)?\s?%", t)),
        syn_flood=bool(re.search(r"SYN[ -]?flood|half-open|SYN packets", bolum2(t), flags=re.I)) if y["tahmin"] == "ddos" else np.nan,
        bolum2_bulundu=bool(bolum2(t)),
    ))

df = pd.DataFrame(satirlar)
df.to_csv(os.path.join(CIKTI, "otomatik_olcutler.csv"), index=False, encoding="utf-8-sig")

g = df.groupby("kosul")
oz = pd.DataFrame({
    "rapor": g.size(),
    "deger_atif_ort": g.deger_atif.mean(),
    "deger_yanlis_top": g.deger_yanlis.sum(),
    "deger_dogruluk": 1 - g.deger_yanlis.sum() / g.deger_atif.sum(),
    "ip_port_rapor": g.ip_port_atif.apply(lambda s: int((s > 0).sum())),
    "atif_ort": g.atif_sayisi.mean(),
    "uydurma_atif_rapor": g.uydurma_atif.apply(lambda s: int((s > 0).sum())),
    "veri_farkindaligi_rapor": g.veri_farkindaligi.apply(lambda s: int((s > 0).sum())),
    "yuzde_istatistik_rapor": g.yuzde_istatistik.apply(lambda s: int((s > 0).sum())),
    "ddos_syn_flood": g.syn_flood.apply(lambda s: f"{int(s.sum())}/{int(s.notna().sum())}"),
    "bolum2_bulundu": g.bolum2_bulundu.sum(),
}).round(3)
OZ = [f"Otomatik ölçütler — {time.strftime('%Y-%m-%d %H:%M')} · {len(df)} rapor", "",
      "Koşul bazında (…_rapor sütunları: o özelliği en az bir kez gösteren rapor sayısı / 20):", oz.T.to_string(), "",
      "Yanlış değer örnekleri:"]
OZ += [f"  {r.akis_id} [{r.kosul}] {r.yanlis_ornek}" for r in df[df.deger_yanlis > 0].itertuples()]
open(os.path.join(CIKTI, "otomatik_ozet.txt"), "w", encoding="utf-8").write("\n".join(OZ) + "\n")
print("\n".join(OZ))
