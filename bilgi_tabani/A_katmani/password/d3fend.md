# D3FEND karşı önlemleri — password

Kaynak: MITRE D3FEND ontolojisi (github.com/d3fend/d3fend-ontology, d3fend-protege.ttl, 2026-12-06 tarihli kopya) · https://d3fend.mitre.org
Lisans: D3FEND Terms of Use (atıfla kullanım serbest). © The MITRE Corporation.

Eşleme kuralı: ATT&CK tekniğinin dokunduğu dijital artefakt ile savunma tekniğinin dokunduğu artefakt aynıysa ya da savunmanınki onun (çok genel olmayan) üst sınıfıysa. Bu otomatik bir aday listesidir; class card yazılırken ilgili olanlar seçilecek.

## D3-AEM Application Exception Monitoring  [-]
Monitoring the failures of system counters and timers.
_Eşleşme: T1110.001 modifies AuthenticationLog ← monitors Log_

## D3-ANCI Authentication Cache Invalidation  [-]
Removing tokens or credentials from an authentication cache to prevent further user associated account accesses.
_Eşleşme: T1110.001 accesses Password ← deletes Credential_

## D3-CR Credential Revocation  [-]
Deleting a set of credentials permanently to prevent them from being used to authenticate.
_Eşleşme: T1110.001 accesses Password ← deletes Credential_

## D3-CTS Credential Transmission Scoping  [-]
Limiting the transmission of a credential to a scoped set of relying parties.
_Eşleşme: T1110.001 accesses Password ← isolates Credential_

## D3-MFA Multi-factor Authentication  [-]
Requiring proof of two or more pieces of evidence in order to authenticate a user.
_Eşleşme: T1110.001 accesses Password ← uses Credential_

## D3-OPM Operational Process Monitoring  [-]
Monitoring physical parameters and operator actions related to an operational environment.
_Eşleşme: T1110.001 modifies AuthenticationLog ← monitors EventLog_

## D3-PWA Password Authentication  [-]
Password authentication is a security mechanism used to verify the identity of a user or entity attempting to access a system or resource by requiring the input of a secret string of characters, known as a password, that is associated with the user or entity.
_Eşleşme: T1110.001 accesses Password ← uses Password_

## D3-RIC Reissue Credential  [-]
Issue a new credential to a user which supersedes their old credential.
_Eşleşme: T1110.001 accesses Password ← restores Credential_

## D3-DUC Decoy User Credential  [Deceive]
A Credential created for the purpose of deceiving an adversary.
_Eşleşme: T1110.001 accesses Password ← spoofs Credential_

## D3-ANET Authentication Event Thresholding  [Detect]
Collecting authentication events, creating a baseline user profile, and determining whether authentication events are consistent with the baseline profile.
_Eşleşme: T1110.001 produces Authentication ← analyzes Authentication_

## D3-CCSA Credential Compromise Scope Analysis  [Detect]
Determining which credentials may have been compromised by analyzing the user logon history of a particular system.
_Eşleşme: T1110.001 accesses Password ← analyzes Credential_

## D3-RAPA Resource Access Pattern Analysis  [Detect]
Analyzing the resources accessed by a user to identify unauthorized activity.
_Eşleşme: T1110.001 produces Authentication ← analyzes Authentication_

## D3-SDA Session Duration Analysis  [Detect]
Analyzing the duration of user sessions in order to detect unauthorized  activity.
_Eşleşme: T1110.001 produces Authentication ← analyzes Authentication_

## D3-CDP Change Default Password  [Harden]
Changing the default password means replacing the factory-set credentials with a strong, unique password before the device is deployed, preventing unauthorized access.
_Eşleşme: T1110.001 accesses Password ← strengthens Password_

## D3-CH Credential Hardening  [Harden]
Credential Hardening techniques modify system or network properties in order to protect system or network/domain credentials.
_Eşleşme: T1110.001 accesses Password ← hardens Credential_

## D3-CRO Credential Rotation  [Harden]
Credential rotation is a security procedure in which authentication credentials, such as passwords, API keys, or certificates, are regularly changed or replaced to minimize the risk of unauthorized access.
_Eşleşme: T1110.001 accesses Password ← regenerates Credential_

## D3-OTP One-time Password  [Harden]
A one-time password is valid for only one user authentication.
_Eşleşme: T1110.001 accesses Password ← use-limits Password_

## D3-PR Password Rotation  [Harden]
Password rotation is a security policy that mandates the periodic change of user account passwords to mitigate the risk of unauthorized access due to compromised credentials.
_Eşleşme: T1110.001 accesses Password ← regenerates Password_

## D3-SPP Strong Password Policy  [Harden]
Modifying system configuration to increase password strength.
_Eşleşme: T1110.001 accesses Password ← strengthens Password_
