# D3FEND karşı önlemleri — mitm

Kaynak: MITRE D3FEND ontolojisi (github.com/d3fend/d3fend-ontology, d3fend-protege.ttl, 2026-12-06 tarihli kopya) · https://d3fend.mitre.org
Lisans: D3FEND Terms of Use (atıfla kullanım serbest). © The MITRE Corporation.

Eşleme kuralı: ATT&CK tekniğinin dokunduğu dijital artefakt ile savunma tekniğinin dokunduğu artefakt aynıysa ya da savunmanınki onun (çok genel olmayan) üst sınıfıysa. Bu otomatik bir aday listesidir; class card yazılırken ilgili olanlar seçilecek.

##  D3-APCA Application Protocol Command Analysis  [Detect]
Analyzing application protocol level remote commands to detect unauthorized activity.
_Eşleşme: T1557 produces NetworkTraffic ← monitors NetworkTraffic_

## D3-CSPP Client-server Payload Profiling  [Detect]
Comparing client-server request and response payloads to a baseline profile to identify outliers.
_Eşleşme: T1557 produces NetworkTraffic ← analyzes NetworkTraffic_

## D3-NTCD Network Traffic Community Deviation  [Detect]
Establishing baseline communities of network hosts and identifying statistically divergent inter-community communication.
_Eşleşme: T1557 produces NetworkTraffic ← analyzes NetworkTraffic_

## D3-NTSA Network Traffic Signature Analysis  [Detect]
Analyzing network traffic and compares it to known signatures
_Eşleşme: T1557 produces NetworkTraffic ← analyzes NetworkTraffic_

## D3-PHDURA Per Host Download-Upload Ratio Analysis  [Detect]
Detecting anomalies that indicate malicious activity by comparing the amount of data downloaded versus data uploaded by a host.
_Eşleşme: T1557 produces NetworkTraffic ← analyzes NetworkTraffic_

## D3-PMAD Protocol Metadata Anomaly Detection  [Detect]
Collecting network communication protocol metadata and identifying statistical outliers.
_Eşleşme: T1557 produces NetworkTraffic ← analyzes NetworkTraffic_

## D3-RTSD Remote Terminal Session Detection  [Detect]
Detection of an unauthorized remote live terminal console session by examining network traffic to a network host.
_Eşleşme: T1557 produces NetworkTraffic ← analyzes NetworkTraffic_

## D3-UGLPA User Geolocation Logon Pattern Analysis  [Detect]
Monitoring geolocation data of user logon attempts and comparing it to a baseline user behavior profile to identify anomalies in logon location.
_Eşleşme: T1557 produces NetworkTraffic ← analyzes NetworkTraffic_

## D3-NTF Network Traffic Filtering  [Isolate]
Restricting network traffic originating from any location.
_Eşleşme: T1557 produces NetworkTraffic ← filters NetworkTraffic_
