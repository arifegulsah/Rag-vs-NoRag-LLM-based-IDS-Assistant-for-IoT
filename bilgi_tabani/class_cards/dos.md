<!-- Class card — dos. TASLAK v1 (2026-12-06). Her cümle köşeli parantezdeki kaynağa dayanır;
kaynak kimlikleri en alttaki listede. Bizim yorumumuz olan cümle yoktur. -->

# Class card: DoS (denial of service)

## 1. What it is
A denial-of-service attack uses a single source, or a small number of computers, to overwhelm a target with traffic or resource-consuming requests so that legitimate users lose access [CISA-DDoS p.4]. It has the same goal as DDoS; the difference is that DDoS comes from many coordinated sources [CISA-DDoS p.4].
Common forms:
- **Network floods** that send a high volume of packets towards the target's network; stateless UDP or ICMP is common but TCP can also be used [T1498.001].
- **OS exhaustion floods** that exhaust the operating system's connection limits, e.g. SYN floods that never complete the handshake, or ACK floods that force the target to search its state table for connections that do not exist [T1499.001; CAPEC-482].
- **Service exhaustion floods**, e.g. HTTP floods that exhaust a web service [T1499.002; CAPEC-469].
In general, a flooding attack succeeds by the number of requests it can make in a given period of time [CAPEC-125].

## 2. How it appears on the network
- A sudden increase in traffic, or many requests from a particular address or towards one resource [CISA-DDoS p.11].
- Slow or unavailable services and unusually high resource use on the target [CISA-DDoS p.11].
- High-rate TCP SYN, UDP or ICMP traffic beyond normal levels [T1498.001 DET0343].
- For SYN floods: half-open connections that fill the server's backlog [RFC4987 §2.2].

## 3. How it was produced in TON_IoT
Attackers 192.168.1.30, .31 and .39 ran Python scripts built with Scapy against vulnerable elements of the testbed [M p.7; B §III.A]. The authors' example sends bursts of TCP packets with randomised TTL, ACK number and window size towards a public MQTT broker [M p.7].

## 4. Profile of this class in the TON_IoT training data
Computed from 5,146 training flows [B3]:
- `conn_state`: REJ 55% (connection attempt rejected), SF 21%, S0 13% (attempt, no reply), RSTO 9%. Across all other classes combined, REJ makes up only 8% of flows.
- Protocol: tcp 80%, udp 20%. No application protocol identified in 78% of flows (vs 35% of other flows); dns 20%.
- Very short and small flows: median duration 0.0038 s, below the interquartile range of other flows (0.0053–1.28 s).
- Median 2 packets and 80 IP bytes from the originator, below other flows' interquartile range of 112–629 bytes; median 1 packet and 44 IP bytes back. No payload in 78% of flows.

## 5. What the administrator should do
**Immediately**
- Confirm the attack with monitoring and traffic analysis and activate the incident response plan [CISA-DDoS p.12].
- Filter the attack: block the source address, the targeted ports or the protocol used, and apply rate limits or access lists [CISA-DDoS p.12; T1498.001 M1037; D3-ITF].
- If the volume exceeds the link capacity, ask the ISP or a DoS-mitigation provider to filter upstream [T1498.001 M1037; CISA-DDoS p.12].
- Collect evidence: timestamps, IP addresses, packet captures, logs and alerts [CISA-DDoS p.12].

**Short term**
- Enable SYN cookies, a SYN cache or a SYN-proxying firewall so that floods of half-open connections cannot exhaust connection state [RFC4987 §3.5, §3.6, §3.8].
- Rate-limit TCP SYN messages and monitor incoming TCP traffic for flood patterns [CAPEC-482].
- Limit how long web servers keep idle HTTP sessions open [CAPEC-469].
- Throttle requests uniformly and configure scale limits on exposed protocols [CAPEC-125].

**Long term**
- Establish a baseline of normal traffic and monitor inbound session volume [CISA-DDoS p.9; D3-ISVA].
- Plan bandwidth capacity, load balancing and redundancy, and keep systems patched [CISA-DDoS p.9-10].
- Apply ingress filtering so that packets with forged source addresses cannot leave a network, and log dropped packets [RFC2827 §3].
- After the incident, analyse the attack and update the response plan [CISA-DDoS p.14].

## Sources
- [T1498.001], [T1498.001 DET0343], [T1499.001], [T1499.002], [M1037]: MITRE ATT&CK Enterprise v20.1 — `A_katmani/dos/attack_*.md`
- [CAPEC-125], [CAPEC-469], [CAPEC-482]: MITRE CAPEC — `A_katmani/dos/capec_*.md`
- [D3-ISVA], [D3-ITF]: MITRE D3FEND — `A_katmani/dos/d3fend.md`
- [CISA-DDoS]: CISA/FBI/MS-ISAC, Understanding and Responding to DDoS Attacks (2024) — `A_katmani/_ortak_belgeler/cisa_ddos_2024.txt`
- [RFC4987]: TCP SYN Flooding Attacks and Common Mitigations — `_ortak_belgeler/rfc4987.txt`
- [RFC2827]: Network Ingress Filtering (BCP 38) — `_ortak_belgeler/rfc2827.txt`
- [M]: Moustafa (2021), [B]: Booij et al. (2022) — summarised in `B_katmani/B1_testbed_ve_saldiri_uretimi.md`
- [B3]: `B_katmani/B3_sinif_profilleri/` (training split only)
