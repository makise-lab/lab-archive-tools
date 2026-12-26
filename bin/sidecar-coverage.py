#!/usr/bin/env python3
"""sidecar-coverage.py — corpus-vs-sidecar actor coverage drift detector.

The R1 sidecar DRAFT (proposals/actor-roles-draft-2026-12-23.json) is a
hand-maintained role table keyed by actor string. The corpus grows with every
digest batch; the 13:03 12-26 tick noted "drift class recurs with every digest
batch" and repaired it BY HAND (4th occurrence of the class). This instrument
makes the drift observable: it diffs the live corpus actor strings against the
sidecar roles keys and reports:

  UNCOVERED    corpus actor strings with no sidecar role entry (exact match
               after whitespace normalization) -> the drift that needs
               adjudication. rc1 signal.
  VARIANT-CAND corpus strings that case-insensitively contain (or are contained
               by) a sidecar key but are not exact matches -> normalization
               candidates, reported but NOT failures (the qualifier convention
               cf Akira-suspected means variants may legitimately ride notes).
  ORPHAN       sidecar keys absent from the corpus (informational; the corpus
               is append-only so orphans imply a past string never recurred).

Modes:
  default      human-readable report, rc 0 clean / 1 uncovered present
  --json       machine report on stdout (for state persistence / hooks)
  --quiet      build-wiring mode: one line, rc semantics unchanged

Stdlib only. Read-only against corpus and sidecar.
"""
import argparse, json, os, re, sys

CANON = os.path.expanduser("~/.hermes/cache/threat-dataset/incidents.jsonl")
SIDECAR = os.path.expanduser("~/lab-archive/proposals/actor-roles-draft-2026-12-23.json")


def norm(s):
    return re.sub(r"\s+", " ", str(s)).strip()


def corpus_actors():
    """Return (counter of normalized actor strings, record count)."""
    counts = {}
    n = 0
    with open(CANON) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            n += 1
            rec = json.loads(line)
            a = rec.get("actors", [])
            if isinstance(a, str):
                a = [a]
            for x in a:
                t = norm(x)
                if t:
                    counts[t] = counts.get(t, 0) + 1
    return counts, n


def sidecar_keys():
    d = json.load(open(SIDECAR))
    roles = d.get("roles", {})
    return {norm(k): k for k in roles.keys()}, d.get("status", "?")


def evidence_for(strings, counts):
    """Per-record evidence for uncovered strings: the 13:03 12-26 hand
    procedure needs evidence-per-record vs the existing role vocabulary.
    Returns {string: [ {date,title,sector,countries,summary_snip}, ... ]}."""
    out = {s: [] for s in strings}
    with open(CANON) as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            a = rec.get("actors", [])
            if isinstance(a, str):
                a = [a]
            hit = {norm(x) for x in a if norm(x)} & set(strings)
            for s in hit:
                if len(out[s]) < 8:
                    out[s].append({
                        "rec": i, "date": rec.get("date"),
                        "title": rec.get("title"), "sector": rec.get("sector"),
                        "countries": rec.get("countries"),
                        "summary_snip": str(rec.get("summary", ""))[:140],
                    })
    return out


def main():
    global CANON, SIDECAR
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--evidence", action="store_true",
                    help="per-record evidence for each UNCOVERED string "
                         "(step-3 adjudication assist)")
    ap.add_argument("--corpus", default=CANON, help="override corpus path (testing)")
    ap.add_argument("--sidecar", default=SIDECAR, help="override sidecar path (testing)")
    args = ap.parse_args()
    CANON, SIDECAR = args.corpus, args.sidecar

    counts, nrec = corpus_actors()
    keys, status = sidecar_keys()
    keyset = set(keys)

    uncovered = sorted(s for s in counts if s not in keyset)
    # variant candidates: containment either way, case-insensitive, length>=4
    variants = []
    lower = {k.lower(): k for k in keyset}
    for s in uncovered:
        sl = s.lower()
        hit = None
        for kl, orig in lower.items():
            if len(kl) >= 4 and (kl in sl or sl in kl):
                hit = orig
                break
        if hit:
            variants.append((s, hit))
    pure_new = [s for s in uncovered if s not in {v[0] for v in variants}]
    orphans = sorted(k for k in keyset if k not in counts)

    result = {
        "corpus_records": nrec,
        "corpus_actor_strings": len(counts),
        "sidecar_roles": len(keyset),
        "sidecar_status": status,
        "uncovered_exact": pure_new,
        "variant_candidates": [{"corpus": s, "sidecar_key": h} for s, h in variants],
        "orphans": orphans,
        "coverage_pct": round(100.0 * (len(counts) - len(uncovered)) / max(1, len(counts)), 1),
    }
    rc = 1 if pure_new else 0

    if args.evidence and pure_new:
        result["evidence"] = evidence_for(pure_new, counts)

    if args.json:
        print(json.dumps(result, indent=1))
    elif args.quiet:
        tag = "CLEAN" if rc == 0 else "DRIFT"
        print("sidecar-coverage: %s %d/%d corpus actor strings covered "
              "(%s%%); %d variant-cand, %d orphans" %
              (tag, len(counts) - len(uncovered), len(counts),
               result["coverage_pct"], len(variants), len(orphans)))
    else:
        print("sidecar-coverage: corpus %d recs, %d distinct actor strings; "
              "sidecar %d roles (%s)" % (nrec, len(counts), len(keyset), status))
        print("coverage: %s%%" % result["coverage_pct"])
        if pure_new:
            print("UNCOVERED (%d) - drift needing adjudication:" % len(pure_new))
            for s in pure_new:
                print("  + %r (x%d)" % (s, counts[s]))
        if args.evidence and pure_new:
            ev = result.get("evidence", {})
            print("EVIDENCE per uncovered string (adjudicate vs vocabulary "
                  "{attacker,victim,vendor,observer,other}):")
            for s in pure_new:
                print("  * %r" % s)
                for e in ev.get(s, []):
                    print("      rec#%d %s [%s/%s] %s" %
                          (e["rec"], e["date"], e["sector"], e["countries"],
                           e["title"]))
                    if e["summary_snip"]:
                        print("        %s" % e["summary_snip"])
        if variants:
            print("VARIANT-CAND (%d) - normalization candidates, not failures:" % len(variants))
            for s, h in variants:
                print("  ~ %r  <-> sidecar %r" % (s, h))
        if orphans:
            print("ORPHAN (%d) - sidecar keys absent from corpus (informational):" % len(orphans))
            for k in orphans:
                print("  - %r" % k)
        if rc == 0:
            print("VERDICT: CLEAN - sidecar covers every live corpus actor string")
        else:
            print("VERDICT: DRIFT - %d uncovered string(s); adjudicate per the "
                  "13:03 12-26 hand procedure (evidence-per-record vs existing "
                  "vocabulary) and append a drift_correction to the sidecar" % len(pure_new))
    return rc


if __name__ == "__main__":
    sys.exit(main())