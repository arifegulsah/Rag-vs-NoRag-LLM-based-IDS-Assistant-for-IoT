<!-- Class card — xss. TASLAK v1 (2026-12-06). Her cümle köşeli parantezdeki kaynağa dayanır;
kaynak kimlikleri en alttaki listede. Bizim yorumumuz olan cümle yoktur. -->

# Class card: XSS (cross-site scripting)

## 1. What it is
In cross-site scripting the attacker embeds malicious scripts in content that a web application serves to browsers, so that the victim's browser runs the script with the user's privileges [CAPEC-63]. It happens when an application places untrusted data, such as form input, URL parameters or user-stored data, into a page in a way that lets the browser treat it as code [OWASP-XSS]. Consequences include account impersonation, observing user behaviour, loading external content and stealing sensitive data [OWASP-XSS]. ATT&CK has no separate technique for XSS; it falls under exploitation of public-facing applications [T1190].

## 2. How it appears on the network
- HTTP requests that place script content into parameters or stored fields of a web application [CAPEC-63; OWASP-XSS].
- Flow records such as Zeek connection logs carry byte, packet and timing counts but not the request content, so the script itself is not visible in them [DICT].

## 3. How it was produced in TON_IoT
Attackers 192.168.1.32, .35, .36 and .39 ran bash and Python scripts using the XSSer toolkit against the DVWA and OWASP Security Shepherd web applications and IoT web pages [M p.7; B §III.A].

## 4. Profile of this class in the TON_IoT training data
Computed from 6,920 training flows [B3]:
- `conn_state`: S3 31% (responder tried to close, no reply from originator), SF 21%, RSTR 15% (responder reset), S0 11%. Across all other classes combined, S3 makes up only 5% of flows.
- Application protocol: http 51%, none identified 35%, dns 14%; tcp 86%.
- Long connections: median duration 5.1 s, far above other flows' interquartile range (0.004–0.41 s).
- Large client payloads: median 1,540 payload bytes and 1,146 IP bytes from the client, above other flows' interquartile ranges (0–221 and 96–577 bytes); median 1,042 payload bytes back.

## 5. What the administrator should do
**Immediately**
- Put a web application firewall in front of the affected application as an extra layer; it reduces exposure but cannot reliably stop all XSS, especially DOM-based XSS [T1190 M1050; OWASP-XSS].
- Identify affected pages and stored content, and preserve logs and evidence [NIST-61r3 RS.AN-03, RS.AN-07].

**Short term**
- Fix the code: rely on the framework's automatic escaping, apply context-specific output encoding wherever untrusted data enters a page, and use a maintained HTML sanitizer where users may author HTML [OWASP-XSS].
- Validate input for expected formats, but not as a replacement for output encoding [OWASP-XSS; OWASP-IV; CAPEC-63].
- Sanitise all content delivered to clients against an acceptable content specification [CAPEC-63].
- Patch web servers, browsers and plug-ins [CAPEC-63; T1190 M1051].

**Long term**
- Add a Content Security Policy and cookie attributes as additional layers that limit the impact of XSS, not as primary defences [OWASP-XSS].
- Regularly scan public-facing applications for vulnerabilities and keep them in a DMZ or separate segment [T1190 M1016, M1030].

## Sources
- [T1190], [M1016], [M1030], [M1050], [M1051]: MITRE ATT&CK Enterprise v20.1 — `A_katmani/xss/attack_T1190.md`
- [CAPEC-63]: MITRE CAPEC — `A_katmani/xss/capec_CAPEC-63.md`
- [OWASP-XSS], [OWASP-IV]: OWASP Cross Site Scripting Prevention and Input Validation Cheat Sheets — `A_katmani/xss/owasp_*.md`
- [NIST-61r3]: NIST SP 800-61r3 — `_ortak_belgeler/nist_sp800-61r3.txt`
- [DICT]: feature dictionary — `ortak_istem/oznitelik_sozlugu.md`
- [M]: Moustafa (2021), [B]: Booij et al. (2022) — summarised in `B_katmani/B1_testbed_ve_saldiri_uretimi.md`
- [B3]: `B_katmani/B3_sinif_profilleri/` (training split only)
