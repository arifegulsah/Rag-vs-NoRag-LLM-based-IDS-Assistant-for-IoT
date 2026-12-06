<!-- Class card — scanning. TASLAK v1 (2026-12-06). Her cümle köşeli parantezdeki kaynağa dayanır;
kaynak kimlikleri en alttaki listede. Bizim yorumumuz olan cümle yoktur. -->

# Class card: Scanning (network reconnaissance)

## 1. What it is
Scanning is active reconnaissance: the attacker probes the victim's infrastructure with network traffic to learn which hosts are alive, which ports are open, which services and versions run on them and which of these may be vulnerable [T1595; T1046]. It is usually a preparation step for later attacks [CAPEC-169; CAPEC-310].
Typical forms:
- **IP block scanning**, from simple pings to probes that reveal host software through banners [T1595.001].
- **Port scanning**, which determines the state of TCP/UDP ports on a target and can also reveal firewall configuration [CAPEC-300; NIST-115 §4.2].
- **Service and OS identification**, e.g. banner grabbing and OS fingerprinting by sending normal, abnormal and illegal packets [NIST-115 §4.1, §4.2].
- **Vulnerability scanning**, which matches discovered software versions and configurations against known vulnerabilities [T1595.002; NIST-115 §4.3].

## 2. How it appears on the network
- Repeated connection attempts and probing of many IP addresses or many ports across the network [T1595.001].
- Rapid connections from one source to multiple services or hosts [T1046].
- Packets that do not belong to established flows or that do not follow expected protocol behaviour [T1595.002].
- Unusual TCP flag combinations used by some scan types, e.g. SYN/FIN or NULL scans, which firewalls and IDSs often recognise [NIST-115 §4.1].
- Vulnerability scans generate noticeably more traffic than plain port scans [NIST-115 §4.3].

## 3. How it was produced in TON_IoT
Attackers used Nessus and Nmap from 192.168.1.20-38 against the whole 192.168.1.0/24 subnet and against public vulnerable systems such as a public MQTT broker and a vulnerable PHP website [M p.7; B §III.A]. The authors' example is an Nmap sweep of 192.168.1.40-254 plus Nessus scans of the same range [M p.7].

## 4. Profile of this class in the TON_IoT training data
Computed from 3,581 training flows [B3]:
- `conn_state`: REJ 85% (connection attempt rejected), SF 13%, RSTO 2%. Across all other classes combined, REJ makes up only 7% of flows.
- Protocol: tcp 88%, udp 12%. No application protocol identified in 87% of flows (vs 36% of other flows); dns 12%, and most of these DNS queries are rejected (`dns_rejected = T` in 11% of flows).
- Minimal flows: median 1 packet and 44 IP bytes from the originator, below other flows' interquartile ranges (2–6 packets, 112–642 bytes); median 1 packet and 40 IP bytes back. No payload in 87% of flows.
- Median duration 0.022 s (interquartile range 0.004–0.35 s).

## 5. What the administrator should do
**Immediately**
- Use network intrusion detection or prevention to detect and block remote service scans [T1046 M1031].
- Identify the scanning source and the hosts and ports it probed, and check whether the scan was followed by exploitation attempts against the services it found [NIST-61r3 DE.AE-02, RS.AN-03; CAPEC-310].
- Preserve logs and packet captures of the activity [NIST-61r3 RS.AN-07].

**Short term**
- Close unnecessary ports and disable services that are not needed [T1046 M1042; CAPEC-169].
- Patch the software and service versions that the scan could reveal as vulnerable [CAPEC-169; CAPEC-310].
- Change default passwords to strong ones [CAPEC-169].

**Long term**
- Segment the network so that critical servers and devices are not reachable from every host [T1046 M1030].
- Scan your own network regularly with port and vulnerability scanners so that exposures are found before attackers find them; compare discovered versions against vulnerability databases such as the NVD [NIST-115 §4.2, §4.3; T1595 M1056].
- Limit the amount and sensitivity of information about your infrastructure that is available to outsiders [T1595 M1056].

## Sources
- [T1046], [T1595], [T1595.001], [T1595.002], [M1030], [M1031], [M1042], [M1056]: MITRE ATT&CK Enterprise v20.1 — `A_katmani/scanning/attack_*.md`
- [CAPEC-169], [CAPEC-300], [CAPEC-310]: MITRE CAPEC — `A_katmani/scanning/capec_*.md`
- [NIST-115]: NIST SP 800-115, Technical Guide to Information Security Testing and Assessment — `_ortak_belgeler/nist_sp800-115.txt`
- [NIST-61r3]: NIST SP 800-61r3, Incident Response Recommendations — `_ortak_belgeler/nist_sp800-61r3.txt`
- [M]: Moustafa (2021), [B]: Booij et al. (2022) — summarised in `B_katmani/B1_testbed_ve_saldiri_uretimi.md`
- [B3]: `B_katmani/B3_sinif_profilleri/` (training split only)
