<!-- Ortak istem bileşeni: öznitelik sözlüğü. RAG'li ve RAG'siz koşulların İKİSİNDE de isteme girer.
Tanımlar: [M] Moustafa, N. (2021). A new distributed architecture for evaluating AI-based security systems at the edge: Network TON_IoT datasets. Sustainable Cities and Society, 72, 102994. Tablo 1-6; [B] Booij, T. M., Chiscop, I., Meeuwissen, E., Moustafa, N., & den Hartog, F. T. H. (2022). ToN_IoT: The role of heterogeneity and the need for standardization of features and attack types in IoT network intrusion data sets. IEEE Internet of Things Journal, 9(1), 485-496. Tablo I-VI;
Zeek conn.log belgeleri (github.com/zeek/zeek, scripts/base/protocols/conn/main.zeek, BSD lisansı).
Değer envanteri: ton_iot.csv (211.043 satır). Hazırlanma: 2026-12-06. -->

# Feature dictionary: TON_IoT network flows (Zeek connection records)

Each record is one connection (flow) as summarised by Zeek. 'Originator' (src) is the side that started the connection; 'responder' (dst) is the other side. In this dataset '-' means the field does not apply to the flow (e.g. DNS fields on a non-DNS flow); numeric DNS/HTTP fields use 0 for the same purpose.

## Features used by the classifier (33)

- **proto** (categorical): Transport protocol of the connection (tcp, udp, icmp).
- **service** (categorical): Application protocol(s) Zeek confirmed in the connection by dynamic protocol detection (e.g. dns, http, ssl, ftp, smb). '-' = none identified.
- **duration** (numeric): Connection duration in seconds (time of last minus first packet). Trailing non-productive TCP packets after a direction is closed are not counted.
- **src_bytes** (numeric): Payload bytes sent by the originator (for TCP taken from sequence numbers; can be inaccurate for large connections).
- **dst_bytes** (numeric): Payload bytes sent by the responder (same method as src_bytes).
- **conn_state** (categorical): Zeek connection state summarising how the connection started and ended; see the code table below.
- **missed_bytes** (numeric): Bytes missed in content gaps (indicates packet loss in the capture).
- **src_pkts** (numeric): Number of packets sent by the originator.
- **src_ip_bytes** (numeric): IP-level bytes sent by the originator, from the IP total_length header field (headers + payload).
- **dst_pkts** (numeric): Number of packets sent by the responder.
- **dst_ip_bytes** (numeric): IP-level bytes sent by the responder, from the IP total_length header field.
- **dns_qclass** (numeric): DNS query class (1 = IN; 32769 = IN with the unicast-response bit set, typical of mDNS). 0 = not a DNS flow.
- **dns_qtype** (numeric): DNS query type (1 = A, 2 = NS, 6 = SOA, 12 = PTR, 16 = TXT, 28 = AAAA, 32 = NB/NetBIOS, 33 = SRV, 43 = DS, 48 = DNSKEY, 255 = ANY). 0 = not a DNS flow.
- **dns_rcode** (numeric): DNS response code (0 = NOERROR, 2 = SERVFAIL, 3 = NXDOMAIN, 5 = REFUSED). 0 is also used when the flow is not DNS.
- **dns_AA** (categorical): DNS Authoritative Answer flag (T = server is authoritative). '-' = not a DNS flow.
- **dns_RD** (categorical): DNS Recursion Desired flag (T = recursive lookup requested). '-' = not a DNS flow.
- **dns_RA** (categorical): DNS Recursion Available flag (T = server supports recursion). '-' = not a DNS flow.
- **dns_rejected** (categorical): T if the DNS query was rejected by the server. '-' = not a DNS flow.
- **ssl_version** (categorical): TLS/SSL version chosen by the server. '-' = no TLS seen.
- **ssl_cipher** (categorical): Cipher suite chosen by the server. '-' = no TLS seen.
- **ssl_resumed** (categorical): T if the TLS session was resumed from an earlier one. '-' = no TLS seen.
- **ssl_established** (categorical): T if the TLS handshake completed. '-' = no TLS seen.
- **http_trans_depth** (categorical): Position of the request in a pipelined HTTP connection (1 = first request). '-' = no HTTP transaction logged. Preprocessing: '-' converted to -1 before modelling.
- **http_method** (categorical): HTTP request method (GET, POST, HEAD). '-' = no HTTP transaction logged.
- **http_version** (categorical): HTTP version (e.g. 1.1). '-' = no HTTP transaction logged. Preprocessing: '-' converted to -1 before modelling.
- **http_request_body_len** (numeric): Uncompressed size of data sent by the HTTP client (bytes). 0 when absent.
- **http_response_body_len** (numeric): Uncompressed size of data sent by the HTTP server (bytes). 0 when absent.
- **http_status_code** (numeric): HTTP status code returned by the server (e.g. 200, 302, 404). 0 when absent.
- **http_orig_mime_types** (categorical): MIME types of content sent by the client. '-' = none.
- **http_resp_mime_types** (categorical): MIME types of content sent by the server. '-' = none.
- **weird_name** (categorical): Name of a protocol anomaly Zeek observed in the connection (e.g. bad_TCP_checksum, data_before_established). '-' = none.
- **weird_addl** (categorical): Additional information attached to the anomaly. '-' = none. Preprocessing: '-' converted to -1 before modelling.
- **weird_notice** (categorical): T if the anomaly was escalated to a Zeek notice. '-' = no anomaly.

## conn_state codes (Zeek)

- **S0**: Connection attempt seen, no reply.
- **S1**: Connection established, not terminated (no byte counts).
- **SF**: Normal establishment and termination.
- **REJ**: Connection attempt rejected.
- **S2**: Established; originator attempted to close, no reply from responder.
- **S3**: Established; responder attempted to close, no reply from originator.
- **RSTO**: Established; originator aborted with RST.
- **RSTR**: Responder sent a RST.
- **RSTOS0**: Originator sent SYN then RST; no SYN-ACK seen.
- **RSTRH**: Responder sent SYN-ACK then RST; no SYN from originator seen.
- **SH**: Originator sent SYN then FIN; no SYN-ACK seen (half-open).
- **SHR**: Responder sent SYN-ACK then FIN; no SYN from originator seen.
- **OTH**: No SYN seen, only midstream traffic (e.g. partial connection).

## Fields present in the raw record but not used by the classifier

- **src_ip**: Source (originator) IP address. (network identifier)
- **src_port**: Source (originator) TCP/UDP port; for ICMP, Zeek stores the ICMP message type here. (network identifier)
- **dst_ip**: Destination (responder) IP address. (network identifier)
- **dst_port**: Destination (responder) TCP/UDP port; for ICMP, Zeek stores the ICMP message code here. (network identifier)
- **dns_query**: Domain name asked in the DNS query. (free text / testbed-specific identifier)
- **ssl_subject**: Subject of the server's X.509 certificate. (free text / testbed-specific identifier)
- **ssl_issuer**: Issuer (certificate authority) of the server's X.509 certificate. (free text / testbed-specific identifier)
- **http_uri**: URI requested in the HTTP request. (free text / testbed-specific identifier)
- **http_user_agent**: User-Agent header of the HTTP request. (free text / testbed-specific identifier)
- **label**: 0 = normal, 1 = attack. (binary label (leaks the target))
- **type**: Class: normal, scanning, dos, ddos, injection, xss, password, backdoor, ransomware, mitm. (target class)
