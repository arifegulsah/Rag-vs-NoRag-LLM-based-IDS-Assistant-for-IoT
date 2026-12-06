"""TON_IoT bilgi tabanı — B katmanı dosyaları ve öznitelik sözlüğü.

B1: testbed ve saldırı üretimi (Moustafa 2021 ve Booij vd. 2022'den, kendi cümlelerimizle,
    sayfa referanslı). Telifli makalelerden metin kopyalanmaz.
Öznitelik sözlüğü: TON_IoT öznitelik tabloları (Moustafa 2021 Tablo 1-6; Booij vd. 2022 Tablo I-VI)
    ve Zeek conn.log tanımları (github.com/zeek/zeek, base/protocols/conn/main.zeek, BSD lisansı).
    Değer envanteri ton_iot.csv'den hesaplanır. Sözlük RAG'li ve RAG'siz koşulların İKİSİNDE de
    isteme girecek; bu yüzden B_katmani altında değil, ayrı 'ortak_istem' klasöründe durur.
"""
import os, csv
import pandas as pd

KOK = os.path.dirname(os.path.abspath(__file__))                       # bilgi_tabani/
VERI = os.environ.get("TON_CSV", os.path.join(os.path.dirname(KOK), "data", "ton_iot.csv"))
os.makedirs(f"{KOK}/B_katmani", exist_ok=True)
os.makedirs(f"{KOK}/ortak_istem", exist_ok=True)

KAYNAK_M = ("Moustafa, N. (2021). A new distributed architecture for evaluating AI-based security "
            "systems at the edge: Network TON_IoT datasets. Sustainable Cities and Society, 72, 102994.")
KAYNAK_B = ("Booij, T. M., Chiscop, I., Meeuwissen, E., Moustafa, N., & den Hartog, F. T. H. (2022). "
            "ToN_IoT: The role of heterogeneity and the need for standardization of features and attack "
            "types in IoT network intrusion data sets. IEEE Internet of Things Journal, 9(1), 485-496.")

# ------------------------------------------------------------------ B1
B1 = f"""<!-- B katmanı / B1 — TON_IoT testbed'i ve saldırıların üretilişi.
Kaynaklar: [M] {KAYNAK_M}
           [B] {KAYNAK_B}
İçerik makalelerden kendi cümlelerimizle özetlenmiştir; köşeli parantez içinde sayfa/bölüm verilir.
'Expected network trace' satırları bizim çıkarımımızdır, makalelerde yazmaz (B3 sınıf profilleriyle doğrulanacak).
Komut örnekleri makalelerde verilen örneklerin kısaltılmış halidir. Hazırlanma: 2026-12-06. -->

# TON_IoT network dataset: testbed and how each class was generated

## Testbed (all classes)
- Built at the UNSW Canberra IoT lab on VMware NSX / vCloud NFV with edge, fog and cloud layers [M s.3-5; B §III].
- Single subnet 192.168.1.0/24. Key hosts [M s.5-6, Fig.2; B Fig.1]:
  - 192.168.1.190: orchestrated server (Ubuntu 14.04) offering DNS (mydns.com), HTTP(S), DHCP, e-mail (Zimbra), Kerberos and FTP, and running the Ostinato traffic generator.
  - 192.168.1.152: middleware server (Ubuntu 18.04) with node-red and the Mosquitto MQTT broker, serving seven IoT/IIoT sensors (weather, garage door, fridge, Modbus, GPS tracker, motion light, thermostat) and publishing to a public HiveMQ dashboard.
  - Clients: Windows 7 (192.168.1.193), Windows 10 (192.168.1.195), a smart TV and two smartphones (DHCP).
  - Deliberately vulnerable targets: DVWA (192.168.1.192), OWASP Security Shepherd (192.168.1.184), Metasploitable3 (192.168.1.194), plus a public vulnerable PHP website in the cloud layer.
  - Attackers: Kali Linux VMs on 192.168.1.30-39 [M s.6].
  - Capture: Security Onion (192.168.1.180) received all traffic through a mirror port; packets were captured with netsniff-ng and flow records were produced with Zeek [M s.6].
- Labelling: the attacker IPs and timestamps of every attack were logged, and flows were labelled by matching flow identifiers and time with this ground truth [M s.6, s.8]. One consequence (our inference): every flow of an attacker IP during an attack window carries the attack label, including flows that look like ordinary handshakes.
- The authors themselves recommend removing source/destination IPs and ports when building ML models, because these make classification artificially easy [M s.9-10].

## Normal
- Legitimate activity of the orchestrated and middleware servers and the clients: MQTT publish/subscribe of sensor telemetry between edge, fog and cloud, Ostinato-generated traffic between VMs, and use of FTP, DNS and HTTP services on 192.168.1.190 [M s.7].

## Scanning
- Tools: Nessus and Nmap [M s.7; B §III.A].
- Source: attacker systems 192.168.1.20-38; targets: the whole 192.168.1.0/24 subnet and public vulnerable systems (public MQTT broker, vulnerable PHP website) [M s.7].
- Example given by the authors: an Nmap sweep of 192.168.1.40-254 and Nessus scans of the same range [M s.7].
- Expected network trace (our inference; not stated in [M] or [B]): many short connections to many ports/hosts, most rejected (REJ) or unanswered (S0).

## DoS
- Tool: Python scripts using Scapy [M s.7; B §III.A].
- Source: attackers 192.168.1.30, .31 and .39 against vulnerable elements of the IoT testbed [M s.7].
- The authors' example crafts TCP packets with randomised TTL, ACK number and window size towards the public MQTT broker (broker.hivemq.com) and sends them in bursts [M s.7].
- Expected network trace (our inference; not stated in [M] or [B]): many packets from one source, little or no reply (S0/REJ/OTH), zero payload bytes.

## DDoS
- Tools: Python/Scapy scripts and the ufonet toolkit driven by bash scripts [M s.7; B §III.A].
- Source: attackers 192.168.1.30, .31, .34, .35, .36, .37, .38 [M s.7].
- The authors' ufonet example combines several floods against an MQTT dashboard website: LOIC and LORIS (HTTP/slow-HTTP), ufosyn (SYN flood), spray, smurf (ICMP amplification), xmas, nuke and tachyon [M s.7].
- Note for explanations: a single flow record cannot show how many sources took part; the DoS/DDoS distinction comes from the testbed design (one vs. many attacker machines), not from one connection.

## Ransomware
- Tool: Metasploit framework from attackers 192.168.1.33 and .37 against Windows hosts and their IoT-monitoring web pages [M s.7].
- Initial access: exploitation of the SMB vulnerability known as EternalBlue [M s.7; B §III.A].
- Expected network trace (our inference; not stated in [M] or [B]): SMB exploitation traffic and Metasploit command-and-control connections (Metasploit's default handler port is 4444).

## Backdoor
- Tool: Metasploit; attackers 192.168.1.33 and .37 kept persistence on already-compromised machines by running the Meterpreter persistence script ("run persistence") [M s.7; B §III.A].
- The authors describe backdoors as the follow-up to other attacks (e.g. ransomware, DoS) to keep high-level access [M s.7].
- Expected network trace (our inference; not stated in [M] or [B]): repeated connections between the compromised Windows host and the attacker on non-standard ports (reverse shell / C2), often short or rejected while the handler is not listening.

## Injection
- Attackers 192.168.1.30, .31, .33, .35 injected inputs into the DVWA and Security Shepherd web applications and IoT web pages [M s.7].
- Covered techniques: SQL injection, client-side injection, broken authentication and data management, unintended data leakage [M s.7; B §III.A].
- The authors' example is an sqlmap run against the DVWA SQL injection page [M s.7].
- Expected network trace (our inference; not stated in [M] or [B]): HTTP connections to the vulnerable web applications with request bodies/URIs carrying payloads.

## XSS
- Attackers 192.168.1.32, .35, .36, .39 used the XSSer toolkit (via bash/Python scripts) against DVWA, Security Shepherd and IoT web pages [M s.7; B §III.A].
- Expected network trace (our inference; not stated in [M] or [B]): HTTP(S) connections to the same web applications as injection; payload differs (browser-side script instead of SQL), which flow features see only indirectly.

## Password
- Tools: Hydra and CeWL in automated bash scripts; attackers 192.168.1.30, .31, .32, .35, .38 [M s.7; B §III.A].
- Targets: operating systems, IoT services and web applications. Examples given: Hydra with a wordlist against FTP on 192.168.1.152, and CeWL against DVWA with HTTP Digest authentication [M s.7].
- Expected network trace (our inference; not stated in [M] or [B]): many short, similar login connections (FTP/HTTP) from the same source.

## MITM
- Tool: Ettercap from attackers 192.168.1.31 and .34 [M s.7].
- Techniques: ARP spoofing, ICMP redirection, port stealing and DHCP spoofing [M s.7; B §III.A].
- Expected network trace (our inference; not stated in [M] or [B]): ordinary-looking connections (DNS, HTTP) relayed through the attacker; at flow level MITM traffic often resembles normal traffic, consistent with MITM being the weakest class of our Random Forest (test F1 0.74).
"""
open(f"{KOK}/B_katmani/B1_testbed_ve_saldiri_uretimi.md", "w").write(B1)

# ------------------------------------------------------------------ öznitelik sözlüğü
df = pd.read_csv(VERI, encoding="utf-8-sig", low_memory=False)
MODELDE_DEGIL = {
    "ts": "network identifier (not in this file)", "src_ip": "network identifier", "src_port": "network identifier",
    "dst_ip": "network identifier", "dst_port": "network identifier",
    "dns_query": "free text / testbed-specific identifier", "ssl_subject": "free text / testbed-specific identifier",
    "ssl_issuer": "free text / testbed-specific identifier", "http_uri": "free text / testbed-specific identifier",
    "http_user_agent": "free text / testbed-specific identifier", "label": "binary label (leaks the target)",
    "type": "target class",
}
TANIM = {
    "src_ip": "Source (originator) IP address.",
    "src_port": "Source (originator) TCP/UDP port; for ICMP, Zeek stores the ICMP message type here.",
    "dst_ip": "Destination (responder) IP address.",
    "dst_port": "Destination (responder) TCP/UDP port; for ICMP, Zeek stores the ICMP message code here.",
    "proto": "Transport protocol of the connection (tcp, udp, icmp).",
    "service": "Application protocol(s) Zeek confirmed in the connection by dynamic protocol detection (e.g. dns, http, ssl, ftp, smb). '-' = none identified.",
    "duration": "Connection duration in seconds (time of last minus first packet). Trailing non-productive TCP packets after a direction is closed are not counted.",
    "src_bytes": "Payload bytes sent by the originator (for TCP taken from sequence numbers; can be inaccurate for large connections).",
    "dst_bytes": "Payload bytes sent by the responder (same method as src_bytes).",
    "conn_state": "Zeek connection state summarising how the connection started and ended; see the code table below.",
    "missed_bytes": "Bytes missed in content gaps (indicates packet loss in the capture).",
    "src_pkts": "Number of packets sent by the originator.",
    "src_ip_bytes": "IP-level bytes sent by the originator, from the IP total_length header field (headers + payload).",
    "dst_pkts": "Number of packets sent by the responder.",
    "dst_ip_bytes": "IP-level bytes sent by the responder, from the IP total_length header field.",
    "dns_query": "Domain name asked in the DNS query.",
    "dns_qclass": "DNS query class (1 = IN; 32769 = IN with the unicast-response bit set, typical of mDNS). 0 = not a DNS flow.",
    "dns_qtype": "DNS query type (1 = A, 2 = NS, 6 = SOA, 12 = PTR, 16 = TXT, 28 = AAAA, 32 = NB/NetBIOS, 33 = SRV, 43 = DS, 48 = DNSKEY, 255 = ANY). 0 = not a DNS flow.",
    "dns_rcode": "DNS response code (0 = NOERROR, 2 = SERVFAIL, 3 = NXDOMAIN, 5 = REFUSED). 0 is also used when the flow is not DNS.",
    "dns_AA": "DNS Authoritative Answer flag (T = server is authoritative). '-' = not a DNS flow.",
    "dns_RD": "DNS Recursion Desired flag (T = recursive lookup requested). '-' = not a DNS flow.",
    "dns_RA": "DNS Recursion Available flag (T = server supports recursion). '-' = not a DNS flow.",
    "dns_rejected": "T if the DNS query was rejected by the server. '-' = not a DNS flow.",
    "ssl_version": "TLS/SSL version chosen by the server. '-' = no TLS seen.",
    "ssl_cipher": "Cipher suite chosen by the server. '-' = no TLS seen.",
    "ssl_resumed": "T if the TLS session was resumed from an earlier one. '-' = no TLS seen.",
    "ssl_established": "T if the TLS handshake completed. '-' = no TLS seen.",
    "ssl_subject": "Subject of the server's X.509 certificate.",
    "ssl_issuer": "Issuer (certificate authority) of the server's X.509 certificate.",
    "http_trans_depth": "Position of the request in a pipelined HTTP connection (1 = first request). '-' = no HTTP transaction logged.",
    "http_method": "HTTP request method (GET, POST, HEAD). '-' = no HTTP transaction logged.",
    "http_uri": "URI requested in the HTTP request.",
    "http_version": "HTTP version (e.g. 1.1). '-' = no HTTP transaction logged.",
    "http_request_body_len": "Uncompressed size of data sent by the HTTP client (bytes). 0 when absent.",
    "http_response_body_len": "Uncompressed size of data sent by the HTTP server (bytes). 0 when absent.",
    "http_status_code": "HTTP status code returned by the server (e.g. 200, 302, 404). 0 when absent.",
    "http_user_agent": "User-Agent header of the HTTP request.",
    "http_orig_mime_types": "MIME types of content sent by the client. '-' = none.",
    "http_resp_mime_types": "MIME types of content sent by the server. '-' = none.",
    "weird_name": "Name of a protocol anomaly Zeek observed in the connection (e.g. bad_TCP_checksum, data_before_established). '-' = none.",
    "weird_addl": "Additional information attached to the anomaly. '-' = none.",
    "weird_notice": "T if the anomaly was escalated to a Zeek notice. '-' = no anomaly.",
    "label": "0 = normal, 1 = attack.",
    "type": "Class: normal, scanning, dos, ddos, injection, xss, password, backdoor, ransomware, mitm.",
}
KOD = {"S0": "Connection attempt seen, no reply.", "S1": "Connection established, not terminated (no byte counts).",
       "SF": "Normal establishment and termination.", "REJ": "Connection attempt rejected.",
       "S2": "Established; originator attempted to close, no reply from responder.",
       "S3": "Established; responder attempted to close, no reply from originator.",
       "RSTO": "Established; originator aborted with RST.", "RSTR": "Responder sent a RST.",
       "RSTOS0": "Originator sent SYN then RST; no SYN-ACK seen.",
       "RSTRH": "Responder sent SYN-ACK then RST; no SYN from originator seen.",
       "SH": "Originator sent SYN then FIN; no SYN-ACK seen (half-open).",
       "SHR": "Responder sent SYN-ACK then FIN; no SYN from originator seen.",
       "OTH": "No SYN seen, only midstream traffic (e.g. partial connection)."}
ON_ISLEME = {"http_trans_depth": "'-' converted to -1 before modelling", "http_version": "'-' converted to -1 before modelling",
             "weird_addl": "'-' converted to -1 before modelling"}

satirlar = []
for c in [x.strip() for x in df.columns]:
    s = df[c]
    if pd.api.types.is_numeric_dtype(s):
        deger = f"min {s.min():g}, median {s.median():g}, max {s.max():g}"
        tur = "numeric"
    else:
        vc = s.astype(str).value_counts()
        deger = "; ".join(f"{k} ({v:,})" for k, v in vc.head(8).items()) + (f"; … {len(vc)} distinct" if len(vc) > 8 else "")
        tur = "categorical"
    satirlar.append(dict(feature=c, in_model="no — " + MODELDE_DEGIL[c] if c in MODELDE_DEGIL else "yes",
                         type=tur, definition=TANIM.get(c, ""), preprocessing=ON_ISLEME.get(c, ""),
                         values_in_ton_iot_csv=deger))
pd.DataFrame(satirlar).to_csv(f"{KOK}/ortak_istem/oznitelik_sozlugu.csv", index=False, encoding="utf-8-sig")

md = ["<!-- Ortak istem bileşeni: öznitelik sözlüğü. RAG'li ve RAG'siz koşulların İKİSİNDE de isteme girer.",
      f"Tanımlar: [M] {KAYNAK_M} Tablo 1-6; [B] {KAYNAK_B} Tablo I-VI;",
      "Zeek conn.log belgeleri (github.com/zeek/zeek, scripts/base/protocols/conn/main.zeek, BSD lisansı).",
      "Değer envanteri: ton_iot.csv (211.043 satır). Hazırlanma: 2026-12-06. -->", "",
      "# Feature dictionary: TON_IoT network flows (Zeek connection records)", "",
      "Each record is one connection (flow) as summarised by Zeek. 'Originator' (src) is the side that "
      "started the connection; 'responder' (dst) is the other side. In this dataset '-' means the field "
      "does not apply to the flow (e.g. DNS fields on a non-DNS flow); numeric DNS/HTTP fields use 0 for the same purpose.", "",
      "## Features used by the classifier (33)", ""]
for r in satirlar:
    if r["in_model"] == "yes":
        ek = f" Preprocessing: {r['preprocessing']}." if r["preprocessing"] else ""
        md.append(f"- **{r['feature']}** ({r['type']}): {r['definition']}{ek}")
md += ["", "## conn_state codes (Zeek)", ""] + [f"- **{k}**: {v}" for k, v in KOD.items()]
md += ["", "## Fields present in the raw record but not used by the classifier", ""]
for r in satirlar:
    if r["in_model"] != "yes":
        md.append(f"- **{r['feature']}**: {r['definition']} ({r['in_model'][5:]})")
open(f"{KOK}/ortak_istem/oznitelik_sozlugu.md", "w").write("\n".join(md) + "\n")
print("B1 ve sözlük yazıldı;", sum(r["in_model"] == "yes" for r in satirlar), "model özniteliği")
