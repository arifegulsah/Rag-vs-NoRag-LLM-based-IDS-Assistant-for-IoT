# password — A katmanı kaynakları

Eşleme gerekçesi: Hydra (ör. FTP 192.168.1.152) ve CeWL (DVWA HTTP Digest) ile sözlük tabanlı parola deneme (Moustafa 2021, s.7) -> T1110.001. Parola püskürtme bildirilmediği için T1110.003 çıkarıldı.

Dosyalar:
- attack_T1110.md
- attack_T1110.001.md
- capec_CAPEC-112.md
- capec_CAPEC-49.md
- capec_CAPEC-16.md
- d3fend.md
- owasp_Authentication.md
- owasp_Credential_Stuffing_Prevention.md
- owasp_Multifactor_Authentication.md

Ortak belgelerden ilgili bölümler (_ortak_belgeler/):
- nist_sp800-115.txt — NIST SP 800-115, Technical Guide to Information Security Testing and Assessment (Eylül 2008): Bölüm 5.1 (parola kırma: sözlük, hibrit, kaba kuvvet)
- cisa_stopransomware_2023.txt — CISA/FBI/NSA/MS-ISAC, #StopRansomware Guide (Ekim 2023): 'Initial Access Vector: Compromised Credentials' (s.9-10): MFA, hesap kilitleme, 15+ karakter parola, başarısız giriş izleme
