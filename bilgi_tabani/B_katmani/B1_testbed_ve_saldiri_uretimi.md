<!-- B katmanı / B1 — TON_IoT testbed'i ve saldırıların üretilişi.
Kaynaklar: [M] Moustafa, N. (2021). A new distributed architecture for evaluating AI-based security systems at the edge: Network TON_IoT datasets. Sustainable Cities and Society, 72, 102994.
           [B] Booij, T. M., Chiscop, I., Meeuwissen, E., Moustafa, N., & den Hartog, F. T. H. (2022). ToN_IoT: The role of heterogeneity and the need for standardization of features and attack types in IoT network intrusion data sets. IEEE Internet of Things Journal, 9(1), 485-496.
İçerik makalelerden kendi cümlelerimizle özetlenmiştir; köşeli parantez içinde sayfa/bölüm verilir.
'Expected network trace' satırları bizim çıkarımımızdır, makalelerde yazmaz (B3 sınıf profilleriyle doğrulanacak).
Komut örnekleri makalelerde verilen örneklerin kısaltılmış halidir. Hazırlanma: 2026-12-06. -->

# TON_IoT network dataset: testbed and how each class was generated

## Testbed (all classes)
- Built at the UNSW Canberra IoT lab on VMware NSX / vCloud NFV with edge, fog and cloud layers [M s.3-5; B §III].
- Single subnet 192.168.1.0/24. Key hosts [M s.5-6, Fig.2; B Fig.1]:
  - 192.168.1.190: orchestrated server (Ubuntu 14.04) offering DNS (mydns.com), HTTP(S), DHCP, e-mail (Zimbra), Kerberos and FTP, and running the Ostinato traffic generator.
  - 192.168.1.152: middleware server (Ubuntu 18.04) with node-red and the Mosquitto MQTT broker, serving seven IoT/IIoT sensors (weather, garage door, fridge, Modbus, GPS tracker, motion light, thermostat) and publishing to a public HiveMQ dashboard.
  - Clients: Windows 7 (192.168.1.193), Windows 10 (192.168.1.195), a smart TV and two smartphones (DHCP).
  - Deliberately vulnerable targets: DVWA (192.168.1.192), OWASP Security Shepherd (192.168.1.184), Metasploitable3 (192.168.1.194), plus a public vulnerable PHP website in the cloud layer.
  - Attackers: Kali Linux VMs on 192.168.1.30-39 [M s.6].
  - Capture: Security Onion (192.168.1.180) received all traffic through a mirror port; packets were captured with netsniff-ng and flow records were produced with Zeek [M s.6].
- Labelling: the attacker IPs and timestamps of every attack were logged, and flows were labelled by matching flow identifiers and time with this ground truth [M s.6, s.8]. One consequence (our inference): every flow of an attacker IP during an attack window carries the attack label, including flows that look like ordinary handshakes.
- The authors themselves recommend removing source/destination IPs and ports when building ML models, because these make classification artificially easy [M s.9-10].

## Normal
- Legitimate activity of the orchestrated and middleware servers and the clients: MQTT publish/subscribe of sensor telemetry between edge, fog and cloud, Ostinato-generated traffic between VMs, and use of FTP, DNS and HTTP services on 192.168.1.190 [M s.7].

## Scanning
- Tools: Nessus and Nmap [M s.7; B §III.A].
- Source: attacker systems 192.168.1.20-38; targets: the whole 192.168.1.0/24 subnet and public vulnerable systems (public MQTT broker, vulnerable PHP website) [M s.7].
- Example given by the authors: an Nmap sweep of 192.168.1.40-254 and Nessus scans of the same range [M s.7].
- Expected network trace (our inference; not stated in [M] or [B]): many short connections to many ports/hosts, most rejected (REJ) or unanswered (S0).

## DoS
- Tool: Python scripts using Scapy [M s.7; B §III.A].
- Source: attackers 192.168.1.30, .31 and .39 against vulnerable elements of the IoT testbed [M s.7].
- The authors' example crafts TCP packets with randomised TTL, ACK number and window size towards the public MQTT broker (broker.hivemq.com) and sends them in bursts [M s.7].
- Expected network trace (our inference; not stated in [M] or [B]): many packets from one source, little or no reply (S0/REJ/OTH), zero payload bytes.

## DDoS
- Tools: Python/Scapy scripts and the ufonet toolkit driven by bash scripts [M s.7; B §III.A].
- Source: attackers 192.168.1.30, .31, .34, .35, .36, .37, .38 [M s.7].
- The authors' ufonet example combines several floods against an MQTT dashboard website: LOIC and LORIS (HTTP/slow-HTTP), ufosyn (SYN flood), spray, smurf (ICMP amplification), xmas, nuke and tachyon [M s.7].
- Note for explanations: a single flow record cannot show how many sources took part; the DoS/DDoS distinction comes from the testbed design (one vs. many attacker machines), not from one connection.

## Ransomware
- Tool: Metasploit framework from attackers 192.168.1.33 and .37 against Windows hosts and their IoT-monitoring web pages [M s.7].
- Initial access: exploitation of the SMB vulnerability known as EternalBlue [M s.7; B §III.A].
- Expected network trace (our inference; not stated in [M] or [B]): SMB exploitation traffic and Metasploit command-and-control connections (Metasploit's default handler port is 4444).

## Backdoor
- Tool: Metasploit; attackers 192.168.1.33 and .37 kept persistence on already-compromised machines by running the Meterpreter persistence script ("run persistence") [M s.7; B §III.A].
- The authors describe backdoors as the follow-up to other attacks (e.g. ransomware, DoS) to keep high-level access [M s.7].
- Expected network trace (our inference; not stated in [M] or [B]): repeated connections between the compromised Windows host and the attacker on non-standard ports (reverse shell / C2), often short or rejected while the handler is not listening.

## Injection
- Attackers 192.168.1.30, .31, .33, .35 injected inputs into the DVWA and Security Shepherd web applications and IoT web pages [M s.7].
- Covered techniques: SQL injection, client-side injection, broken authentication and data management, unintended data leakage [M s.7; B §III.A].
- The authors' example is an sqlmap run against the DVWA SQL injection page [M s.7].
- Expected network trace (our inference; not stated in [M] or [B]): HTTP connections to the vulnerable web applications with request bodies/URIs carrying payloads.

## XSS
- Attackers 192.168.1.32, .35, .36, .39 used the XSSer toolkit (via bash/Python scripts) against DVWA, Security Shepherd and IoT web pages [M s.7; B §III.A].
- Expected network trace (our inference; not stated in [M] or [B]): HTTP(S) connections to the same web applications as injection; payload differs (browser-side script instead of SQL), which flow features see only indirectly.

## Password
- Tools: Hydra and CeWL in automated bash scripts; attackers 192.168.1.30, .31, .32, .35, .38 [M s.7; B §III.A].
- Targets: operating systems, IoT services and web applications. Examples given: Hydra with a wordlist against FTP on 192.168.1.152, and CeWL against DVWA with HTTP Digest authentication [M s.7].
- Expected network trace (our inference; not stated in [M] or [B]): many short, similar login connections (FTP/HTTP) from the same source.

## MITM
- Tool: Ettercap from attackers 192.168.1.31 and .34 [M s.7].
- Techniques: ARP spoofing, ICMP redirection, port stealing and DHCP spoofing [M s.7; B §III.A].
- Expected network trace (our inference; not stated in [M] or [B]): ordinary-looking connections (DNS, HTTP) relayed through the attacker; at flow level MITM traffic often resembles normal traffic, consistent with MITM being the weakest class of our Random Forest (test F1 0.74).
