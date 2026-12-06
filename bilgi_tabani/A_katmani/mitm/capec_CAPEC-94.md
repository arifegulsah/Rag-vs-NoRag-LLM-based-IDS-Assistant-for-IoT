# CAPEC-94 Adversary in the Middle (AiTM)

Kaynak: MITRE CAPEC (STIX 2.1, sürüm 3.9) · https://capec.mitre.org/data/definitions/94.html
Lisans: CAPEC Terms of Use (atıfla çoğaltma serbest). © The MITRE Corporation.
Soyutlama: Meta · Olasılık: High · Şiddet: Very High

## Tanım

An adversary targets the communication between two components (typically client and server), in order to alter or obtain data from transactions. A general approach entails the adversary placing themself within the communication channel between the two components.

Whenever one component attempts to communicate with the other (data flow, authentication challenges, etc.), the data first flows through the adversary, who has the opportunity to observe or alter it, before being passed on to the intended recipient as if it was never observed. This interposition is transparent leaving the two compromised components unaware of the potential corruption or leakage of their communications. The potential for these attacks yields an implicit lack of trust in communication or identify between two components.
These attacks differ from Sniffing Attacks (CAPEC-157) since these attacks often modify the communications prior to delivering it to the intended recipient.

## Önkoşullar
- There are two components communicating with each other.
- An attacker is able to identify the nature and mechanism of communication between the two target components.
- An attacker can eavesdrop on the communication between the target components.
- Strong mutual authentication is not used between the two target components yielding opportunity for attacker interposition.
- The communication occurs in clear (not encrypted) or with insufficient and spoofable encryption.

## Yürütme akışı

Explore
- Determine Communication Mechanism: The adversary determines the nature and mechanism of communication between two components, looking for opportunities to exploit. Techniques Perform a sniffing attack and observe communication to determine a communication protocol. Look for application documentation that might describe a communication mechanism used by a target.

Experiment
- Position In Between Targets: The adversary inserts themself into the communication channel initially acting as a routing proxy between the two targeted components. Techniques Install spyware on a client that will intercept outgoing packets and route them to their destination as well as route incoming packets back to the client. Exploit a weakness in an encrypted communication mechanism to gain access to traffic. Look for outdated mechanisms such as SSL.

Exploit
- Use Intercepted Data Maliciously: The adversary observes, filters, or alters passed data of its choosing to gain access to sensitive information or to manipulate the actions of the two target components for their own purposes. Techniques Prevent some messages from reaching their destination, causing a denial of service.

## Sonuçlar
- Access_Control: Gain Privileges
- Authorization: Gain Privileges
- Confidentiality: Gain Privileges, Read Data
- Integrity: Modify Data

## Önlemler (CAPEC mitigations)
- Ensure Public Keys are signed by a Certificate Authority
- Encrypt communications using cryptography (e.g., SSL/TLS)
- Use Strong mutual authentication to always fully authenticate both ends of any communications channel.
- Exchange public keys using a secure channel
