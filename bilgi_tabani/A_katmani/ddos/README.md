# ddos — A katmanı kaynakları

Eşleme gerekçesi: Çok sayıda saldırgan makineden (.30, .31, .34-.38) Scapy ve ufonet ile LOIC/HTTP, slowloris, SYN, smurf, xmas vb. taşkınlar (Moustafa 2021, s.7) -> T1498.001, yansıtma/smurf T1498.002, HTTP/slowloris T1499.002.

Dosyalar:
- attack_T1498.md
- attack_T1498.001.md
- attack_T1498.002.md
- attack_T1499.md
- attack_T1499.001.md
- attack_T1499.002.md
- capec_CAPEC-125.md
- capec_CAPEC-482.md
- capec_CAPEC-469.md
- d3fend.md
- owasp_Denial_of_Service.md

Ortak belgelerden ilgili bölümler (_ortak_belgeler/):
- cisa_ddos_2024.txt — CISA/FBI/MS-ISAC, Understanding and Responding to Distributed Denial-of-Service Attacks (Mart 2024): tamamı (bkz. dos)
- rfc4987.txt — RFC 4987, TCP SYN Flooding Attacks and Common Mitigations (Ağustos 2007): Bölüm 2.2 ve 3
- rfc2827.txt — RFC 2827 / BCP 38, Network Ingress Filtering (Mayıs 2000): Bölüm 2-3, 6 (sahte kaynak adresli DDoS ve smurf/ICMP taşkınları)
