# TON_IoT bilgi tabanı — ham kaynaklar (A katmanı + B1 + öznitelik sözlüğü)

Güncelleme: 2026-12-06 · Proje: Feyza Hoca dersi, LLM destekli saldırı analiz asistanı (RAG'li / RAG'siz)

Bu klasör class card'ların yazılacağı HAM kaynakları içerir. RAG'e doğrudan girmez; her sınıf için
bu dosyalardan, kaynak kimlikleri korunarak 1-2 sayfalık bir class card yazılacak.

## Klasör yapısı
```
bilgi_tabani/
├── README.md, MANIFEST.csv          ← her dosyanın kaynağı, sürümü, lisansı, URL'si
├── build_A.py, build_B.py           ← her şeyi yeniden üreten kodlar
├── A_katmani/                       ← genel/otoriter bilgi ("ne?" ve "ne yapmalı?")
│   ├── <sınıf>/                     ← 10 sınıf: README (eşleme gerekçesi) + ATT&CK, CAPEC, D3FEND, OWASP dosyaları
│   └── _ortak_belgeler/             ← CISA DDoS, CISA #StopRansomware, NIST SP 800-61r3, NIST SP 800-115,
│                                      RFC 4987, RFC 2827 (tam metin; her sınıfın README'si ilgili bölümleri gösterir)
├── B_katmani/                       ← veri setine özgü bilgi ("neden bu sınıf?")
│   └── B1_testbed_ve_saldiri_uretimi.md   ← testbed, saldırı başına araç/saldırgan/hedef (Moustafa 2021, Booij vd. 2022)
└── ortak_istem/                     ← RAG'li ve RAG'siz koşulların İKİSİNDE de isteme girecek
    ├── oznitelik_sozlugu.md         ← 33 model özniteliği + conn_state kodları + modelde olmayan alanlar
    └── oznitelik_sozlugu.csv        ← aynı bilgi + ton_iot.csv'deki değer envanteri
```
Sonradan eklenenler: `B_katmani/B3_sinif_profilleri/` (src/03_class_profiles_B3.py ile eğitim setinden) ve
`class_cards/` (10 sınıf kartı; RAG'in asıl belgeleri). B4 model kartı kullanılmadı.

## Sınıf → kaynak eşlemesi (Moustafa 2021 saldırı senaryolarına göre kesinleşti)
| Sınıf | ATT&CK | CAPEC | OWASP | Ortak belgeler |
|---|---|---|---|---|
| scanning | T1046, T1595, T1595.001, T1595.002 | 169, 300, 310 | — | NIST 800-115 §4.1-4.3 |
| dos | T1498, T1498.001, T1499, T1499.001, T1499.002 | 125, 482, 469 | Denial of Service | CISA DDoS, RFC 4987, RFC 2827 |
| ddos | dos + T1498.002 (smurf/yansıtma) | 125, 482, 469 | Denial of Service | CISA DDoS, RFC 4987, RFC 2827 |
| injection | T1190 | 66 | SQLi Prevention, Injection Prevention, Input Validation | NIST 800-115 Ek C |
| xss | T1190 | 63 | XSS Prevention, Input Validation | NIST 800-115 Ek C |
| password | T1110, T1110.001 | 112, 49, 16 | Authentication, Credential Stuffing, MFA | NIST 800-115 §5.1, CISA #StopRansomware (kimlik bilgileri) |
| backdoor | T1547.001, T1571, T1095 | — | — | CISA #StopRansomware (kalıcılık), NIST 800-61r3 |
| ransomware | T1486, T1490, T1210 (EternalBlue) | — | — | CISA #StopRansomware, NIST 800-61r3 |
| mitm | T1557, T1557.002, T1557.003 | 94, 158 | — | CISA #StopRansomware (ARP zehirlenmesi), NIST 800-61r3 |
| normal | — | — | — | — (yalnızca B katmanı) |

İlk taslağa göre değişiklikler (Moustafa 2021 okunduktan sonra):
- **backdoor** kesinleşti: Metasploit "run persistence" → kalıcılık T1547.001; ağda görünen kısım 4444/8080'e C2 → T1571, T1095. (T1071 çıkarıldı.)
- **ransomware**: EternalBlue (SMB) ile giriş → T1210 eklendi.
- **ddos**: ufonet smurf/tachyon yansıtma taşkınları → T1498.002 eklendi.
- **injection**: komut enjeksiyonu bildirilmediği için T1059, CAPEC-248/88 ve OWASP OS Command Injection çıkarıldı.
- **password**: parola püskürtme bildirilmediği için T1110.003 çıkarıldı (Hydra/CeWL = sözlük saldırısı, T1110.001).

## Kaynaklar ve lisanslar
| Kaynak | Sürüm | Nereden | Lisans |
|---|---|---|---|
| MITRE ATT&CK Enterprise | v20.1 | github.com/mitre-attack/attack-stix-data | MITRE ATT&CK Terms of Use (atıfla serbest) |
| MITRE CAPEC | STIX 2.1 (3.9) | github.com/mitre/cti | CAPEC Terms of Use (atıfla serbest) |
| MITRE D3FEND | ontoloji kopyası 2026-12-06 | github.com/d3fend/d3fend-ontology | D3FEND Terms of Use (atıfla serbest) |
| OWASP Cheat Sheet Series | GitHub 2026-12-06 | github.com/OWASP/CheatSheetSeries | CC BY-SA 4.0 |
| CISA DDoS rehberi, CISA #StopRansomware | 2024, 2023 | kullanıcı indirdi | TLP:CLEAR, ABD kamu belgesi |
| NIST SP 800-61r3, SP 800-115 | 2025, 2008 | kullanıcı indirdi | ABD'de telif dışı; atıf rica edilir |
| RFC 4987, RFC 2827 | 2007, 2000 | kullanıcı indirdi | IETF Trust / ISOC; değiştirilmeden çoğaltılabilir |
| Moustafa 2021, Booij vd. 2022 | — | kullanıcı indirdi | Telifli (Elsevier, IEEE): tam metin KONMADI; B1'de kendi cümlelerimizle, sayfa referanslı özet |
| Zeek conn.log tanımları | GitHub master | github.com/zeek/zeek | BSD |

## Notlar
- **scanning** için D3FEND eşleşmesi çıkmadı (ontolojide T1046/T1595'in artefaktı tanımlı değil); önlemler ATT&CK ve NIST 800-115'ten.
- B1'deki "Expected network trace" satırları bizim çıkarımımızdır, makalelerde yazmaz; B3 sınıf profilleriyle doğrulanacak.
- Öznitelik sözlüğü bilinçli olarak B katmanının dışında: iki koşulda da istemde olacağı için RAG farkının "sütun anlamını bilmek"le karışmasını önler.
