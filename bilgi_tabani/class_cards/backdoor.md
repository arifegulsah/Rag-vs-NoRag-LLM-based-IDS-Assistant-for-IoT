<!-- Class card — backdoor. TASLAK v1 (2026-12-06). Her cümle köşeli parantezdeki kaynağa dayanır;
kaynak kimlikleri en alttaki listede. Bizim yorumumuz olan cümle yoktur. -->

# Class card: Backdoor (persistence and command-and-control on a compromised host)

## 1. What it is
A backdoor keeps an attacker's access to a machine that has already been compromised [M p.7]. In the techniques mapped to this class:
- **Persistence through startup locations**: the attacker adds a program to a startup folder or a Registry run key so that it runs whenever a user logs in [T1547.001].
- **Command and control over a non-standard port**: the attacker uses a protocol and port pairing that is not normally associated, to bypass filtering or confuse analysis [T1571].
- **Command and control over a non-application-layer protocol**, such as raw TCP, UDP or ICMP [T1095].

## 2. How it appears on the network
- Outbound connections on uncommon ports, or protocols inconsistent with the port they use [T1571].
- Non-standard port/protocol pairings and tunnel-like traffic, such as fixed-size ICMP messages sent at intervals [T1095].
- On the host, new Run/Startup registry entries followed by programs started from unusual directories [T1547.001].

## 3. How it was produced in TON_IoT
Attackers 192.168.1.33 and .37 used Metasploit to keep persistence on already-compromised Windows machines by running the Meterpreter persistence script ("run persistence") [M p.7; B §III.A]. The authors describe backdoors as the follow-up to other attacks, such as ransomware or DoS, to keep high-level access [M p.7].

## 4. Profile of this class in the TON_IoT training data
Computed from 1,573 training flows [B3]:
- `conn_state` REJ (connection attempt rejected) in 91% of flows (vs 9% of other flows); RSTR (responder reset) 7%.
- No application protocol identified in 93% of flows (vs 37% of other flows); smb 6%; tcp 99%.
- Minimal, uniform flows: 1 packet of 48 IP bytes from the originator and 1 packet of 40 IP bytes back in at least the middle half of flows; no payload in 91% of flows.
- Very short: median duration 0.0017 s, below other flows' interquartile range (0.0045–1.14 s).

## 5. What the administrator should do
**Immediately**
- Isolate the affected host and preserve evidence such as logs and memory before cleaning it [NIST-61r3 RS.MI-01, RS.AN-07].
- Block the command-and-control traffic: limit outgoing traffic to necessary ports and approved gateways, and filter unnecessary protocols at the network boundary [T1571 M1030; T1095 M1037; D3-OTF].
- Use network intrusion detection or prevention signatures to catch known malware traffic [T1571 M1031; T1095 M1031].

**Short term**
- Find and remove the persistence mechanism: review Run/Startup registry keys and startup folders for new or unusual entries [T1547.001].
- Check how the attacker first got in, since a backdoor follows another compromise, and close that path [M p.7; NIST-61r3 RS.AN-03].
- Restore affected configurations from a known-good baseline [D3-RC].

**Long term**
- Keep an inventory of system configurations and analyse start-up configuration for changes [D3-CI; D3-SICA].
- Authenticate executable files with a digital signature before they are opened [D3-EAL].
- Segment the network and ensure hosts communicate only over authorised interfaces [T1095 M1030].

## Sources
- [T1095], [T1547.001], [T1571], [M1030], [M1031], [M1037]: MITRE ATT&CK Enterprise v20.1 — `A_katmani/backdoor/attack_*.md`
- [D3-CI], [D3-EAL], [D3-OTF], [D3-RC], [D3-SICA]: MITRE D3FEND — `A_katmani/backdoor/d3fend.md`
- [NIST-61r3]: NIST SP 800-61r3 — `_ortak_belgeler/nist_sp800-61r3.txt`
- [M]: Moustafa (2021), [B]: Booij et al. (2022) — summarised in `B_katmani/B1_testbed_ve_saldiri_uretimi.md`
- [B3]: `B_katmani/B3_sinif_profilleri/` (training split only)
