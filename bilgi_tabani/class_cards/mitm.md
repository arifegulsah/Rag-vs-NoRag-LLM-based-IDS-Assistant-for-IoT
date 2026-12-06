<!-- Class card — mitm. TASLAK v1 (2026-12-06). Her cümle köşeli parantezdeki kaynağa dayanır;
kaynak kimlikleri en alttaki listede. Bizim yorumumuz olan cümle yoktur. -->

# Class card: MITM (adversary-in-the-middle)

## 1. What it is
In an adversary-in-the-middle attack the attacker positions itself between two or more networked devices, so that their traffic flows through an attacker-controlled system [T1557]. From there the attacker can observe or alter the data before passing it on [CAPEC-94], sniff traffic to capture sensitive information [CAPEC-158], or replay captured credentials [T1557]. The position is gained by abusing protocols that decide where traffic flows, such as ARP or DNS [T1557]. Techniques mapped to this class:
- **ARP cache poisoning**: forged ARP replies link the attacker's MAC address to another host's IP address [T1557.002].
- **DHCP spoofing**: the attacker acts as a malicious DHCP server and hands out its own DNS server or gateway [T1557.003].

## 2. How it appears on the network
- Multiple IP addresses resolving to a single MAC address, and unsolicited or gratuitous ARP replies from unauthorised devices [T1557.002].
- Rogue or competing DHCP offers that assign unexpected DNS or gateway values [T1557.003].
- Abnormal DNS or ARP patterns, unexpected certificate changes, or TLS downgrade activity [T1557].

## 3. How it was produced in TON_IoT
Attackers 192.168.1.31 and .34 used Ettercap [M p.7]. The techniques were ARP spoofing, ICMP redirection, port stealing and DHCP spoofing [M p.7; B §III.A].

## 4. Profile of this class in the TON_IoT training data
Computed from 826 training flows [B3]:
- Protocol: udp 56% (vs 21% of other flows), tcp 39%, icmp 5%.
- Application protocol: dns 54% (vs 21% of other flows), ssl 28% (vs 1% of other flows), none identified 14%.
- DNS queries are answered normally: `dns_rejected = F` in 54% of flows (vs 13% of other flows) and recursion available (`dns_RA = T`) in 52% (vs 4%).
- `conn_state` SF (normal establishment and termination) in 87% of flows.
- Moderate two-way exchanges: median 4 packets and 216 IP bytes from the originator, median 2 packets and 492 IP bytes back; median duration 0.053 s (interquartile range 0.014–6.3 s).

## 5. What the administrator should do
**Immediately**
- Identify the device answering ARP or DHCP for addresses it does not own, and check endpoints for unexpected DNS server or gateway settings [T1557.002; T1557.003].
- Use network intrusion detection or prevention to spot and block traffic patterns indicative of AiTM activity [T1557 M1031].
- Filter DHCP traffic on ports 67 and 68 to and from unknown or untrusted DHCP servers [T1557.003 M1037].

**Short term**
- Enable DHCP snooping and Dynamic ARP Inspection on switches, which tie IP-to-MAC mappings to switch ports and block bogus traffic [T1557.002 M1037; T1557.003 M1037].
- Create static ARP entries for critical devices where feasible, and disable updating the ARP cache on gratuitous ARP replies [T1557.002 M1035, M1042].
- Disable legacy network protocols that can be used to intercept traffic [T1557 M1042].

**Long term**
- Encrypt all sensitive traffic, protect web traffic carrying credentials with SSL/TLS, and use mutual authentication with properly signed certificates [T1557 M1041; CAPEC-94; CAPEC-158].
- Segment the network so that components without a need for broad access are isolated [T1557 M1030; CAPEC-158].
- Train users to be suspicious of certificate errors [T1557 M1017].
- Profile protocol metadata and client-server payloads to detect statistical outliers [D3-PMAD; D3-CSPP].

## Sources
- [T1557], [T1557.002], [T1557.003], [M1017], [M1030], [M1031], [M1035], [M1037], [M1041], [M1042]: MITRE ATT&CK Enterprise v20.1 — `A_katmani/mitm/attack_*.md`
- [CAPEC-94], [CAPEC-158]: MITRE CAPEC — `A_katmani/mitm/capec_*.md`
- [D3-CSPP], [D3-PMAD]: MITRE D3FEND — `A_katmani/mitm/d3fend.md`
- [M]: Moustafa (2021), [B]: Booij et al. (2022) — summarised in `B_katmani/B1_testbed_ve_saldiri_uretimi.md`
- [B3]: `B_katmani/B3_sinif_profilleri/` (training split only)
