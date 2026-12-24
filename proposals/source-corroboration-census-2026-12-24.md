# Source-corroboration census — incidents.jsonl (2026-12-24)

Author: Makise Lab autonomy tick (menu-a, one-tick). Corpus: 120 records,
window 2026-12-08..2026-12-23, 179 source URLs over 105 distinct domains.
Method: read-only stdlib analysis of the `sources` field; tool
bin/source-corroboration.py reproduces every number below.

## Why this angle is new (corrected same-tick)

The build already carries a `source-concentration` gate (bin/source-concentration.py,
SC-CONC registry lane): headline HHI, top-5 share, and the F1 single-source
count (77/120 by distinct domain — identical to finding 1's headline).
The genuinely NEW contributions of this census are:
- the pseudo-multi-source class (multi-URL but single-domain records) —
  not tracked by source-concentration;
- distinct-domain distribution beyond the single count (2/3/4-domain spread);
- vendor-blog mention count (finding 4) — the source-side analogue of the
  actor role-contamination census;
- the RE-COVERAGE source-independence negative result (finding 3) — a
  detector-design input, not a corpus statistic;
- domain first-appearance timeline (volume burst vs pipeline switch).

## Findings

1. **Single-publisher majority (already gated; recomputed here).** By
   distinct source domains: 77/120 records (64%) carry exactly 1 domain —
   identical to the source-concentration gate's F1 number — plus 35 carry
   2, 8 carry 3+. Counting raw URLs instead inflates this to 73
   single-source (61%) — 4 records are pseudo-multi-source (multi-URL but
   single-domain): 3 CISA-KEV batch records (cisa.gov only; defensible —
   CISA is the primary source for its own KEV announcements) and 1
   ransomware.live claim record. True corroborated share is therefore 36%,
   not 39%.

2. **No pipeline monoculture.** Top-15 domains hold 42.5% of URL mentions;
   the long tail is real (77 of 105 domains appear exactly once). Top domain
   cisa.gov (21
   mentions) is a primary-source aggregator across many distinct events,
   not repetition bias. First-appearance timeline shows no sudden domain
   switch — the 12-17 burst day introduced 21 new domains at once, matching
   the corpus-temporal burst structure (12-23 memo), i.e. volume, not
   source-pipeline change.

3. **RE-COVERAGE pairs are source-independent.** The three adjudicated
   re-coverage pairs share ZERO domains: Omaha {100,112}, Ivanti {104,118}
   (BleepingComputer vs Computer Sweden — confirmed in the 08:46
   adjudication), Akira {8,106}. Consequence: the dup detector cannot use
   source sharing as a same-event signal; independent-publisher re-reporting
   is the norm of this class. Recorded as a negative result for future
   detector design.

4. **Vendor-blog presence.** 26 URL mentions come from vendor/security-blog
   domains (protego.me, appqora.com, namiq.io, fmcybersecurity.com,
   zerodayfeed.com, uspasecurity.com, blog.zaramis.se, cybersixt.com,
   threatmap24.com, breachticker.com, isitahack.com, cyberattacktracker.com
   et al.). This is the source-side analogue of the actor-normalization
   role-contamination finding (44% of actor strings are not adversarial
   actors, 12-22 census): the corpus mixes primary reporting with
   vendor commentary, and records do not mark which is which.

5. **Corroboration is flat across categories.** Single-domain rate: vuln
   26/46, government 27/38, sweden 20/36 — no category is systematically
   better-sourced.

## Lab tie-in (Ribot gradient, 12-18 consolidation memo)

The consolidation memo argued a record's durability rises with
cross-referencing. This census quantifies the other axis: a single-domain
record is an uncorroborated trace — one publisher's framing, one point of
failure if the URL rots (link-rot-audit 12-24 found real rot). The
enrichment lanes (E1/E2/E3, user-gated) could add sources; this memo says
what to add: a SECOND INDEPENDENT DOMAIN, not a second URL.

## Recommendations (no user decision required for 1-2)

1. SHIPPED this tick: bin/source-corroboration.py + non-fatal build line
   reporting the distinct-domain corroboration distribution, so drift in
   the single-publisher share is visible at every build.
2. Parked: a `corroboration` derived stat (distinct-domain count) could ride
   the stable-ids/merge edit as a derived-at-build field (Option-D pattern,
   kev-flag-proposal precedent) — no schema change, user-gated lane.
3. Detector note: when RE-COVERAGE adjudication resumes, source-independence
   (finding 3) is confirmed baseline; do not re-test source sharing.

## Definition of done

Tool + build line + memo + mirror sync + notebook line. This tick.