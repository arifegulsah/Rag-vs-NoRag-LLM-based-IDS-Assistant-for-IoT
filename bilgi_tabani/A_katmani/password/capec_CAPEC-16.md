# CAPEC-16 Dictionary-based Password Attack

Kaynak: MITRE CAPEC (STIX 2.1, sürüm 3.9) · https://capec.mitre.org/data/definitions/16.html
Lisans: CAPEC Terms of Use (atıfla çoğaltma serbest). © The MITRE Corporation.
Soyutlama: Detailed · Olasılık: Medium · Şiddet: High

## Tanım

An attacker tries each of the words in a dictionary as passwords to gain access to the system via some user's account. If the password chosen by the user was a word within the dictionary, this attack will be successful (in the absence of other mitigations). This is a specific instance of the password brute forcing attack pattern.
Dictionary Attacks differ from similar attacks such as Password Spraying (CAPEC-565) and Credential Stuffing (CAPEC-600), since they leverage unknown username/password combinations and don't care about inducing account lockouts.

## Önkoşullar
- The system uses one factor password based authentication.
- The system does not have a sound password policy that is being enforced.
- The system does not implement an effective password throttling mechanism.

## Yürütme akışı

Explore
- Determine application's/system's password policy: Determine the password policies of the target application/system. Techniques Determine minimum and maximum allowed password lengths. Determine format of allowed passwords (whether they are required or allowed to contain numbers, special characters, etc., or whether they are allowed to contain words from the dictionary). Determine account lockout policy (a strict account lockout policy will prevent brute force attacks).
- Select dictionaries: Pick the dictionaries to be used in the attack (e.g. different languages, specific terminology, etc.) Techniques Select dictionary based on particular users' preferred languages. Select dictionary based on the application/system's supported languages.
- Determine username(s) to target: Determine username(s) whose passwords to crack. Techniques Obtain username(s) by sniffing network packets. Obtain username(s) by querying application/system (e.g. if upon a failed login attempt, the system indicates whether the entered username was valid or not) Obtain usernames from filesystem (e.g. list of directories in C:\Documents and Settings\ in Windows, and list in /etc/passwd in UNIX-like systems)

Exploit
- Use dictionary to crack passwords.: Use a password cracking tool that will leverage the dictionary to feed passwords to the system and see if they work. Techniques Try all words in the dictionary, as well as common misspellings of the words as passwords for the chosen username(s). Try common combinations of words in the dictionary, as well as common misspellings of the combinations as passwords for the chosen username(s).

## Sonuçlar
- Access_Control: Gain Privileges
- Authentication: Gain Privileges
- Confidentiality: Gain Privileges, Read Data
- Integrity: Modify Data

## Önlemler (CAPEC mitigations)
- Create a strong password policy and ensure that your system enforces this policy.
- Implement an intelligent password throttling mechanism. Care must be taken to assure that these mechanisms do not excessively enable account lockout attacks such as CAPEC-2.
- Leverage multi-factor authentication for all authentication services.
