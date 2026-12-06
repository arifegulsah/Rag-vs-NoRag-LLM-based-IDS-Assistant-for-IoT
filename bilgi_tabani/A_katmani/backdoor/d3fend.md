# D3FEND karşı önlemleri — backdoor

Kaynak: MITRE D3FEND ontolojisi (github.com/d3fend/d3fend-ontology, d3fend-protege.ttl, 2026-12-06 tarihli kopya) · https://d3fend.mitre.org
Lisans: D3FEND Terms of Use (atıfla kullanım serbest). © The MITRE Corporation.

Eşleme kuralı: ATT&CK tekniğinin dokunduğu dijital artefakt ile savunma tekniğinin dokunduğu artefakt aynıysa ya da savunmanınki onun (çok genel olmayan) üst sınıfıysa. Bu otomatik bir aday listesidir; class card yazılırken ilgili olanlar seçilecek.

## D3-CI Configuration Inventory  [-]
Configuration inventory identifies and records the configuration of software and hardware and their components throughout the organization.
_Eşleşme: T1547.001 may-modify SystemConfigurationInitDatabaseRecord ← inventories ConfigurationResource_

## D3-CQ Content Quarantine  [-]
Transfer content that does not comply with policy to a quarantine zone.
_Eşleşme: T1547.001 may-modify SystemConfigurationInitDatabaseRecord ← quarantines DatabaseRecord_

## D3-RC Restore Configuration  [-]
Restoring an software configuration.
_Eşleşme: T1547.001 may-modify SystemConfigurationInitDatabaseRecord ← restores ConfigurationResource_

## D3-DA Dynamic Analysis  [Detect]
Executing or opening a file in a synthetic "sandbox" environment to determine if the file is a malicious program or if the file exploits another program such as a document reader.
_Eşleşme: T1547.001 may-modify UserStartupScriptFile ← analyzes ExecutableFile_

## D3-EFA Emulated File Analysis  [Detect]
Emulating instructions in a file looking for specific patterns.
_Eşleşme: T1547.001 may-modify UserStartupScriptFile ← analyzes ExecutableFile_

## D3-RPA Relay Pattern Analysis  [Detect]
The detection of an internal host relaying traffic between the internal network and the external network.
_Eşleşme: T1571 produces OutboundInternetNetworkTraffic ← analyzes OutboundInternetNetworkTraffic_

## D3-SICA System Init Config Analysis  [Detect]
Analysis of any system process startup configuration.
_Eşleşme: T1547.001 may-modify SystemConfigurationInitDatabaseRecord ← analyzes SystemInitConfiguration_

## D3-EAL Executable Allowlisting  [Isolate]
Using a digital signature to authenticate a file before opening.
_Eşleşme: T1547.001 may-modify UserStartupScriptFile ← blocks ExecutableFile_

## D3-EDL Executable Denylisting  [Isolate]
Blocking the execution of files on a host in accordance with defined application policy rules.
_Eşleşme: T1547.001 may-modify UserStartupScriptFile ← blocks ExecutableFile_

## D3-OTF Outbound Traffic Filtering  [Isolate]
Restricting network traffic originating from a private host or enclave destined towards untrusted networks.
_Eşleşme: T1571 produces OutboundInternetNetworkTraffic ← filters OutboundNetworkTraffic_
