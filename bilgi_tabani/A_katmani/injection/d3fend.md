# D3FEND karşı önlemleri — injection

Kaynak: MITRE D3FEND ontolojisi (github.com/d3fend/d3fend-ontology, d3fend-protege.ttl, 2026-12-06 tarihli kopya) · https://d3fend.mitre.org
Lisans: D3FEND Terms of Use (atıfla kullanım serbest). © The MITRE Corporation.

Eşleme kuralı: ATT&CK tekniğinin dokunduğu dijital artefakt ile savunma tekniğinin dokunduğu artefakt aynıysa ya da savunmanınki onun (çok genel olmayan) üst sınıfıysa. Bu otomatik bir aday listesidir; class card yazılırken ilgili olanlar seçilecek.

## D3-DQSA Database Query String Analysis  [Detect]
Analyzing database queries to detect [SQL Injection](https://capec.mitre.org/data/definitions/66.html).
_Eşleşme: T1190 injects DatabaseQuery ← analyzes DatabaseQuery_

## D3-ISVA Inbound Session Volume Analysis  [Detect]
Analyzing inbound network session or connection attempt volume.
_Eşleşme: T1190 produces InboundInternetNetworkTraffic ← analyzes InboundInternetNetworkTraffic_

## D3-PSEP Process Segment Execution Prevention  [Harden]
Preventing execution of any address in a memory region other than the code segment.
_Eşleşme: T1190 modifies ProcessSegment ← neutralizes ProcessSegment_

## D3-SAOR Segment Address Offset Randomization  [Harden]
Randomizing the base (start) address of one or more segments of memory during the initialization of a process.
_Eşleşme: T1190 modifies ProcessSegment ← obfuscates ProcessSegment_

## D3-ITF Inbound Traffic Filtering  [Isolate]
Restricting network traffic originating from untrusted networks destined towards a private host or enclave.
_Eşleşme: T1190 produces InboundInternetNetworkTraffic ← filters InboundNetworkTraffic_
