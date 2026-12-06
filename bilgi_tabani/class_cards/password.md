<!-- Class card — password. TASLAK v1 (2026-12-06). Her cümle köşeli parantezdeki kaynağa dayanır;
kaynak kimlikleri en alttaki listede. Bizim yorumumuz olan cümle yoktur. -->

# Class card: Password attack (online password guessing / brute force)

## 1. What it is
In a password attack the adversary systematically guesses passwords, with a repetitive or iterative mechanism, to gain access to accounts whose passwords are unknown [T1110]. Online guessing interacts with a service that checks the validity of the credentials [T1110]. Common forms:
- **Brute force**: trying every possible value until one succeeds; feasible mainly when passwords are weak [CAPEC-49; CAPEC-112].
- **Dictionary attack**: trying each word of a wordlist as the password [CAPEC-16].
- **Password guessing with lists of common passwords**, which may or may not respect the target's complexity or lockout policies [T1110.001].
OWASP lists brute force, credential stuffing and password spraying as the most common automated attacks against accounts [OWASP-AUTH].

## 2. How it appears on the network
- Repeated failed authentication attempts against the same or similar accounts from one or more remote addresses, possibly followed by a success from the same source [T1110.001; T1110].
- Login failures on network services such as SSH, Telnet or SNMP, and repeated sign-in attempts against web applications [T1110.001].
- Flow records such as Zeek connection logs carry byte, packet and timing counts but not whether a login succeeded, so success or failure is not visible in them [DICT].

## 3. How it was produced in TON_IoT
Attackers 192.168.1.30, .31, .32, .35 and .38 ran Hydra and CeWL in automated bash scripts against operating systems, IoT services and web applications [M p.7; B §III.A]. The authors' examples are Hydra with a wordlist against FTP on 192.168.1.152 and CeWL against DVWA with HTTP Digest authentication [M p.7].

## 4. Profile of this class in the TON_IoT training data
Computed from 12,196 training flows [B3]:
- Application protocol http in 84% of flows (vs 30% of other flows), ftp 7%; tcp 99%.
- `conn_state` SF (normal establishment and termination) in 89% of flows (vs 41% of other flows); REJ 7%.
- Short, uniform exchanges: median duration 0.0049 s, below other flows' interquartile range (0.0088–1.33 s).
- Very consistent request size: median 5 packets and 155 payload bytes from the client (interquartile range 147–161 bytes); median 5 packets and 978 payload bytes back.

## 5. What the administrator should do
**Immediately**
- Find the source of the repeated login attempts and the targeted accounts and services, and check authentication logs for a success after the failures [T1110; D3-ANET].
- Block or rate-limit the source and apply login throttling on the targeted service [CAPEC-49; OWASP-AUTH].
- If an account may have been compromised, revoke or reissue its credentials [D3-CR; D3-RIC].

**Short term**
- Enable multi-factor authentication, especially on externally facing services; OWASP calls it by far the best defence against most password attacks [T1110.001 M1032; OWASP-AUTH].
- Configure account lockout after a number of failed attempts, tied to the account rather than to the source IP, and designed so that it cannot be used to lock out legitimate users [T1110.001 M1036; OWASP-AUTH; CAPEC-16].
- Change factory-default passwords on devices to strong, unique ones before deployment [D3-CDP].
- Send logins only over TLS or another strong transport [OWASP-AUTH].

**Long term**
- Enforce a strong password policy in line with NIST guidelines [T1110.001 M1027; D3-SPP; CAPEC-49].
- Upgrade management services to versions that enforce password complexity and block default or weak passwords [T1110.001 M1051].
- Baseline normal authentication behaviour and alert on deviations [D3-ANET].
- Disable unnecessary services such as Telnet and FTP to reduce what can be attacked [T1190 M1035].

## Sources
- [T1110], [T1110.001], [M1027], [M1032], [M1036], [M1051]: MITRE ATT&CK Enterprise v20.1 — `A_katmani/password/attack_*.md`
- [T1190 M1035]: `A_katmani/injection/attack_T1190.md`
- [CAPEC-16], [CAPEC-49], [CAPEC-112]: MITRE CAPEC — `A_katmani/password/capec_*.md`
- [D3-ANET], [D3-CDP], [D3-CR], [D3-RIC], [D3-SPP]: MITRE D3FEND — `A_katmani/password/d3fend.md`
- [OWASP-AUTH]: OWASP Authentication Cheat Sheet — `A_katmani/password/owasp_Authentication.md`
- [DICT]: feature dictionary — `ortak_istem/oznitelik_sozlugu.md`
- [M]: Moustafa (2021), [B]: Booij et al. (2022) — summarised in `B_katmani/B1_testbed_ve_saldiri_uretimi.md`
- [B3]: `B_katmani/B3_sinif_profilleri/` (training split only)
