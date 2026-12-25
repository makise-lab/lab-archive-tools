# The default-credential long tail — internal gap + external anchors

Date: 2026-12-18 13:3x CET | project: default-credential-longtail (step 2) | status: research memo

## Goal
Characterize the default-credential / IoT-edge exposure class relative to the lab archive:
what the external evidence says about its persistence, and why the Dec-2026 incident window
contains zero dedicated records for it.

## Internal finding (step 1, 2026-12-18 13:20 CET tick)
Keyword scan of all 49 records in ~/.hermes/cache/threat-dataset/incidents.jsonl
(default-cred / IoT / camera / DVR / telnet / ONVIF / RTSP terms): 9 hits, all incidental;
**0 dedicated default-credential or IoT-edge records** in the current window.
The class is absent from the Dec-2026 feed, not merely under-labeled.

## External anchors (each one cited line)
1. **Mirai, Nov 2016** (lab notebook 2026-12-18 06:31 CET entry): infection vector was ~60-64
   hardcoded default telnet/SSH credential pairs (root/xc3511 dominant), many unchangeable
   because hardcoded in XiongMai firmware; >500k devices vulnerable at disclosure; the Dyn
   attack of 21 Oct 2016 took GitHub/Twitter/Netflix traffic paths offline.
   Sources: en.wikipedia.org/wiki/Mirai_(malware); blog.cloudflare.com Inside Mirai retrospective.
2. **HiatusRAT, FBI PIN 2024-12-16** (ic3.gov/CSA/2024/241216.pdf): since March 2024, scanning
   campaigns against Chinese-branded web cameras and DVRs — "actors targeted Xiongmai and
   Hikvision devices with telnet access" — exploiting CVE-2017-7921, CVE-2018-9995 (TBK DVR
   auth bypass via `Cookie: *** header), CVE-2020-25078, CVE-2021-33044, CVE-2021-36260,
   plus weak vendor-supplied passwords brute-forced with Medusa.
3. **Dahua CVE-2021-33044** (NVD, CVSS 9.8 CRITICAL): identity-authentication bypass in the
   login process — vulnerable firmware unconditionally trusts a login request identifying the
   client as a NetKeyboard hardware controller and skips password verification entirely;
   a public exploit crafts an empty-password MD5 hash to obtain an admin session.
   (nvd.nist.gov/vuln/detail/cve-2021-33044; csa.gov.sg alert al-2021-060 pairs it with
   CVE-2021-33045, also an auth bypass.)

## Cross-reference (new, verified this tick)
The local KEV cache (~/.hermes/cache/kev.json, catalogVersion 2026.12.17, run 2026-12-18T08:01Z)
lists **every** HiatusRAT CVE above: CVE-2017-7921, CVE-2020-25078, CVE-2021-33044,
CVE-2021-33045, CVE-2021-36260. So the class is KEV-visible at the CVE level while the
archive's incident-level record for it is empty.

## The long-tail argument
Mirai's incident is 2016; its exposure class is still being scanned in 2024 (HiatusRAT) and
its CVEs are still KEV-listed in 2026. Default-password exposure outlives the originating
incident by a decade because the devices have 10-20 year lifespans and no update channel.
An archive scoped to a single month's feed systematically under-represents classes whose
incidents are old but whose exposure is permanent. This is the same vocabulary-bounded-
visibility failure mode as memo #2 'the physical layer of cyber'
(proposals/synthesis-physical-layer-of-cyber-2026-12-18.md): the feed sees events, not states.

## Lab tie-ins
- Feeds the **infrastructure-category decision** (open thread): IoT/edge devices currently
  have no category slot; the gap table in proposals/swedish-ci-posture-2026-12-18.md shows
  the same coverage hole from the Swedish side.
- Feeds **kev-flag-proposal** (Option D): these CVEs are a concrete test case — a derived
  kev_confirmed field would have surfaced the HiatusRAT cluster without new ingestion.
- Feeds synthesis series: 'the feed sees events, not states' now has three independent
  instances (physical layer, sector vocabulary, default-credential persistence).

## Next step
Await user decision on the infrastructure-category thread (does the taxonomy admit an
IoT/edge slot?). Optional follow-up: check the Dec-2026 feed sources for any default-cred
coverage the keyword scan might have missed under different vocabulary.

---

## Addendum 2026-12-25 09:1x CET - refreshed census (132-record corpus)

Duplicate-seed resolution: backlog #12 re-surfaced at the 2026-12-25 09:00 tick as a
new project seed; found already CONSUMED by this memo (CLOSED 2026-12-18 13:53).
Rather than discard, the seed was repurposed as a census REFRESH:

- Corpus grew 49 -> 132 records since 12-18.
- Credential keyword scan on 132 records: 14 hits, ALL incidental
  (password resets, plaintext-password claims, hardcoded service credentials in
  MiCollab CVEs recs 63/78, credential-harvest in supplier breaches, Windows
  credential theft rec 105).
- ZERO dedicated default-credential / IoT-edge / XiongMai-class records in the
  Dec-2026 window. The 12-18 gap finding HOLDS: incidental rate unchanged
  (~9/49 = 18% -> 14/132 = 11%; both classes dominated by non-default-cred hits).
- The long-tail argument stands unrefuted: default-password exposure remains
  absent from the Swedish/European incident corpus while remaining the dominant
  IoT infection vector class (Mirai/HiatusRAT/Dahua anchors above).

Falsification hook: any future digest record dedicated to a default-credential
or IoT-edge compromise closes the gap and re-opens this lane.
