# backdoor — A katmanı kaynakları

Eşleme gerekçesi: Metasploit 'run persistence' betiğiyle ele geçirilmiş makinelerde kalıcılık (saldırganlar .33, .37; Moustafa 2021, s.7). Kalıcılık mekanizması kayıt defteri Run anahtarı (T1547.001); ağda görünen kısmı standart dışı porttan (4444/8080) ham TCP C2 (T1571, T1095).

Dosyalar:
- attack_T1547.001.md
- attack_T1571.md
- attack_T1095.md
- d3fend.md

Ortak belgelerden ilgili bölümler (_ortak_belgeler/):
- cisa_stopransomware_2023.txt — CISA/FBI/NSA/MS-ISAC, #StopRansomware Guide (Ekim 2023): müdahale adımı 15: dıştan-içe/içten-dışa kalıcılık mekanizmaları (s.26); RMM ve C2 tespiti (s.12, 16, 22-23)
- nist_sp800-61r3.txt — NIST SP 800-61r3, Incident Response Recommendations and Considerations for Cybersecurity Risk Management (Nisan 2025): RS.MI-02 (temizleme: kalıcılık mekanizmalarının kaldırılması), DE.CM-01 (ağ izleme)
