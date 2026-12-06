"""TON_IoT bilgi tabanı — A katmanı ham kaynak dosyalarını üretir.

Kaynaklar (hepsi resmî, makine okunur, sürümlü):
  * MITRE ATT&CK Enterprise 20.1  (github.com/mitre-attack/attack-stix-data)
  * MITRE CAPEC 2.1 STIX          (github.com/mitre/cti)
  * MITRE D3FEND ontolojisi        (github.com/d3fend/d3fend-ontology, d3fend-protege.ttl)
  * OWASP Cheat Sheet Series       (github.com/OWASP/CheatSheetSeries, CC BY-SA 4.0)
"""
import json, re, os, csv, html, shutil, datetime
import rdflib
from rdflib import RDFS, OWL, RDF

# Depo kökü (bilgi_tabani'nin bir üstü). İndirilen ham kaynaklar <kök>/raw/ altında beklenir (git'e girmez).
KOK = os.environ.get("KB_ROOT", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.environ.get("KB_RAW", f"{KOK}/raw")
OUT = f"{KOK}/bilgi_tabani/A_katmani"
BUGUN = datetime.date.today().isoformat()

# ---------------------------------------------------------------- eşleme
# Her TON_IoT sınıfı için seçilen kaynak kimlikleri (Moustafa 2021 saldırı senaryolarına göre).
ESLEME = {
    "scanning":   dict(attack=["T1046", "T1595", "T1595.001", "T1595.002"],
                       capec=["CAPEC-169", "CAPEC-300", "CAPEC-310"], owasp=[]),
    "dos":        dict(attack=["T1498", "T1498.001", "T1499", "T1499.001", "T1499.002"],
                       capec=["CAPEC-125", "CAPEC-482", "CAPEC-469"], owasp=["Denial_of_Service"]),
    "ddos":       dict(attack=["T1498", "T1498.001", "T1498.002", "T1499", "T1499.001", "T1499.002"],
                       capec=["CAPEC-125", "CAPEC-482", "CAPEC-469"], owasp=["Denial_of_Service"]),
    "injection":  dict(attack=["T1190"], capec=["CAPEC-66"],
                       owasp=["SQL_Injection_Prevention", "Injection_Prevention", "Input_Validation"]),
    "xss":        dict(attack=["T1190"], capec=["CAPEC-63"],
                       owasp=["Cross_Site_Scripting_Prevention", "Input_Validation"]),
    "password":   dict(attack=["T1110", "T1110.001"],
                       capec=["CAPEC-112", "CAPEC-49", "CAPEC-16"],
                       owasp=["Authentication", "Credential_Stuffing_Prevention", "Multifactor_Authentication"]),
    "backdoor":   dict(attack=["T1547.001", "T1571", "T1095"], capec=[], owasp=[]),
    "ransomware": dict(attack=["T1486", "T1490", "T1210"], capec=[], owasp=[]),
    "mitm":       dict(attack=["T1557", "T1557.002", "T1557.003"],
                       capec=["CAPEC-94", "CAPEC-158"], owasp=[]),
    "normal":     dict(attack=[], capec=[], owasp=[]),
}
# Gerekçeler: Moustafa (2021) Bölüm 4.1 ve Booij vd. (2022) Bölüm III.A'daki saldırı senaryolarına göre.
GEREKCE = {
    "scanning":   "Nessus ve Nmap ile 192.168.1.0/24 alt ağı, açık MQTT broker ve zafiyetli PHP sitesi tarandı (Moustafa 2021, s.7) -> servis keşfi T1046, aktif tarama T1595(.001/.002).",
    "dos":        "Tek tek saldırgan makinelerden (192.168.1.30, .31, .39) Scapy betikleriyle TCP paket taşkını (Moustafa 2021, s.7) -> ağ taşkını T1498.001, OS/servis tüketimi T1499.001/.002.",
    "ddos":       "Çok sayıda saldırgan makineden (.30, .31, .34-.38) Scapy ve ufonet ile LOIC/HTTP, slowloris, SYN, smurf, xmas vb. taşkınlar (Moustafa 2021, s.7) -> T1498.001, yansıtma/smurf T1498.002, HTTP/slowloris T1499.002.",
    "injection":  "sqlmap vb. ile DVWA ve Security Shepherd web uygulamalarına SQL injection, istemci tarafı enjeksiyon, kırık kimlik doğrulama (Moustafa 2021, s.7) -> T1190, CAPEC-66. Komut enjeksiyonu bildirilmediği için T1059/CAPEC-88 çıkarıldı.",
    "xss":        "XSSer aracıyla DVWA ve Security Shepherd sayfalarına betik enjeksiyonu (Moustafa 2021, s.7). ATT&CK'te ayrı teknik yok; T1190 altında, ayrım CAPEC-63 ile.",
    "password":   "Hydra (ör. FTP 192.168.1.152) ve CeWL (DVWA HTTP Digest) ile sözlük tabanlı parola deneme (Moustafa 2021, s.7) -> T1110.001. Parola püskürtme bildirilmediği için T1110.003 çıkarıldı.",
    "backdoor":   "Metasploit 'run persistence' betiğiyle ele geçirilmiş makinelerde kalıcılık (saldırganlar .33, .37; Moustafa 2021, s.7). Kalıcılık mekanizması kayıt defteri Run anahtarı (T1547.001); ağda görünen kısmı standart dışı porttan (4444/8080) ham TCP C2 (T1571, T1095).",
    "ransomware": "Metasploit ile Windows makinelerde SMB zafiyeti EternalBlue sömürülerek (T1210) fidye yazılımı (T1486, T1490); saldırganlar .33, .37 (Moustafa 2021, s.7).",
    "mitm":       "Ettercap ile ARP spoofing (T1557.002), DHCP spoofing (T1557.003), ICMP yönlendirme ve port stealing (ATT&CK alt tekniği yok, T1557 altında); saldırganlar .31, .34 (Moustafa 2021, s.7).",
    "normal":     "Saldırı değil; A katmanında kaynak yok. Normal trafik: orkestrasyon sunucusu (DNS, HTTP(S), DHCP, e-posta, Kerberos, FTP, Ostinato trafik üreteci), MQTT/node-red IoT servisleri (Moustafa 2021, s.5-7). Yalnızca B katmanı.",
}
# Kullanıcının yüklediği belgeler (_ortak_belgeler/) ve sınıflara göre ilgili bölümler
ORTAK = {
    "cisa_ddos_2024": ("CISA/FBI/MS-ISAC, Understanding and Responding to Distributed Denial-of-Service Attacks (Mart 2024)",
                       "TLP:CLEAR, ABD kamu belgesi; kısıtsız dağıtılabilir", "https://www.cisa.gov/resources-tools/resources/understanding-and-responding-distributed-denial-service-attacks"),
    "cisa_stopransomware_2023": ("CISA/FBI/NSA/MS-ISAC, #StopRansomware Guide (Ekim 2023)",
                       "TLP:CLEAR, ABD kamu belgesi; kısıtsız dağıtılabilir", "https://www.cisa.gov/stopransomware/ransomware-guide"),
    "nist_sp800-61r3": ("NIST SP 800-61r3, Incident Response Recommendations and Considerations for Cybersecurity Risk Management (Nisan 2025)",
                       "ABD'de telif kapsamı dışı (NIST); atıf rica edilir", "https://doi.org/10.6028/NIST.SP.800-61r3"),
    "nist_sp800-115": ("NIST SP 800-115, Technical Guide to Information Security Testing and Assessment (Eylül 2008)",
                       "ABD'de telif kapsamı dışı (NIST); atıf rica edilir", "https://doi.org/10.6028/NIST.SP.800-115"),
    "rfc4987": ("RFC 4987, TCP SYN Flooding Attacks and Common Mitigations (Ağustos 2007)",
                "IETF Trust; değiştirilmeden çoğaltılabilir", "https://www.rfc-editor.org/rfc/rfc4987"),
    "rfc2827": ("RFC 2827 / BCP 38, Network Ingress Filtering (Mayıs 2000)",
                "Internet Society; telif bildirimiyle tamamen çoğaltılabilir", "https://www.rfc-editor.org/rfc/rfc2827"),
}
EK = {
    "dos":        [("cisa_ddos_2024", "tamamı: DoS/DDoS ayrımı (s.4), üç teknik tipi (s.5-8), önleme (s.9-10), belirtiler (s.11-12), müdahale (s.12-13), sonrası (s.14-15)"),
                   ("rfc4987", "Bölüm 2.2 (SYN flood işleyişi), Bölüm 3 (savunmalar: filtreleme, backlog, SYN cache, SYN cookies, firewall/proxy)"),
                   ("rfc2827", "sahte kaynak adresli taşkınlara karşı giriş filtreleme (Bölüm 2-3)")],
    "ddos":       [("cisa_ddos_2024", "tamamı (bkz. dos)"),
                   ("rfc4987", "Bölüm 2.2 ve 3"),
                   ("rfc2827", "Bölüm 2-3, 6 (sahte kaynak adresli DDoS ve smurf/ICMP taşkınları)")],
    "scanning":   [("nist_sp800-115", "Bölüm 4.1 (ağ keşfi), 4.2 (port ve servis tanımlama, OS parmak izi), 4.3 (zafiyet tarama), Tablo 4-1")],
    "password":   [("nist_sp800-115", "Bölüm 5.1 (parola kırma: sözlük, hibrit, kaba kuvvet)"),
                   ("cisa_stopransomware_2023", "'Initial Access Vector: Compromised Credentials' (s.9-10): MFA, hesap kilitleme, 15+ karakter parola, başarısız giriş izleme")],
    "ransomware": [("cisa_stopransomware_2023", "tamamı; özellikle SMB sertleştirme (s.8-9, EternalBlue ile ilgili), yedekleme (s.5-6), müdahale kontrol listesi (s.21-27)"),
                   ("nist_sp800-61r3", "RS.MI (sınırlama/temizleme), RC.RP (kurtarma) satırları")],
    "backdoor":   [("cisa_stopransomware_2023", "müdahale adımı 15: dıştan-içe/içten-dışa kalıcılık mekanizmaları (s.26); RMM ve C2 tespiti (s.12, 16, 22-23)"),
                   ("nist_sp800-61r3", "RS.MI-02 (temizleme: kalıcılık mekanizmalarının kaldırılması), DE.CM-01 (ağ izleme)")],
    "mitm":       [("cisa_stopransomware_2023", "tehdit avı: uç noktalar arası beklenmeyen iletişim, ARP zehirlenmesi (s.23)"),
                   ("nist_sp800-61r3", "DE.CM-01, RS.MI satırları")],
    "injection":  [("nist_sp800-115", "Ek C (uygulama güvenliği testi), Bölüm 5.2 'Insufficient Input Validation' (SQL injection)")],
    "xss":        [("nist_sp800-115", "Ek C (uygulama güvenliği testi)")],
    "normal":     [],
}
OWASP_URL = "https://cheatsheetseries.owasp.org/cheatsheets/{}_Cheat_Sheet.html"

def temiz(m):
    """ATT&CK/CAPEC metnini sadeleştirir: alıntı etiketleri, markdown linkleri, HTML."""
    if not m:
        return ""
    m = re.sub(r"\(Citation:[^)]*\)", "", m)
    m = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"\1", m)
    m = re.sub(r"</?xhtml:[^>]+>", " ", m)
    m = re.sub(r"<li>", "\n- ", m)
    m = re.sub(r"<h3>", "\n\n", m)
    m = re.sub(r"<[^>]+>", " ", m)
    m = html.unescape(m)
    m = re.sub(r"[ \t]+", " ", m)
    m = re.sub(r" *\n *", "\n", m)
    m = re.sub(r"\n{3,}", "\n\n", m)
    return m.strip()

# ---------------------------------------------------------------- ATT&CK
att = json.load(open(f"{RAW}/enterprise-attack-20.1.json"))["objects"]
att_ref = {o["id"]: o for o in att}
att_id = {}
for o in att:
    if o["type"] in ("attack-pattern", "course-of-action"):
        for r in o.get("external_references", []):
            if r.get("source_name") == "mitre-attack":
                att_id[r["external_id"]] = o
rel_hedef = {}
for r in att:
    if r["type"] == "relationship" and not r.get("revoked") and not r.get("x_mitre_deprecated"):
        rel_hedef.setdefault(r["target_ref"], []).append(r)

def ext(o, kaynak):
    for r in o.get("external_references", []):
        if r.get("source_name") == kaynak:
            return r.get("external_id"), r.get("url")
    return None, None

def attack_md(tid):
    t = att_id[tid]
    _, url = ext(t, "mitre-attack")
    taktik = ", ".join(k["phase_name"] for k in t.get("kill_chain_phases", []))
    s = [f"# {tid} {t['name']}",
         "",
         f"Kaynak: MITRE ATT&CK Enterprise v20.1 · teknik sürümü {t.get('x_mitre_version')} · {url}",
         f"Lisans: MITRE ATT&CK Terms of Use (atıfla çoğaltma serbest). © The MITRE Corporation.",
         f"Taktik: {taktik} · Platformlar: {', '.join(t.get('x_mitre_platforms', []))}",
         "", "## Tanım", "", temiz(t.get("description"))]
    mit, det = [], []
    for r in rel_hedef.get(t["id"], []):
        src = att_ref.get(r["source_ref"])
        if not src:
            continue
        if r["relationship_type"] == "mitigates" and src["type"] == "course-of-action":
            mid, murl = ext(src, "mitre-attack")
            mit.append((mid, src["name"], temiz(r.get("description")), temiz(src.get("description"))))
        if r["relationship_type"] == "detects" and src["type"] == "x-mitre-detection-strategy":
            did, _ = ext(src, "mitre-attack")
            analitik = []
            for a in src.get("x_mitre_analytic_refs", []):
                an = att_ref.get(a)
                if an and not an.get("x_mitre_deprecated"):
                    analitik.append((", ".join(an.get("x_mitre_platforms", [])), temiz(an.get("description"))))
            det.append((did, src["name"], analitik))
    if det:
        s += ["", "## Tespit (ATT&CK detection strategies)"]
        for did, ad, analitik in sorted(det):
            s += ["", f"### {did} {ad}"]
            for plat, ac in analitik:
                s.append(f"- [{plat}] {ac}")
    if mit:
        s += ["", "## Önlemler (ATT&CK mitigations)"]
        for mid, ad, ozel, genel in sorted(mit):
            s += ["", f"### {mid} {ad}"]
            if ozel:
                s.append(f"Bu tekniğe özgü: {ozel}")
            s.append(f"Genel tanım: {genel}")
    return "\n".join(s) + "\n", url, t.get("x_mitre_version")

# ---------------------------------------------------------------- CAPEC
cap = json.load(open(f"{RAW}/stix-capec.json"))["objects"]
cap_ref = {o["id"]: o for o in cap}
cap_id = {}
for o in cap:
    if o["type"] == "attack-pattern":
        i, _ = ext(o, "capec")
        if i:
            cap_id[i] = o
cap_mit = {}
for r in cap:
    if r["type"] == "relationship" and r["relationship_type"] == "mitigates":
        cap_mit.setdefault(r["target_ref"], []).append(cap_ref[r["source_ref"]])

def capec_md(cid):
    o = cap_id[cid]
    _, url = ext(o, "capec")
    s = [f"# {cid} {o['name']}", "",
         f"Kaynak: MITRE CAPEC (STIX 2.1, sürüm {o.get('x_capec_version')}) · {url}",
         "Lisans: CAPEC Terms of Use (atıfla çoğaltma serbest). © The MITRE Corporation.",
         f"Soyutlama: {o.get('x_capec_abstraction')} · Olasılık: {o.get('x_capec_likelihood_of_attack', '-')}"
         f" · Şiddet: {o.get('x_capec_typical_severity', '-')}",
         "", "## Tanım", "", temiz(o.get("description"))]
    if o.get("x_capec_extended_description"):
        s += ["", temiz(o["x_capec_extended_description"])]
    if o.get("x_capec_prerequisites"):
        s += ["", "## Önkoşullar"] + [f"- {temiz(p)}" for p in o["x_capec_prerequisites"]]
    if o.get("x_capec_execution_flow"):
        s += ["", "## Yürütme akışı", "", temiz(o["x_capec_execution_flow"].replace("Execution Flow", ""))]
    if o.get("x_capec_consequences"):
        s += ["", "## Sonuçlar"] + [f"- {k}: {', '.join(v)}" for k, v in o["x_capec_consequences"].items()]
    ms = cap_mit.get(o["id"], [])
    if ms:
        s += ["", "## Önlemler (CAPEC mitigations)"] + [f"- {temiz(m.get('description'))}" for m in ms]
    return "\n".join(s) + "\n", url, o.get("x_capec_version")

# ---------------------------------------------------------------- D3FEND
g = rdflib.Graph(); g.parse(f"{RAW}/d3fend-protege.ttl", format="turtle")
D = rdflib.Namespace("http://d3fend.mitre.org/ontologies/d3fend.owl#")
GENEL = {"DigitalArtifact", "NetworkTraffic", "File", "Process", "Software", "Artifact",
         "DigitalInformationBearer", "DigitalInformation"}
def kisitlar(c):
    out = []
    for sc in g.objects(c, RDFS.subClassOf):
        if (sc, RDF.type, OWL.Restriction) in g:
            p, o = g.value(sc, OWL.onProperty), g.value(sc, OWL.someValuesFrom)
            if p is not None and isinstance(o, rdflib.URIRef):
                out.append((p.split("#")[-1], o))
    return out
def ataları(c, seen=None):
    seen = set() if seen is None else seen
    for sc in g.objects(c, RDFS.subClassOf):
        if isinstance(sc, rdflib.URIRef) and sc not in seen:
            seen.add(sc); ataları(sc, seen)
    return seen
savunma = {}
for s_, i in g.subject_objects(D["d3fend-id"]):
    tak = [str(t).split("#")[-1] for t in g.objects(s_, D["enables"])]
    if not tak:
        for a in ataları(s_):
            tak = [str(t).split("#")[-1] for t in g.objects(a, D["enables"])]
            if tak:
                break
    savunma[s_] = dict(id=str(i), ad=str(g.value(s_, RDFS.label)), taktik=",".join(tak) or "-",
                       tanim=str(g.value(s_, D["definition"]) or ""), art=kisitlar(s_))

def d3fend_karsi(tid):
    """Ofansif tekniğin dokunduğu dijital artefakt ile savunma tekniğinin dokunduğu
    artefakt aynıysa, ya da savunmanınki ofansifinkinin (genel olmayan) atasıysa eşleştir."""
    off = [s_ for s_, i in g.subject_objects(D["attack-id"]) if str(i) == tid]
    if not off:
        return []
    o = off[0]
    arts = kisitlar(o)
    for p in g.objects(o, RDFS.subClassOf):
        if isinstance(p, rdflib.URIRef) and g.value(p, D["attack-id"]):
            arts += kisitlar(p)
    sonuc = {}
    for prop, a in arts:
        atalar = ataları(a) | {a}
        for s_, d in savunma.items():
            for dprop, da in d["art"]:
                if da == a or (da in atalar and da.split("#")[-1] not in GENEL):
                    sonuc.setdefault(d["id"], (d, f"{tid} {prop} {a.split('#')[-1]} ← {dprop} {da.split('#')[-1]}"))
    return list(sonuc.values())

# ---------------------------------------------------------------- üretim
if os.path.isdir(OUT):
    shutil.rmtree(OUT)
manifest = []
ob = f"{OUT}/_ortak_belgeler"
os.makedirs(ob, exist_ok=True)
for k, (ad, lisans, url) in ORTAK.items():
    govde = open(f"{RAW}/uploads/{k}.txt", encoding="utf-8", errors="replace").read()
    open(f"{ob}/{k}.txt", "w").write(f"# Kaynak: {ad}\n# URL: {url}\n# Lisans: {lisans}\n"
                                      f"# Metin, kullanıcının indirdiği belgeden otomatik çıkarıldı ({BUGUN}); değiştirilmedi.\n\n" + govde)
    manifest.append(["_ortak", f"_ortak_belgeler/{k}.txt", ad.split(",")[0], k, ad, lisans, url])
for sinif, e in ESLEME.items():
    kl = f"{OUT}/{sinif}"
    os.makedirs(kl, exist_ok=True)
    dosyalar = []
    for tid in e["attack"]:
        md, url, ver = attack_md(tid)
        ad = f"attack_{tid}.md"
        open(f"{kl}/{ad}", "w").write(md); dosyalar.append(ad)
        manifest.append([sinif, ad, "MITRE ATT&CK", tid, f"v20.1 (teknik {ver})", "MITRE ATT&CK ToU", url])
    for cid in e["capec"]:
        md, url, ver = capec_md(cid)
        ad = f"capec_{cid}.md"
        open(f"{kl}/{ad}", "w").write(md); dosyalar.append(ad)
        manifest.append([sinif, ad, "MITRE CAPEC", cid, f"STIX 2.1 ({ver})", "CAPEC ToU", url])
    # D3FEND
    karsi = {}
    for tid in e["attack"]:
        for d, yol in d3fend_karsi(tid):
            karsi.setdefault(d["id"], (d, []))[1].append(yol)
    if karsi:
        s = [f"# D3FEND karşı önlemleri — {sinif}", "",
             "Kaynak: MITRE D3FEND ontolojisi (github.com/d3fend/d3fend-ontology, d3fend-protege.ttl, "
             f"{BUGUN} tarihli kopya) · https://d3fend.mitre.org",
             "Lisans: D3FEND Terms of Use (atıfla kullanım serbest). © The MITRE Corporation.",
             "", "Eşleme kuralı: ATT&CK tekniğinin dokunduğu dijital artefakt ile savunma tekniğinin dokunduğu "
             "artefakt aynıysa ya da savunmanınki onun (çok genel olmayan) üst sınıfıysa. "
             "Bu otomatik bir aday listesidir; class card yazılırken ilgili olanlar seçilecek.", ""]
        for did, (d, yollar) in sorted(karsi.items(), key=lambda x: (x[1][0]["taktik"], x[0])):
            s += [f"## {did} {d['ad']}  [{d['taktik']}]", d["tanim"], f"_Eşleşme: {yollar[0]}_", ""]
        open(f"{kl}/d3fend.md", "w").write("\n".join(s))
        dosyalar.append("d3fend.md")
        manifest.append([sinif, "d3fend.md", "MITRE D3FEND", ";".join(sorted(karsi)),
                         f"ontoloji kopyası {BUGUN}", "D3FEND ToU", "https://d3fend.mitre.org"])
    for ow in e["owasp"]:
        ad = f"owasp_{ow}.md"
        govde = open(f"{RAW}/owasp/{ow}_Cheat_Sheet.md").read()
        bas = (f"<!-- Kaynak: OWASP Cheat Sheet Series — {ow.replace('_', ' ')} Cheat Sheet · "
               f"{OWASP_URL.format(ow)} · {BUGUN} tarihli GitHub kopyası. "
               "Lisans: CC BY-SA 4.0 (OWASP Foundation). Metin değiştirilmeden alınmıştır. -->\n\n")
        open(f"{kl}/{ad}", "w").write(bas + govde); dosyalar.append(ad)
        manifest.append([sinif, ad, "OWASP Cheat Sheet Series", ow, f"GitHub {BUGUN}", "CC BY-SA 4.0",
                         OWASP_URL.format(ow)])
    # sınıf README
    r = [f"# {sinif} — A katmanı kaynakları", "",
         f"Eşleme gerekçesi: {GEREKCE[sinif]}",
                  "", "Dosyalar:"] + [f"- {d}" for d in dosyalar] + (["- (yok)"] if not dosyalar else [])
    if EK.get(sinif):
        r += ["", "Ortak belgelerden ilgili bölümler (_ortak_belgeler/):"] + \
             [f"- {k}.txt — {ORTAK[k][0]}: {bol}" for k, bol in EK[sinif]]
    open(f"{kl}/README.md", "w").write("\n".join(x for x in r if x is not None) + "\n")

with open(f"{KOK}/bilgi_tabani/MANIFEST.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["sinif", "dosya", "kaynak", "kimlik", "surum", "lisans", "url"])
    w.writerows(manifest)
print(len(manifest), "kaynak dosyası yazıldı")
