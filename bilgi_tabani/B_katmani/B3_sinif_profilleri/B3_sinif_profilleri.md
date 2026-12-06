<!-- B katmanı / B3 — TON_IoT sınıf profilleri. YALNIZCA eğitim setinden hesaplandı (74,639 akış; kopyalar ve çelişkili satırlar silinmiş, RF ile aynı bölme). Test seti kullanılmadı.
Kaynak: ton_iot.csv + MODEL/bolme_indeksleri.csv. Üreten kod: TON_IoT_B3_sinif_profilleri.py. -->

# TON_IoT class profiles (training split only)

Computed from the 74,639 training flows after removing duplicates and contradictory records. Numeric values: median [interquartile range] and the share of flows where the value is 0. 'n/a share' is the share of flows where the field does not apply ('-'). Categorical features show the most frequent values; features that are '-' in at least 99% of the class's flows are listed as not applicable.

## backdoor (1,573 training flows)

Distinctive compared with all other classes:
- service = -: 93% of backdoor flows vs 37% of other flows
- conn_state = REJ: 91% of backdoor flows vs 9% of other flows
- median duration = 0.001735 in backdoor vs other flows' IQR [0.00454725, 1.14294]
- median src_pkts = 1 in backdoor vs other flows' IQR [2, 6]
- median src_ip_bytes = 48 in backdoor vs other flows' IQR [112, 626]

| Numeric feature | median [IQR] | share = 0 | n/a share |
|---|---|---|---|
| duration | 0.001735 [0.000333 – 0.009662] | 0% | 0% |
| src_bytes | 0 [0 – 0] | 91% | 0% |
| dst_bytes | 0 [0 – 0] | 97% | 0% |
| missed_bytes | 0 [0 – 0] | 99% | 0% |
| src_pkts | 1 [1 – 1] | 0% | 0% |
| src_ip_bytes | 48 [48 – 48] | 0% | 0% |
| dst_pkts | 1 [1 – 1] | 0% | 0% |
| dst_ip_bytes | 40 [40 – 40] | 0% | 0% |

Always 0 in this class: dns_qclass, dns_qtype, dns_rcode, http_request_body_len, http_response_body_len, http_status_code

| Categorical feature | most frequent values (share) |
|---|---|
| proto | tcp (99%), udp (1%) |
| service | - (93%), smb (6%), smb;gssapi (1%), dce_rpc (0%) |
| conn_state | REJ (91%), RSTR (7%), SF (2%), S1 (1%) |

Not applicable in this class (≥99% '-'): http_trans_depth, http_version, weird_addl, dns_AA, dns_RD, dns_RA, dns_rejected, ssl_version, ssl_cipher, ssl_resumed, ssl_established, http_method, http_orig_mime_types, http_resp_mime_types, weird_name, weird_notice

## ddos (9,495 training flows)

Distinctive compared with all other classes:
- conn_state = S1: 34% of ddos flows vs 1% of other flows
- conn_state = S3: 29% of ddos flows vs 4% of other flows
- dns_RD = T: 28% of ddos flows vs 10% of other flows
- dns_RA = F: 27% of ddos flows vs 12% of other flows
- dns_rejected = T: 27% of ddos flows vs 1% of other flows

| Numeric feature | median [IQR] | share = 0 | n/a share |
|---|---|---|---|
| duration | 0.1708 [0.002491 – 60.46] | 0% | 0% |
| src_bytes | 0 [0 – 54] | 60% | 0% |
| dst_bytes | 0 [0 – 54] | 52% | 0% |
| missed_bytes | 0 [0 – 0] | 89% | 0% |
| src_pkts | 2 [1 – 3] | 0% | 0% |
| src_ip_bytes | 112 [86 – 164] | 0% | 0% |
| dst_pkts | 1 [1 – 2] | 1% | 0% |
| dst_ip_bytes | 86 [60 – 112] | 1% | 0% |
| dns_qclass | 0 [0 – 1] | 72% | 0% |
| dns_qtype | 0 [0 – 1] | 72% | 0% |
| dns_rcode | 0 [0 – 3] | 73% | 0% |
| http_response_body_len | 0 [0 – 0] | 100% | 0% |
| http_status_code | 0 [0 – 0] | 100% | 0% |

Always 0 in this class: http_request_body_len

| Categorical feature | most frequent values (share) |
|---|---|
| proto | tcp (72%), udp (28%) |
| service | - (62%), dns (28%), http (8%), ssl (2%) |
| conn_state | S1 (34%), SF (33%), S3 (29%), SHR (2%) |
| dns_AA | - (72%), F (28%) |
| dns_RD | - (72%), T (28%), F (0%) |
| dns_RA | - (72%), F (27%), T (1%) |
| dns_rejected | - (72%), T (27%), F (1%) |

Not applicable in this class (≥99% '-'): http_trans_depth, http_version, weird_addl, ssl_version, ssl_cipher, ssl_resumed, ssl_established, http_method, http_orig_mime_types, http_resp_mime_types, weird_name, weird_notice

## dos (5,146 training flows)

Distinctive compared with all other classes:
- service = -: 78% of dos flows vs 35% of other flows
- conn_state = REJ: 55% of dos flows vs 8% of other flows
- median duration = 0.0037915 in dos vs other flows' IQR [0.005292, 1.27517]
- median src_ip_bytes = 80 in dos vs other flows' IQR [112, 629]

| Numeric feature | median [IQR] | share = 0 | n/a share |
|---|---|---|---|
| duration | 0.003791 [0.0007792 – 0.02737] | 0% | 0% |
| src_bytes | 0 [0 – 0] | 78% | 0% |
| dst_bytes | 0 [0 – 0] | 78% | 0% |
| missed_bytes | 0 [0 – 0] | 100% | 0% |
| src_pkts | 2 [1 – 6] | 0% | 0% |
| src_ip_bytes | 80 [63 – 240] | 0% | 0% |
| dst_pkts | 1 [1 – 2] | 14% | 0% |
| dst_ip_bytes | 44 [40 – 95] | 14% | 0% |
| dns_qclass | 0 [0 – 0] | 80% | 0% |
| dns_qtype | 0 [0 – 0] | 80% | 0% |
| dns_rcode | 0 [0 – 0] | 98% | 0% |

Always 0 in this class: http_request_body_len, http_response_body_len, http_status_code

| Categorical feature | most frequent values (share) |
|---|---|
| proto | tcp (80%), udp (20%) |
| service | - (78%), dns (20%), ssl (1%), http (0%) |
| conn_state | REJ (55%), SF (21%), S0 (13%), RSTO (9%) |
| dns_AA | - (80%), F (20%) |
| dns_RD | - (80%), T (20%), F (0%) |
| dns_RA | - (80%), T (16%), F (4%) |
| dns_rejected | - (80%), F (16%), T (4%) |

Not applicable in this class (≥99% '-'): http_trans_depth, http_version, weird_addl, ssl_version, ssl_cipher, ssl_resumed, ssl_established, http_method, http_orig_mime_types, http_resp_mime_types, weird_name, weird_notice

## injection (15,778 training flows)

Distinctive compared with all other classes:
- service = http: 86% of injection flows vs 26% of other flows
- conn_state = SF: 91% of injection flows vs 38% of other flows
- median src_bytes = 258 in injection vs other flows' IQR [0, 155]
- median dst_bytes = 2205 in injection vs other flows' IQR [0, 651]
- median dst_pkts = 6 in injection vs other flows' IQR [1, 4]
- median dst_ip_bytes = 2286 in injection vs other flows' IQR [40, 919]

| Numeric feature | median [IQR] | share = 0 | n/a share |
|---|---|---|---|
| duration | 0.2532 [0.1286 – 1.264] | 0% | 0% |
| src_bytes | 258 [234 – 305] | 6% | 0% |
| dst_bytes | 2,205 [1,919 – 12,183] | 7% | 0% |
| missed_bytes | 0 [0 – 0] | 95% | 0% |
| src_pkts | 5 [5 – 6] | 0% | 0% |
| src_ip_bytes | 532 [462 – 593] | 0% | 0% |
| dst_pkts | 6 [5 – 11] | 0% | 0% |
| dst_ip_bytes | 2,286 [2,163 – 12,611] | 0% | 0% |
| dns_qclass | 0 [0 – 0] | 97% | 0% |
| dns_qtype | 0 [0 – 0] | 97% | 0% |
| dns_rcode | 0 [0 – 0] | 100% | 0% |
| http_response_body_len | 0 [0 – 0] | 100% | 0% |
| http_status_code | 0 [0 – 0] | 100% | 0% |

Always 0 in this class: http_request_body_len

| Categorical feature | most frequent values (share) |
|---|---|
| proto | tcp (97%), udp (3%) |
| service | http (86%), - (11%), dns (3%), ssl (0%) |
| conn_state | SF (91%), S2 (3%), S3 (2%), S1 (2%) |
| dns_AA | - (97%), F (3%) |
| dns_RD | - (97%), T (3%), F (0%) |
| dns_RA | - (97%), T (2%), F (1%) |
| dns_rejected | - (97%), F (2%), T (1%) |

Not applicable in this class (≥99% '-'): http_trans_depth, http_version, weird_addl, ssl_version, ssl_cipher, ssl_resumed, ssl_established, http_method, http_orig_mime_types, http_resp_mime_types, weird_name, weird_notice

## mitm (826 training flows)

Distinctive compared with all other classes:
- proto = udp: 56% of mitm flows vs 21% of other flows
- service = dns: 54% of mitm flows vs 21% of other flows
- service = ssl: 28% of mitm flows vs 1% of other flows
- dns_AA = F: 54% of mitm flows vs 16% of other flows
- dns_RD = T: 54% of mitm flows vs 12% of other flows
- dns_RA = T: 52% of mitm flows vs 4% of other flows
- dns_rejected = F: 54% of mitm flows vs 13% of other flows
- median dns_qclass = 1 in mitm vs other flows' IQR [0, 0]
- median dns_qtype = 1 in mitm vs other flows' IQR [0, 0]

| Numeric feature | median [IQR] | share = 0 | n/a share |
|---|---|---|---|
| duration | 0.0533 [0.01405 – 6.345] | 0% | 0% |
| src_bytes | 95 [76 – 629] | 4% | 0% |
| dst_bytes | 436 [218 – 3,642] | 7% | 0% |
| missed_bytes | 0 [0 – 0] | 99% | 0% |
| src_pkts | 4 [2 – 16] | 0% | 0% |
| src_ip_bytes | 216 [138 – 1,477] | 0% | 0% |
| dst_pkts | 2 [2 – 12] | 5% | 0% |
| dst_ip_bytes | 492 [291 – 3,936] | 5% | 0% |
| dns_qclass | 1 [0 – 1] | 46% | 0% |
| dns_qtype | 1 [0 – 1] | 46% | 0% |
| dns_rcode | 0 [0 – 0] | 100% | 0% |

Always 0 in this class: http_request_body_len, http_response_body_len, http_status_code

| Categorical feature | most frequent values (share) |
|---|---|
| proto | udp (56%), tcp (39%), icmp (5%) |
| service | dns (54%), ssl (28%), - (14%), http (4%) |
| conn_state | SF (87%), OTH (5%), RSTR (3%), RSTO (2%) |
| dns_AA | F (54%), - (46%) |
| dns_RD | T (54%), - (46%), F (0%) |
| dns_RA | T (52%), - (46%), F (2%) |
| dns_rejected | F (54%), - (46%), T (0%) |

Not applicable in this class (≥99% '-'): http_trans_depth, http_version, weird_addl, ssl_version, ssl_cipher, ssl_resumed, ssl_established, http_method, http_orig_mime_types, http_resp_mime_types, weird_name, weird_notice

## normal (18,926 training flows)

Distinctive compared with all other classes:
- proto = udp: 53% of normal flows vs 11% of other flows
- service = dns: 50% of normal flows vs 11% of other flows
- conn_state = S0: 62% of normal flows vs 3% of other flows
- dns_AA = F: 33% of normal flows vs 11% of other flows
- dns_RD = F: 23% of normal flows vs 0% of other flows
- dns_RA = F: 36% of normal flows vs 6% of other flows
- dns_rejected = F: 39% of normal flows vs 5% of other flows
- median dst_pkts = 0 in normal vs other flows' IQR [1, 6]
- median dst_ip_bytes = 0 in normal vs other flows' IQR [80, 2239]

| Numeric feature | median [IQR] | share = 0 | n/a share |
|---|---|---|---|
| duration | 0.2096 [0.01272 – 0.2736] | 1% | 0% |
| src_bytes | 0 [0 – 58] | 55% | 0% |
| dst_bytes | 0 [0 – 108.8] | 63% | 0% |
| missed_bytes | 0 [0 – 0] | 99% | 0% |
| src_pkts | 4 [1 – 120] | 13% | 0% |
| src_ip_bytes | 482 [70 – 4,800] | 13% | 0% |
| dst_pkts | 0 [0 – 1] | 62% | 0% |
| dst_ip_bytes | 0 [0 – 150] | 62% | 0% |
| dns_qclass | 0 [0 – 1] | 62% | 0% |
| dns_qtype | 0 [0 – 1] | 62% | 0% |
| dns_rcode | 0 [0 – 0] | 90% | 0% |
| http_trans_depth | 1 [1 – 1] | 0% | 99% |
| http_version | 1.1 [1.1 – 1.1] | 0% | 99% |
| http_request_body_len | 0 [0 – 0] | 100% | 0% |
| http_response_body_len | 0 [0 – 0] | 99% | 0% |
| http_status_code | 0 [0 – 0] | 99% | 0% |

| Categorical feature | most frequent values (share) |
|---|---|
| proto | udp (53%), tcp (47%), icmp (0%) |
| service | dns (50%), - (45%), http (3%), ssl (1%) |
| conn_state | S0 (62%), SF (24%), SHR (13%), OTH (1%) |
| dns_AA | - (61%), F (33%), T (6%) |
| dns_RD | - (61%), F (23%), T (16%) |
| dns_RA | - (61%), F (36%), T (3%) |
| dns_rejected | - (61%), F (39%), T (0%) |
| ssl_version | - (98%), TLSv12 (1%), TLSv13 (1%) |
| ssl_cipher | - (98%), TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256 (1%), TLS_AES_128_GCM_SHA256 (1%), TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384 (0%) |
| ssl_resumed | - (98%), F (1%), T (0%) |
| ssl_established | - (98%), F (1%), T (1%) |
| http_method | - (99%), GET (1%), POST (0%), HEAD (0%) |
| weird_name | - (99%), DNS_RR_unknown_type (1%), data_before_established (0%), bad_UDP_checksum (0%) |
| weird_notice | - (99%), F (1%) |

Not applicable in this class (≥99% '-'): weird_addl, http_orig_mime_types, http_resp_mime_types

## password (12,196 training flows)

Distinctive compared with all other classes:
- service = http: 84% of password flows vs 30% of other flows
- conn_state = SF: 89% of password flows vs 41% of other flows
- median duration = 0.0049255 in password vs other flows' IQR [0.0088105, 1.33099]

| Numeric feature | median [IQR] | share = 0 | n/a share |
|---|---|---|---|
| duration | 0.004925 [0.002401 – 0.01575] | 0% | 0% |
| src_bytes | 155 [147 – 161] | 8% | 0% |
| dst_bytes | 978 [501 – 2,875] | 8% | 0% |
| missed_bytes | 0 [0 – 0] | 100% | 0% |
| src_pkts | 5 [5 – 5] | 0% | 0% |
| src_ip_bytes | 421 [375 – 435] | 0% | 0% |
| dst_pkts | 5 [4 – 7] | 1% | 0% |
| dst_ip_bytes | 1,150 [823 – 3,195] | 1% | 0% |
| dns_qclass | 0 [0 – 0] | 99% | 0% |
| dns_qtype | 0 [0 – 0] | 99% | 0% |
| dns_rcode | 0 [0 – 0] | 100% | 0% |
| http_response_body_len | 0 [0 – 0] | 100% | 0% |
| http_status_code | 0 [0 – 0] | 100% | 0% |

Always 0 in this class: http_request_body_len

| Categorical feature | most frequent values (share) |
|---|---|
| proto | tcp (99%), udp (1%) |
| service | http (84%), - (8%), ftp (7%), dns (1%) |
| conn_state | SF (89%), REJ (7%), RSTR (3%), S0 (1%) |
| dns_AA | - (99%), F (1%) |
| dns_RD | - (99%), T (1%) |
| dns_RA | - (99%), T (1%), F (0%) |
| dns_rejected | - (99%), F (1%), T (0%) |

Not applicable in this class (≥99% '-'): http_trans_depth, http_version, weird_addl, ssl_version, ssl_cipher, ssl_resumed, ssl_established, http_method, http_orig_mime_types, http_resp_mime_types, weird_name, weird_notice

## ransomware (198 training flows)

Distinctive compared with all other classes:
- service = -: 98% of ransomware flows vs 38% of other flows
- conn_state = OTH: 98% of ransomware flows vs 0% of other flows
- median duration = 0 in ransomware vs other flows' IQR [0.004284, 1.08497]
- median src_pkts = 1 in ransomware vs other flows' IQR [2, 6]
- median dst_pkts = 0 in ransomware vs other flows' IQR [1, 6]
- median dst_ip_bytes = 0 in ransomware vs other flows' IQR [40, 2163]

| Numeric feature | median [IQR] | share = 0 | n/a share |
|---|---|---|---|
| src_pkts | 1 [1 – 1] | 4% | 0% |
| src_ip_bytes | 558 [236.2 – 1,048] | 4% | 0% |
| dst_pkts | 0 [0 – 0] | 96% | 0% |
| dst_ip_bytes | 0 [0 – 0] | 96% | 0% |

Always 0 in this class: duration, src_bytes, dst_bytes, missed_bytes, dns_qclass, dns_qtype, dns_rcode, http_request_body_len, http_response_body_len, http_status_code

| Categorical feature | most frequent values (share) |
|---|---|
| proto | tcp (99%), udp (1%) |
| service | - (98%), dce_rpc (1%), dns (1%) |
| conn_state | OTH (98%), S0 (1%), SH (1%) |

Not applicable in this class (≥99% '-'): http_trans_depth, http_version, weird_addl, dns_AA, dns_RD, dns_RA, dns_rejected, ssl_version, ssl_cipher, ssl_resumed, ssl_established, http_method, http_orig_mime_types, http_resp_mime_types, weird_name, weird_notice

## scanning (3,581 training flows)

Distinctive compared with all other classes:
- service = -: 87% of scanning flows vs 36% of other flows
- conn_state = REJ: 85% of scanning flows vs 7% of other flows
- median src_pkts = 1 in scanning vs other flows' IQR [2, 6]
- median src_ip_bytes = 44 in scanning vs other flows' IQR [112, 642]

| Numeric feature | median [IQR] | share = 0 | n/a share |
|---|---|---|---|
| duration | 0.02224 [0.004049 – 0.3471] | 0% | 0% |
| src_bytes | 0 [0 – 0] | 87% | 0% |
| dst_bytes | 0 [0 – 0] | 87% | 0% |
| src_pkts | 1 [1 – 2] | 0% | 0% |
| src_ip_bytes | 44 [44 – 88] | 0% | 0% |
| dst_pkts | 1 [1 – 1] | 0% | 0% |
| dst_ip_bytes | 40 [40 – 40] | 0% | 0% |
| dns_qclass | 0 [0 – 0] | 88% | 0% |
| dns_qtype | 0 [0 – 0] | 88% | 0% |
| dns_rcode | 0 [0 – 0] | 95% | 0% |

Always 0 in this class: missed_bytes, http_request_body_len, http_response_body_len, http_status_code

| Categorical feature | most frequent values (share) |
|---|---|
| proto | tcp (88%), udp (12%) |
| service | - (87%), dns (12%), ssl (1%), http (0%) |
| conn_state | REJ (85%), SF (13%), RSTO (2%), S0 (0%) |
| dns_AA | - (88%), F (12%) |
| dns_RD | - (88%), T (12%) |
| dns_RA | - (88%), F (11%), T (1%) |
| dns_rejected | - (88%), T (11%), F (1%) |

Not applicable in this class (≥99% '-'): http_trans_depth, http_version, weird_addl, ssl_version, ssl_cipher, ssl_resumed, ssl_established, http_method, http_orig_mime_types, http_resp_mime_types, weird_name, weird_notice

## xss (6,920 training flows)

Distinctive compared with all other classes:
- conn_state = S3: 31% of xss flows vs 5% of other flows
- median duration = 5.12682 in xss vs other flows' IQR [0.0036105, 0.411138]
- median src_bytes = 1540 in xss vs other flows' IQR [0, 221]
- median src_ip_bytes = 1146 in xss vs other flows' IQR [96, 577]

| Numeric feature | median [IQR] | share = 0 | n/a share |
|---|---|---|---|
| duration | 5.127 [0.9391 – 21.46] | 0% | 0% |
| src_bytes | 1,540 [0 – 2,731] | 29% | 0% |
| dst_bytes | 1,042 [47 – 1,577] | 25% | 0% |
| missed_bytes | 0 [0 – 0] | 96% | 0% |
| src_pkts | 5 [2 – 6] | 0% | 0% |
| src_ip_bytes | 1,146 [136 – 3,069] | 0% | 0% |
| dst_pkts | 4 [2 – 5] | 16% | 0% |
| dst_ip_bytes | 1,104 [115 – 1,827] | 16% | 0% |
| dns_qclass | 0 [0 – 0] | 87% | 0% |
| dns_qtype | 0 [0 – 0] | 87% | 0% |
| dns_rcode | 0 [0 – 0] | 99% | 0% |
| http_response_body_len | 0 [0 – 0] | 100% | 0% |
| http_status_code | 0 [0 – 0] | 100% | 0% |

Always 0 in this class: http_request_body_len

| Categorical feature | most frequent values (share) |
|---|---|
| proto | tcp (86%), udp (14%) |
| service | http (51%), - (35%), dns (14%) |
| conn_state | S3 (31%), SF (21%), RSTR (15%), S0 (11%) |
| dns_AA | - (86%), F (13%), T (0%) |
| dns_RD | - (86%), T (13%), F (0%) |
| dns_RA | - (86%), T (11%), F (3%) |
| dns_rejected | - (86%), F (11%), T (2%) |

Not applicable in this class (≥99% '-'): http_trans_depth, http_version, weird_addl, ssl_version, ssl_cipher, ssl_resumed, ssl_established, http_method, http_orig_mime_types, http_resp_mime_types, weird_name, weird_notice
