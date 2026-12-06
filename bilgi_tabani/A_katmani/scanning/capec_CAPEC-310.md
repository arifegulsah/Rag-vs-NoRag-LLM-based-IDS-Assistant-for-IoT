# CAPEC-310 Scanning for Vulnerable Software

Kaynak: MITRE CAPEC (STIX 2.1, sürüm 3.9) · https://capec.mitre.org/data/definitions/310.html
Lisans: CAPEC Terms of Use (atıfla çoğaltma serbest). © The MITRE Corporation.
Soyutlama: Detailed · Olasılık: - · Şiddet: Low

## Tanım

An attacker engages in scanning activity to find vulnerable software versions or types, such as operating system versions or network services. Vulnerable or exploitable network configurations, such as improperly firewalled systems, or misconfigured systems in the DMZ or external network, provide windows of opportunity for an attacker. Common types of vulnerable software include unpatched operating systems or services (e.g FTP, Telnet, SMTP, SNMP) running on open ports that the attacker has identified. Attackers usually begin probing for vulnerable software once the external network has been port scanned and potential targets have been revealed.

## Önkoşullar
- Access to the network on which the targeted system resides.
- Software tools used to probe systems over a range of ports and protocols.

## Sonuçlar
- Access_Control: Bypass Protection Mechanism, Hide Activities
- Authorization: Bypass Protection Mechanism, Hide Activities
- Confidentiality: Other, Bypass Protection Mechanism, Hide Activities
