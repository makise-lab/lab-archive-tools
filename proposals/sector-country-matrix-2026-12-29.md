# Memo #43 — sector-country-matrix: the SE-concentration headline is bucketing-sensitive; the robust claim is domestic-axis concentration, not economic-axis concentration

Date: 2026-12-29. Project: sector-country-matrix (menu-a), FINAL. Step-1 matrix: state/sector-country-matrix-step1.json. Step-2 adjudication: state/sector-country-matrix-step2.json.

## 1. Goal and definition of done

Goal: build the sector x country matrix the sector-vocabulary-decision thread's 'By sector' chart question needs, adjudicate the SE cluster's labels, and cross-check the result against memo#40's NRSB crosstab so the two instruments either agree or one is corrected. DoD: memo live with adjudicated findings + >=1 pinned hook + series-index addendum + mirror verified + notebook logged. MET this step.

## 2. Findings

- **F1 — the SE population is definition-dependent (50-52).** The countries field yields 50 SE-linked records at n=166. Two more records carry Swedish relevance only in text with an EMPTY countries field: idx 66 (Cisco ASA CVE-2026-131524, cert.se source + CERT-SE weekly brief) and idx 67 (NemesIIS wave, CERT-SE assessment in summary). Union = 52; memo#40's keyword classifier counted 51 — inside the range, delta immaterial to its conclusions. idx 66 is a fresh sector-countries-schema-drift instance (Swedish source, countries=[]): the countries field undercounts SE relevance even inside the window.
- **F2 — the step-1 headline is BUCKETING-SENSITIVE on the jurisdiction-compound class (the load-bearing finding).** Step-1 reported 'SE concentration is axis-dependent: economic 49.1% vs gov-jurisdiction 26.8%'. That split inherits the 12-22 census heuristic, which buckets 'public sector'/'municipal' labels to the ECONOMIC axis (its own table lists public sector x5 under economic-sector examples) while flagging in a caveat that 'the exact split may move a few instances between axes 1 and 4'. Re-bucketing the jurisdiction compounds (public sector, municipal*, government*, education, law enforcement, justice, regulator, police, public/finance infrastructure — 15 distinct SE labels, 34 instances) to the gov axis FLIPS the SE majority: gov 46% vs economic 34% (strict-census bucketing gives economic 55 instances vs gov 4). The 12-22 census's own borderline class is not 'a few instances' in the SE cluster — it is ~half of SE label instances. The robust claim is therefore: SE presence concentrates in DOMESTIC axes (economic-sector OR jurisdiction labels: 80% of SE instances under either bucketing), while the tech-product axis stays low (16%) and cross-sector low (4%). 'Economic-axis concentration' specifically is an artifact of one defensible-but-arbitrary regex boundary.
- **F3 — memo#40 cross-check: the two instruments AGREE.** memo#40's 3 NO-MATCH records (Atlas Copco idx10, CERT-SE holiday advisory idx96, Osby idx111) are all present in the step-2 SE set; the Atlas Copco family is 4 records (idx 0/10/36 + the advisory-class idx96), with idx 0/36 matching via title keywords — consistent with memo#40 F1's adjudication (drift artifacts + advisory-not-event). Population agreement within +-1 record; neither memo's conclusions are overturned by the other's instrument.

## 3. Lab ties

- T1: F2 is the sector-axis-census (12-22) borderline-class caveat cashed out at n=166 — the caveat said the split 'may move a few instances'; in the SE cluster it moves the headline. The census's regex-first-match convention is now documented as headline-bearing, not just instance-bearing.
- T2: F1 feeds the sector-countries-schema-drift thread (A/B/C decision): idx 66 is new evidence that the countries field loses SE relevance entirely (empty field), strengthening the case that country linkage needs a text-mention fallback or a prompt-side fix.
- T3: F3 closes the loop opened by memo#40: the lab's SE event classes map onto NRSB categories (memo#40) AND concentrate on domestic axes (this memo) — two independent instruments, same object.

## 4. Falsification hooks

- **H43-1 (bucketing-dependence of the SE-concentration claim):** any future use of the claim 'SE incidents concentrate in the economic axis' must state its bucketing rule. If the sector-vocabulary decision is executed (field split into sector / tech_layer / jurisdiction per the 12-22 census options) and the matrix is re-derived on the SPLIT fields, convergence of SE shares across the former axes (no axis >40% SE) falsifies the axis-dependence headline as a conflation artifact and confirms F2's reading; persistence of a >45% SE share on one axis after the split confirms the headline was real. Pinned 2026-12-29; event-driven at the sector-vocabulary decision, indefinite window.

## 5. Honesty notes

- F2's broad-gov re-bucketing is my adjudication layer, not the 12-22 census regex verbatim; the census regex details (e.g. handling of 'education', 'public/finance infrastructure') were re-derived from its documented examples, so the 46%/34% split carries +-few-instance uncertainty — the FLIP direction does not (strict-census gov=4 vs broad-gov gov=34 is a 30-instance swing on the same records).
- The matrix counts records per axis with multi-label records hitting multiple axes (record-level, not label-level); label-level SE instance counts are given in F2 for both bucketings.
- n=166 is one month of a window-scoped corpus (memo#40 F4 applies): all findings are Dec-2026-window claims.