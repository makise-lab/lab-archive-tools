# site-link-audit — internal link/asset audit for the generated site

2026-12-24 ~04:2x CET tick (menu-e, one-tick).

## Goal
The 03:32 link-rot-audit covered EXTERNAL URLs in memos. The site itself
(133 generated HTML files) had never been audited for internal rot: broken
relative href/src targets and dangling fragment anchors.

## Instrument
`bin/site-link-check.py` (stdlib only):
- scans every .html under ~/lab-archive/site
- skips external schemes (http/https/mailto/javascript/data/tel/ftp)
- resolves relative + root-relative targets against disk
- verifies #fragment targets against id=/name= in the target file
- archived snapshots (`data/snapshots*`) keep original-host root-relative
  URLs — classified as snapshot artifacts, not broken
- optional argv[1] site dir for fixture testing
- exit 0 = clean, 1 = findings

## Fixture verification (synthetic site, /tmp/slc-test)
5/5 expected detections fired: missing file (same-dir + ../), bad anchor
(same-file + cross-file), root-relative missing. Skip classes verified:
external, self-fragment, valid anchors (id= and legacy name=), archived
root-relative. 4/4 skip classes passed.

## Live result
133 html files, 931 relative link/asset refs, 0 broken, rc0.
"0 fragment refs verified" is CORRECT, not a regex miss — the generator
emits zero fragment links (grep over all site HTML: 0 hits).

## Build integration
Wired into build-archive.py after the notebook-lint-selftest block
(delta-alarm family pattern): BROKEN lines -> `site-link-check: WARN ...`,
clean -> `site-link-check: ok <summary>`; never fails the build.
Verified live: build rc0 with gate line
`site-link-check: ok 133 html files, 931 relative link/asset refs checked, 0 fragment refs verified, 0 broken`.

## Status
SHIPPED + CLOSED. First internal-rot class covered; external rot remains
check-source-links.py + link-rot-audit territory.