# D3FEND karşı önlemleri — ddos

Kaynak: MITRE D3FEND ontolojisi (github.com/d3fend/d3fend-ontology, d3fend-protege.ttl, 2026-12-06 tarihli kopya) · https://d3fend.mitre.org
Lisans: D3FEND Terms of Use (atıfla kullanım serbest). © The MITRE Corporation.

Eşleme kuralı: ATT&CK tekniğinin dokunduğu dijital artefakt ile savunma tekniğinin dokunduğu artefakt aynıysa ya da savunmanınki onun (çok genel olmayan) üst sınıfıysa. Bu otomatik bir aday listesidir; class card yazılırken ilgili olanlar seçilecek.

## D3-ISVA Inbound Session Volume Analysis  [Detect]
Analyzing inbound network session or connection attempt volume.
_Eşleşme: T1498.001 creates InboundInternetNetworkTraffic ← analyzes InboundInternetNetworkTraffic_

## D3-ITF Inbound Traffic Filtering  [Isolate]
Restricting network traffic originating from untrusted networks destined towards a private host or enclave.
_Eşleşme: T1498.001 creates InboundInternetNetworkTraffic ← filters InboundNetworkTraffic_
