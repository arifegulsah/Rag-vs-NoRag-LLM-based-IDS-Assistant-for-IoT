<!-- Class card — injection. TASLAK v1 (2026-12-06). Her cümle köşeli parantezdeki kaynağa dayanır;
kaynak kimlikleri en alttaki listede. Bizim yorumumuz olan cümle yoktur. -->

# Class card: Injection (web application injection, mainly SQL injection)

## 1. What it is
An injection attack exploits a weakness in an internet-facing application, most often a website or web server, to gain unintended access [T1190]. In SQL injection the attacker crafts input so that the SQL statement the application builds from it performs actions the application never intended; it results from the application failing to validate input [CAPEC-66]. Successful SQL injection can disclose information, modify data and, depending on the database, even execute system commands [CAPEC-66]. Injection is possible whenever untrusted data is sent to an interpreter as part of a command or query, e.g. SQL, scripting languages, operating-system commands or network protocols [OWASP-INJ].

## 2. How it appears on the network
- Requests to a web application whose user-controlled parameters carry SQL syntax, such as quotes or keywords like UNION, SELECT or INSERT [CAPEC-66].
- Attackers often probe an application first and learn about its queries from descriptive database error messages [CAPEC-66].
- Flow records such as Zeek connection logs carry byte, packet and timing counts but not the request content, so the injected payload itself is not visible in them [DICT].

## 3. How it was produced in TON_IoT
Attackers 192.168.1.30, .31, .33 and .35 injected inputs into the deliberately vulnerable DVWA and OWASP Security Shepherd web applications and into IoT web pages [M p.7]. The scenarios covered SQL injection, client-side injection, broken authentication and data management, and unintended data leakage [M p.7; B §III.A]; the authors' example is an sqlmap run against DVWA's SQL injection page [M p.7].

## 4. Profile of this class in the TON_IoT training data
Computed from 15,778 training flows [B3]:
- Application protocol http in 86% of flows (vs 26% of other flows); tcp 97%.
- `conn_state` SF (normal establishment and termination) in 91% of flows (vs 38% of other flows).
- Complete request/response exchanges: median 5 packets and 258 payload bytes from the client (other flows' interquartile range 0–155 bytes); median 6 packets and 2,205 payload bytes back (other flows' interquartile range 0–651 bytes).
- Median IP-level bytes: 532 sent and 2,286 received; median duration 0.25 s (interquartile range 0.13–1.26 s).

## 5. What the administrator should do
**Immediately**
- Place a web application firewall in front of the affected application to keep exploit traffic from reaching it [T1190 M1050].
- Restrict outbound traffic from public-facing servers so that a compromised server cannot contact attacker infrastructure [T1190 M1037].
- Determine what took place and which data and systems were affected, and preserve logs and evidence [NIST-61r3 RS.AN-03, RS.AN-07].

**Short term**
- Fix the code: use parameterised queries for all dynamic data, and map structural choices such as table or column names to a fixed allow-list; manual escaping is strongly discouraged [OWASP-SQLI].
- Validate input as an additional layer, never as a replacement for parameter binding [OWASP-SQLI; OWASP-IV; CAPEC-66].
- Show custom error pages that do not reveal query details [CAPEC-66].
- Give database accounts used by the application only the privileges they need, never DBA or admin rights [OWASP-SQLI; T1190 M1026].
- Patch externally exposed applications [T1190 M1051].

**Long term**
- Regularly scan externally facing systems for vulnerabilities and patch critical findings quickly [T1190 M1016].
- Keep public-facing servers in a DMZ or separate hosting segment, and expose only services that are meant to be public [T1190 M1030, M1035].
- Review query construction in code and test applications for SQL injection, including blind techniques [OWASP-SQLI].

## Sources
- [T1190], [M1016], [M1026], [M1030], [M1035], [M1037], [M1050], [M1051]: MITRE ATT&CK Enterprise v20.1 — `A_katmani/injection/attack_T1190.md`
- [CAPEC-66]: MITRE CAPEC — `A_katmani/injection/capec_CAPEC-66.md`
- [OWASP-SQLI], [OWASP-INJ], [OWASP-IV]: OWASP SQL Injection Prevention, Injection Prevention, Input Validation Cheat Sheets — `A_katmani/injection/owasp_*.md`
- [NIST-61r3]: NIST SP 800-61r3 — `_ortak_belgeler/nist_sp800-61r3.txt`
- [DICT]: feature dictionary — `ortak_istem/oznitelik_sozlugu.md`
- [M]: Moustafa (2021), [B]: Booij et al. (2022) — summarised in `B_katmani/B1_testbed_ve_saldiri_uretimi.md`
- [B3]: `B_katmani/B3_sinif_profilleri/` (training split only)
