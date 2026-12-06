# D3FEND karşı önlemleri — ransomware

Kaynak: MITRE D3FEND ontolojisi (github.com/d3fend/d3fend-ontology, d3fend-protege.ttl, 2026-12-06 tarihli kopya) · https://d3fend.mitre.org
Lisans: D3FEND Terms of Use (atıfla kullanım serbest). © The MITRE Corporation.

Eşleme kuralı: ATT&CK tekniğinin dokunduğu dijital artefakt ile savunma tekniğinin dokunduğu artefakt aynıysa ya da savunmanınki onun (çok genel olmayan) üst sınıfıysa. Bu otomatik bir aday listesidir; class card yazılırken ilgili olanlar seçilecek.

## D3-CF Content Filtering  [-]
Content Filtering techniques aid in the process of analyzing an input file for malicious or erroneous content and outputting a sanitized version.
_Eşleşme: T1486 encrypts File ← filters File_

## D3-CI Configuration Inventory  [-]
Configuration inventory identifies and records the configuration of software and hardware and their components throughout the organization.
_Eşleşme: T1490 modifies OperatingSystemConfiguration ← inventories ConfigurationResource_

## D3-CM Content Modification  [-]
Modify content that does not comply with policy.
_Eşleşme: T1486 encrypts File ← modifies File_

## D3-CQ Content Quarantine  [-]
Transfer content that does not comply with policy to a quarantine zone.
_Eşleşme: T1486 encrypts File ← quarantines File_

## D3-FIM File Integrity Monitoring  [-]
Detecting any suspicious changes to files in a computer system.
_Eşleşme: T1486 encrypts File ← analyzes File_

## D3-LFP Local File Permissions  [-]
Local file permissions is the systematic process of defining, implementing, and managing access control policies that dictate user permissions for accessing files on a local system through the configuration of operating system functionality.
_Eşleşme: T1486 encrypts File ← restricts File_

## D3-RC Restore Configuration  [-]
Restoring an software configuration.
_Eşleşme: T1490 modifies OperatingSystemConfiguration ← restores ConfigurationResource_

## D3-RF Restore File  [-]
Restoring a file for an entity to access.
_Eşleşme: T1486 encrypts File ← restores File_

## D3-RFAM Remote File Access Mediation  [-]
Remote file access mediation is the process of managing and securing access to file systems over a network to ensure that only authorized users or processes can interact with remote files.
_Eşleşme: T1486 encrypts File ← isolates File_

## D3-DF Decoy File  [Deceive]
A file created for the purposes of deceiving an adversary.
_Eşleşme: T1486 encrypts File ← spoofs File_

## D3-CAA Connection Attempt Analysis  [Detect]
Analyzing failed connections in a network to detect unauthorized activity.
_Eşleşme: T1210 produces IntranetNetworkTraffic ← analyzes IntranetNetworkTraffic_

## D3-FA File Analysis  [Detect]
File Analysis is an analytic process to determine a file's status. For example: virus, trojan, benign, malicious, trusted, unauthorized, sensitive, etc.
_Eşleşme: T1486 encrypts File ← analyzes File_

## D3-MBT Memory Boundary Tracking  [Detect]
Analyzing a call stack for return addresses which point to unexpected  memory locations.
_Eşleşme: T1210 may-modify ProcessCodeSegment ← analyzes ProcessCodeSegment_

## D3-PCSV Process Code Segment Verification  [Detect]
Comparing the "text" or "code" memory segments to a source of truth.
_Eşleşme: T1210 may-modify ProcessCodeSegment ← verifies ProcessCodeSegment_

## D3-SSC Shadow Stack Comparisons  [Detect]
Comparing a call stack in system memory with a shadow call stack maintained by the processor to determine unauthorized shellcode activity.
_Eşleşme: T1210 may-modify StackFrame ← analyzes StackFrame_

## D3-FEV File Eviction  [Evict]
File eviction techniques delete files from system storage.
_Eşleşme: T1486 encrypts File ← deletes File_

## D3-FE File Encryption  [Harden]
Encrypting a file using a cryptographic key.
_Eşleşme: T1486 encrypts File ← encrypts File_

## D3-PSEP Process Segment Execution Prevention  [Harden]
Preventing execution of any address in a memory region other than the code segment.
_Eşleşme: T1210 may-modify ProcessCodeSegment ← neutralizes ProcessSegment_

## D3-SAOR Segment Address Offset Randomization  [Harden]
Randomizing the base (start) address of one or more segments of memory during the initialization of a process.
_Eşleşme: T1210 may-modify ProcessCodeSegment ← obfuscates ProcessSegment_

## D3-SFCV Stack Frame Canary Validation  [Harden]
Comparing a value stored in a stack frame with a known good value in order to prevent or detect a memory segment overwrite.
_Eşleşme: T1210 may-modify StackFrame ← validates StackFrame_
