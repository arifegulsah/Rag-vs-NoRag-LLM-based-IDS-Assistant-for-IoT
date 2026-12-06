<!-- Class card — ddos. TASLAK v1 (2026-12-06). Her cümle köşeli parantezdeki kaynağa dayanır;
kaynak kimlikleri en alttaki listede. Bizim yorumumuz olan cümle yoktur. -->

# Class card: DDoS (distributed denial of service)

## 1. What it is
A distributed denial-of-service attack floods a target from many sources at the same time, often a botnet of compromised machines, so that the service becomes unavailable to legitimate users [CISA-DDoS p.4; T1498.001]. It differs from DoS only in the number of sources: DoS uses one or a few machines, DDoS many, which makes the attacking addresses harder to trace and block [CISA-DDoS p.4].
Three technique families are commonly distinguished [CISA-DDoS p.5-7]:
- **Volumetric** floods that saturate bandwidth, e.g. direct UDP/ICMP/TCP floods [T1498.001] or reflection-amplification floods that bounce spoofed requests off third-party servers such as DNS [T1498.002].
- **Protocol** attacks on layers 3-4, e.g. TCP SYN floods that never complete the handshake and exhaust the target's connection table [T1499.001; CAPEC-482; RFC4987 §2.2].
- **Application-layer** attacks on layer 7, e.g. HTTP floods or slow HTTP sessions held open to exhaust web-server threads [T1499.002; CAPEC-469].

## 2. How it appears on the network
- Sudden traffic surges or congestion, and many requests from particular addresses or towards one resource or URL [CISA-DDoS p.11].
- Services that slow down, crash or become unreachable, and unusually high CPU, memory or bandwidth use [CISA-DDoS p.11].
- Repetitive, high-frequency service requests (e.g. HTTP) from a set of sources towards the same service [T1499.002 DET0173].
- For SYN floods: connection attempts whose handshake is never completed, filling the server's backlog [RFC4987 §2.2].
- DDoS may use spoofed source addresses to hide its origin [CISA-DDoS p.4; RFC2827 §2].

## 3. How it was produced in TON_IoT
Attackers 192.168.1.30, .31 and .34-.38 ran Python/Scapy scripts and the ufonet toolkit against testbed nodes; the ufonet example combines LOIC and LORIS (HTTP and slow-HTTP), SYN, smurf, xmas and other floods against an MQTT dashboard website [M p.7; B §III.A].

## 4. Profile of this class in the TON_IoT training data
Computed from 9,495 training flows [B3]:
- `conn_state`: S1 34% (established, not terminated), SF 33% (normal open and close), S3 29% (responder tried to close, no reply). Across all other classes combined, S1 and S3 make up only 1% and 4% of flows.
- Protocol: tcp 72%, udp 28%. Service: none identified 62%, dns 28%, http 8%, ssl 2%.
- DNS flows (28%) are mostly rejected queries: `dns_rejected = T` in 27% of DDoS flows vs 1% of other flows.
- Small flows: median 2 packets (IQR 1-3) and 112 IP bytes from the originator; median 1 packet and 86 IP bytes back; payload is 0 bytes in 60% of flows. Median duration 0.17 s, but the upper quartile reaches 60 s.

## 5. What the administrator should do
**Immediately**
- Confirm the attack with monitoring and traffic analysis, then activate the incident response plan [CISA-DDoS p.12].
- Contact the ISP or hosting provider, give them the attacking addresses and ask for port and packet-size filtering upstream; large floods usually have to be filtered upstream by the ISP, a CDN or a DoS-mitigation provider [CISA-DDoS p.12-13; T1498.001 M1037].
- Filter locally where volume allows: block attacking sources, targeted ports or abused protocols, and apply rate limits or access lists [CISA-DDoS p.12; T1498.001 M1037; D3-ITF].
- Collect evidence: timestamps, IP addresses, packet captures, logs and alerts [CISA-DDoS p.12].
- Remember that reflection floods arrive from legitimate public servers, so blocking those sources can also cut off innocent parties [CISA-DDoS p.13; RFC2827 §2].

**Short term**
- Enable SYN cookies, a SYN cache or a SYN-proxying firewall to survive SYN floods without exhausting connection state [RFC4987 §3.5, §3.6, §3.8; CAPEC-482].
- Limit how long web servers keep idle HTTP sessions open and spread load across servers [CAPEC-469].
- Throttle requests and set scale limits on exposed protocols [CAPEC-125].

**Long term**
- Keep a baseline of normal traffic and monitor inbound session volume to spot deviations early [CISA-DDoS p.9; D3-ISVA].
- Plan bandwidth capacity, load balancing, redundancy and a DDoS-mitigation or CDN service in advance [CISA-DDoS p.9-10].
- Apply ingress filtering at network edges so that only legitimate source prefixes can leave each network, and log dropped packets [RFC2827 §3].
- After the incident, analyse the attack and update the response plan [CISA-DDoS p.14].

## Sources
- [T1498], [T1498.001], [T1498.002], [T1499.001], [T1499.002], [T1499.002 DET0173], [M1037]: MITRE ATT&CK Enterprise v20.1 — `A_katmani/ddos/attack_*.md`
- [CAPEC-125], [CAPEC-469], [CAPEC-482]: MITRE CAPEC — `A_katmani/ddos/capec_*.md`
- [D3-ISVA], [D3-ITF]: MITRE D3FEND — `A_katmani/ddos/d3fend.md`
- [CISA-DDoS]: CISA/FBI/MS-ISAC, Understanding and Responding to DDoS Attacks (2024) — `A_katmani/_ortak_belgeler/cisa_ddos_2024.txt`
- [RFC4987]: TCP SYN Flooding Attacks and Common Mitigations — `_ortak_belgeler/rfc4987.txt`
- [RFC2827]: Network Ingress Filtering (BCP 38) — `_ortak_belgeler/rfc2827.txt`
- [M]: Moustafa (2021), [B]: Booij et al. (2022) — summarised in `B_katmani/B1_testbed_ve_saldiri_uretimi.md`
- [B3]: `B_katmani/B3_sinif_profilleri/` (training split only)
