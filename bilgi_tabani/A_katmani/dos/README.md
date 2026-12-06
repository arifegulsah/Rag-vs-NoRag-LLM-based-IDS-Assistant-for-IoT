# dos — A katmanı kaynakları

Eşleme gerekçesi: Tek tek saldırgan makinelerden (192.168.1.30, .31, .39) Scapy betikleriyle TCP paket taşkını (Moustafa 2021, s.7) -> ağ taşkını T1498.001, OS/servis tüketimi T1499.001/.002.

Dosyalar:
- attack_T1498.md
- attack_T1498.001.md
- attack_T1499.md
- attack_T1499.001.md
- attack_T1499.002.md
- capec_CAPEC-125.md
- capec_CAPEC-482.md
- capec_CAPEC-469.md
- d3fend.md
- owasp_Denial_of_Service.md

Ortak belgelerden ilgili bölümler (_ortak_belgeler/):
- cisa_ddos_2024.txt — CISA/FBI/MS-ISAC, Understanding and Responding to Distributed Denial-of-Service Attacks (Mart 2024): tamamı: DoS/DDoS ayrımı (s.4), üç teknik tipi (s.5-8), önleme (s.9-10), belirtiler (s.11-12), müdahale (s.12-13), sonrası (s.14-15)
- rfc4987.txt — RFC 4987, TCP SYN Flooding Attacks and Common Mitigations (Ağustos 2007): Bölüm 2.2 (SYN flood işleyişi), Bölüm 3 (savunmalar: filtreleme, backlog, SYN cache, SYN cookies, firewall/proxy)
- rfc2827.txt — RFC 2827 / BCP 38, Network Ingress Filtering (Mayıs 2000): sahte kaynak adresli taşkınlara karşı giriş filtreleme (Bölüm 2-3)
