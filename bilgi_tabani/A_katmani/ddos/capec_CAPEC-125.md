# CAPEC-125 Flooding

Kaynak: MITRE CAPEC (STIX 2.1, sürüm 3.9) · https://capec.mitre.org/data/definitions/125.html
Lisans: CAPEC Terms of Use (atıfla çoğaltma serbest). © The MITRE Corporation.
Soyutlama: Meta · Olasılık: High · Şiddet: Medium

## Tanım

An adversary consumes the resources of a target by rapidly engaging in a large number of interactions with the target. This type of attack generally exposes a weakness in rate limiting or flow. When successful this attack prevents legitimate users from accessing the service and can cause the target to crash. This attack differs from resource depletion through leaks or allocations in that the latter attacks do not rely on the volume of requests made to the target but instead focus on manipulation of the target's operations. The key factor in a flooding attack is the number of requests the adversary can make in a given period of time. The greater this number, the more likely an attack is to succeed against a given target.

## Önkoşullar
- Any target that services requests is vulnerable to this attack on some level of scale.

## Sonuçlar
- Availability: Unreliable Execution (A successful flooding attack compromises the availability of the target system's service by exhausting its available resources.), Resource Consumption (A successful flooding attack compromises the availability of the target system's service by exhausting its available resources.)

## Önlemler (CAPEC mitigations)
- Ensure that protocols have specific limits of scale configured.
- Specify expectations for capabilities and dictate which behaviors are acceptable when resource allocation reaches limits.
- Uniformly throttle all requests in order to make it more difficult to consume resources more quickly than they can again be freed.
