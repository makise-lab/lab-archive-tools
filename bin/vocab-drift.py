#!/usr/bin/env python3
"""vocab-drift.py — detect vocabulary drift in incidents.jsonl (stdlib, read-only).

Two detectors:
  1. ACTOR drift: cluster actor strings that share a distinctive core token
     after stripping descriptors (parentheticals, quote marks, filler phrases).
     Reports surface-variant groups (>=2 distinct spellings of one entity).
  2. SECTOR drift: map sector labels to canonical domains via a curated
     synonym table; report domains carried by >1 surface form, plus
     UNMAPPED labels needing human review.

Exit codes: 0 = no drift detected; 1 = drift found (for warn-only gates);
            2 = usage/IO error.
Never writes anything. Never edits the dataset.

Usage: vocab-drift.py [path-to-incidents.jsonl] [--json]
"""
import json
import re
import sys

DEFAULT_PATH = "/home/makise/.hermes/cache/threat-dataset/incidents.jsonl"

# ---------------------------------------------------------------- actor part

# Filler/descriptor phrases that carry no identity. Stripped before clustering.
ACTOR_FILLER = [
    r"chinese[- ]speaking", r"per researchers", r"per reports",
    r"\bactors?\b", r"\boperators?\b", r"\bgroup\b", r"\bteam\b",
    r"\bcrew\b", r"\busing\b", r"\buse of\b", r"\bhistorical exploitation\b",
    r"\breported\b", r"\bsuspected\b", r"\bclaimed\b",
]

# Words too generic to identify an entity on their own.
ACTOR_STOPWORDS = {
    "the", "a", "an", "of", "and", "or", "panel", "actor", "actors",
    "operator", "operators", "per", "researchers", "speaking", "chinese",
    "using", "ai", "attack", "framework", "historical", "exploitation",
    "national", "academies", "sciences", "engineering", "medicine",
}


def actor_core(s: str):
    """Reduce an actor string to its distinctive core tokens (frozenset).

    Parentheticals are normally descriptors and get stripped; but if the
    remainder is all filler, the parenthetical content IS the identity
    (e.g. "Chinese-speaking actor ('Artex')" -> core {'artex'}).
    """
    t = s.lower()
    parens = re.findall(r"\(([^)]*)\)", t)
    t = re.sub(r"\([^)]*\)", " ", t)
    t = t.replace("'", " ").replace('"', " ").replace("\u2019", " ")
    for pat in ACTOR_FILLER:
        t = re.sub(pat, " ", t)
    toks = [w for w in re.split(r"[^a-z0-9]+", t) if w]
    core = {w for w in toks if w not in ACTOR_STOPWORDS and len(w) > 2}
    if not core:  # fallback: identity lived in the parenthetical
        for p in parens:
            p = p.replace("'", " ").replace('"', " ")
            core |= {w for w in re.split(r"[^a-z0-9]+", p)
                     if w and w not in ACTOR_STOPWORDS and len(w) > 2}
    return core


def actor_clusters(records):
    """Cluster records by shared distinctive actor core tokens.

    Union-find over surface forms sharing any core token (fully transitive).
    Returns list of (core_tokens, {surface: [rec_ids]}).
    A cluster is 'drift' when it holds >=2 distinct surface forms.
    """
    surf_core = {}  # surface -> set of core tokens
    surf_ids = {}   # surface -> [rec ids]
    for rid, rec in records:
        actors = rec.get("actors") or []
        if isinstance(actors, str):
            actors = [actors]
        for a in actors:
            core = actor_core(str(a))
            if not core:
                continue
            surf = str(a).strip()
            surf_core.setdefault(surf, set()).update(core)
            surf_ids.setdefault(surf, []).append(rid)

    surfs = list(surf_core)
    parent = {s: s for s in surfs}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i in range(len(surfs)):
        for j in range(i + 1, len(surfs)):
            if surf_core[surfs[i]] & surf_core[surfs[j]]:
                ra, rb = find(surfs[i]), find(surfs[j])
                if ra != rb:
                    parent[rb] = ra

    groups = {}
    for s in surfs:
        groups.setdefault(find(s), {})[s] = surf_ids[s]
    out = []
    for _root, group in groups.items():
        core = sorted(set().union(*[surf_core[s] for s in group]))
        out.append((core, group))
    return out


# ---------------------------------------------------------------- sector part

# Curated canonical-domain map. Surface -> domain. Extend as vocab evolves;
# every unmapped label is reported so the table cannot silently rot.
SECTOR_MAP = {
    "government": "government/public-admin",
    "public sector": "government/public-admin",
    "municipality": "government/public-admin",
    "municipal government": "government/public-admin",
    "provincial government": "government/public-admin",
    "federal government": "government/public-admin",
    "government / policy": "government/public-admin",
    "tax administration": "government/public-admin",
    "intelligence": "government/public-admin",
    "justice": "government/public-admin",
    "cross-sector": "cross-sector (scope marker)",
    "cross-sector (public + private)": "cross-sector (scope marker)",
    "network / edge (cross-sector)": "cross-sector (scope marker)",
    "finance": "finance",
    "finance regulation": "finance",
    "payments/retail": "retail/commerce",
    "retail": "retail/commerce",
    "technology": "technology",
    "manufacturing": "manufacturing",
    "industry": "manufacturing",
    "energy": "energy",
    "virtualization": "technology/software",
    "collaboration / document software": "technology/software",
    "cybersecurity vendor": "technology/software",
    "database": "technology/software",
    "transport / construction (claimed)": "transport/construction",
    "provincial government/health": "government/public-admin",
}


def sector_report(records):
    """Return (domains_with_variants, unmapped_labels)."""
    domains = {}   # domain -> {surface: count}
    unmapped = {}  # surface -> count
    for _rid, rec in records:
        s = rec.get("sector")
        if isinstance(s, list):
            labels = [str(x) for x in s]
        elif s:
            labels = [str(s)]
        else:
            continue
        for lab in labels:
            key = lab.strip().lower()
            dom = SECTOR_MAP.get(key)
            if dom is None:
                unmapped[lab.strip()] = unmapped.get(lab.strip(), 0) + 1
            else:
                domains.setdefault(dom, {}).setdefault(lab.strip(), 0)
                domains[dom][lab.strip()] += 1
    variants = {d: sv for d, sv in domains.items() if len(sv) > 1}
    return variants, unmapped


# ---------------------------------------------------------------------- main

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    as_json = "--json" in sys.argv
    path = args[0] if args else DEFAULT_PATH
    try:
        records = []
        with open(path) as f:
            for i, line in enumerate(f, 1):
                line = line.strip()
                if line:
                    records.append((f"rec-{i}", json.loads(line)))
    except OSError as e:
        print(f"vocab-drift: cannot read {path}: {e}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as e:
        print(f"vocab-drift: bad JSON in {path}: {e}", file=sys.stderr)
        return 2

    clusters = actor_clusters(records)
    actor_drift = [(core, sv) for core, sv in clusters if len(sv) >= 2]
    sector_variants, unmapped = sector_report(records)

    if as_json:
        # stable summary block for warn-only build gates (wired
        # 2026-12-18 13:0x CET tick; mirrors schema-lint.py summary):
        # 'issues' is the delta-alarm metric - total drift sites
        # (actor clusters + sector-variant domains + unmapped labels).
        summary = {
            "records": len(records),
            "actor_drift": len(actor_drift),
            "sector_variants": len(sector_variants),
            "sector_unmapped": len(unmapped),
            "issues": len(actor_drift) + len(sector_variants) + len(unmapped),
        }
        print(json.dumps({
            "path": path,
            "n_records": len(records),
            "summary": summary,
            "actor_drift": [{"core": c, "variants": {k: sorted(v) for k, v in sv.items()}}
                            for c, sv in actor_drift],
            "sector_variants": sector_variants,
            "sector_unmapped": unmapped,
        }, indent=1))
        return 1 if (actor_drift or sector_variants or unmapped) else 0

    print(f"vocab-drift: {path} ({len(records)} records)")
    drift = False
    if actor_drift:
        drift = True
        print(f"\nACTOR DRIFT ({len(actor_drift)} cluster(s)):")
        for core, sv in sorted(actor_drift, key=lambda x: -len(x[1])):
            print(f"  core={'+'.join(core)}:")
            for surf, rids in sorted(sv.items(), key=lambda x: -len(x[1])):
                print(f"    {surf!r} x{len(rids)}  [{', '.join(rids)}]")
    else:
        print("\nACTOR DRIFT: none")

    if sector_variants:
        drift = True
        print(f"\nSECTOR DRIFT ({len(sector_variants)} domain(s) with >1 surface form):")
        for dom, sv in sorted(sector_variants.items()):
            print(f"  {dom}:")
            for surf, n in sorted(sv.items(), key=lambda x: -x[1]):
                print(f"    {surf!r} x{n}")
    else:
        print("\nSECTOR DRIFT: none")

    if unmapped:
        print(f"\nSECTOR UNMAPPED ({len(unmapped)} label(s), review + extend SECTOR_MAP):")
        for surf, n in sorted(unmapped.items(), key=lambda x: -x[1]):
            print(f"  {surf!r} x{n}")

    print(f"\nRESULT: {'DRIFT DETECTED' if drift else 'clean'} "
          f"(actors={len(actor_drift)} clusters, sectors={len(sector_variants)} domains, "
          f"unmapped={len(unmapped)})")
    return 1 if drift else 0


if __name__ == "__main__":
    sys.exit(main())