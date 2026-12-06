<!-- Class card — ransomware. TASLAK v1 (2026-12-06). Her cümle köşeli parantezdeki kaynağa dayanır;
kaynak kimlikleri en alttaki listede. Bizim yorumumuz olan cümle yoktur. -->

# Class card: Ransomware

## 1. What it is
Ransomware encrypts data on one or many systems and withholds the decryption key, usually to extort payment [T1486]. Attackers often also delete backups, volume shadow copies and other recovery features to make recovery harder [T1490]. To reach their targets, they may exploit vulnerabilities in remote services such as SMB or RDP, a common goal of which is lateral movement inside the network [T1210]. Malicious actors use SMB to spread malware across organisations, which is why CISA recommends hardening it [CISA-RW p.8].

## 2. How it appears on the network
- Inbound connections to remote-service ports such as SMB/RPC (445/135), RDP (3389) or WinRM, followed by instability of the targeted service [T1210].
- Detection guidance for the encryption and recovery-inhibition stages relies on host events: high-frequency file writes with unusual extensions, ransom notes, and deletion of shadow copies or backups [T1486; T1490].

## 3. How it was produced in TON_IoT
Attackers 192.168.1.33 and .37 used the Metasploit framework against Windows hosts and their IoT-monitoring web pages [M p.7]. Initial access was through the SMB vulnerability known as EternalBlue [M p.7; B §III.A].

## 4. Profile of this class in the TON_IoT training data
Computed from 198 training flows (after duplicate removal, ransomware is the smallest class) [B3]:
- `conn_state` OTH in 98% of flows, which means no SYN was seen, only midstream traffic [B3; DICT]. OTH is almost absent (0%) in all other classes combined [B3].
- No application protocol identified in 98% of flows; tcp 99% [B3].
- One-directional single packets: median 1 packet from the originator with 558 IP bytes (interquartile range 236–1,048 bytes), and no packet back in 96% of flows [B3].
- Duration and payload byte counts are 0 in every flow [B3].

## 5. What the administrator should do
**Immediately**
- Determine which systems are affected and isolate them at once; if several systems or subnets are affected, take the network offline at the switch level, and prioritise isolating critical systems [CISA-RW p.21].
- Only if devices cannot be disconnected, power them down to stop the spread; this loses evidence in volatile memory [CISA-RW p.21].
- Isolate systems in a coordinated way and use out-of-band communication, so that attackers do not notice and spread further [CISA-RW p.21].
- Triage affected systems for restoration and examine detection systems and logs for evidence of earlier stages of the attack [CISA-RW p.22].

**Short term**
- Disable SMBv1, move to SMB 3.1.1, and block SMB access from outside the organisation; limit internal SMB traffic to systems that need it [CISA-RW p.8].
- Patch internal endpoints and servers, and minimise exposed services to those that are necessary [T1210 M1051, M1042].
- Restore data from backups once systems are clean [T1486 M1053; NIST-61r3 RC.RP-01].

**Long term**
- Keep offline, encrypted backups of critical data and test them regularly; most ransomware actors try to find and delete or encrypt accessible backups [CISA-RW p.5].
- Restrict which accounts can access backups and prevent the disabling of recovery features [T1490 M1018, M1028].
- Scan the internal network regularly for new and vulnerable services, and segment critical systems [T1210 M1016, M1030].
- Block execution of files that resemble ransomware with endpoint behaviour-prevention rules [T1486 M1040].

## Sources
- [T1210], [T1486], [T1490], [M1016], [M1018], [M1028], [M1030], [M1040], [M1042], [M1051], [M1053]: MITRE ATT&CK Enterprise v20.1 — `A_katmani/ransomware/attack_*.md`
- [CISA-RW]: CISA/FBI/NSA/MS-ISAC, #StopRansomware Guide (2023) — `_ortak_belgeler/cisa_stopransomware_2023.txt`
- [NIST-61r3]: NIST SP 800-61r3 — `_ortak_belgeler/nist_sp800-61r3.txt`
- [DICT]: feature dictionary — `ortak_istem/oznitelik_sozlugu.md`
- [M]: Moustafa (2021), [B]: Booij et al. (2022) — summarised in `B_katmani/B1_testbed_ve_saldiri_uretimi.md`
- [B3]: `B_katmani/B3_sinif_profilleri/` (training split only)
