<!-- Class card — normal. TASLAK v1 (2026-12-06). Her cümle köşeli parantezdeki kaynağa dayanır;
kaynak kimlikleri en alttaki listede. Bizim yorumumuz olan cümle yoktur.
Not: normal sınıfının A katmanı yoktur; kart B1 + B3 + öznitelik sözlüğü + genel izleme kılavuzlarına dayanır. -->

# Class card: Normal (benign traffic)

## 1. What it is
This class contains the legitimate traffic of the TON_IoT testbed, i.e. flows that were not produced by any of the attack scenarios [M p.7]. Flows were labelled by matching flow identifiers and time against the logged attacker IP addresses and attack time windows [M p.6, p.8]. No attack technique, attack pattern or mitigation from ATT&CK, CAPEC or D3FEND is mapped to this class [A-README].

## 2. How it appears on the network
Normal activity consisted of [M p.7]:
- MQTT publish/subscribe of sensor telemetry between the edge, fog and cloud layers, through the Mosquitto broker on 192.168.1.152.
- Ostinato-generated traffic between virtual machines.
- Use of the FTP, DNS and HTTP services offered by the orchestrated server 192.168.1.190.

## 3. How it was produced in TON_IoT
The testbed had seven IoT/IIoT sensors (weather, garage door, fridge, Modbus, GPS tracker, motion light, thermostat) served by a node-red and Mosquitto middleware server, Windows 7 and Windows 10 clients, a smart TV and two smartphones [M p.5-6; B Fig.1]. The orchestrated server 192.168.1.190 offered DNS, HTTP(S), DHCP, e-mail, Kerberos and FTP and ran the Ostinato traffic generator [M p.5-6]. All traffic was mirrored to a Security Onion host, captured with netsniff-ng and turned into flow records with Zeek [M p.6].

## 4. Profile of this class in the TON_IoT training data
Computed from 18,926 training flows, the largest class [B3]:
- Protocol: udp 53% (vs 11% of other flows), tcp 47% [B3].
- Application protocol: dns 50% (vs 11% of other flows), none identified 45%, http 3%, ssl 1% [B3].
- `conn_state`: S0 62% (connection attempt seen, no reply) vs 3% in all other classes combined; SF 24%; SHR 13% [B3; DICT].
- Consistent with this, the median number of response packets and response IP bytes is 0, below other flows' interquartile ranges (1–6 packets, 80–2,239 bytes) [B3].
- DNS answers that are present are mostly non-authoritative, with recursion not available and the query not rejected (`dns_AA = F` 33%, `dns_RA = F` 36%, `dns_rejected = F` 39%) [B3].
- Originator side is widely spread: median 4 packets and 482 IP bytes, interquartile range 1–120 packets and 70–4,800 bytes; median duration 0.21 s [B3].
- TLS details (`ssl_version` TLSv1.2/1.3) are recorded in 1.7% and HTTP methods (GET, POST) in 1.0% of normal flows, but in at most 0.2% of the flows of any other class [B3].

## 5. What the administrator should do
- No incident response action is required for a flow classified as normal; incidents are declared only when analysed events meet the defined incident criteria, taking known false positives into account [NIST-61r3 DE.AE-08].
- Continue continuous monitoring of networks, network services such as DNS, and flows for deviations from expected activity [NIST-61r3 DE.CM, DE.CM-01].
- Keep a baseline of normal traffic patterns, so that significant deviations stand out during an attack [CISA-DDoS p.9].
- Tune monitoring tools to keep false positives and false negatives at acceptable levels [NIST-61r3 DE.CM].
- Use cyber threat information with monitoring, because some malicious activity may otherwise be considered benign [NIST-61r3 DE.CM].

## Sources
- [A-README]: `A_katmani/normal/README.md` and the mapping table in `bilgi_tabani/README.md` (normal: no A-layer sources)
- [NIST-61r3]: NIST SP 800-61r3 — `_ortak_belgeler/nist_sp800-61r3.txt`
- [CISA-DDoS]: CISA/FBI/MS-ISAC, Understanding and Responding to DDoS Attacks (2024) — `_ortak_belgeler/cisa_ddos_2024.txt`
- [DICT]: feature dictionary — `ortak_istem/oznitelik_sozlugu.md`
- [M]: Moustafa (2021), [B]: Booij et al. (2022) — summarised in `B_katmani/B1_testbed_ve_saldiri_uretimi.md`
- [B3]: `B_katmani/B3_sinif_profilleri/` (training split only)
