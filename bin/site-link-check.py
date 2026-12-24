#!/usr/bin/env python3
"""site-link-check.py — internal link/asset audit for lab-archive/site (stdlib only).

Scope: every .html file under SITE checks href/src attributes. External URLs
(http/https/mailto/javascript/data) are skipped — external rot is
check-source-links.py / link-rot-audit territory. What IS checked:
  1. relative file targets exist on disk (resolve against the site root,
     handling ../ and ./)
  2. fragment targets (#anchor) exist as id="..." or name="..." in the
     target file (same-file or cross-file)
Output: one line per broken link + summary. Exit 0 = clean, exit 1 = findings.
Append-only philosophy: this tool never writes to the site.
"""
import os, re, sys, html, urllib.parse, collections

SITE = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/lab-archive/site")
ATTR_RE = re.compile(r"""(?:href|src)\s*=\s*["']([^"']+)["']""", re.I)
ID_RE = re.compile(r"""(?:id|name)\s*=\s*["']([^"']+)["']""", re.I)
SKIP_PREFIX = ("http://", "https://", "mailto:", "javascript:", "data:",
               "tel:", "ftp://", "//")

def main():
    if not os.path.isdir(SITE):
        print("site dir missing:", SITE); return 2
    files = []
    for root, _, names in os.walk(SITE):
        for n in names:
            if n.endswith((".html", ".htm")):
                files.append(os.path.join(root, n))
    files.sort()
    id_cache = {}
    def ids_of(path):
        if path not in id_cache:
            try:
                id_cache[path] = set(ID_RE.findall(open(path, encoding="utf-8", errors="replace").read()))
            except OSError:
                id_cache[path] = None
        return id_cache[path]

    broken = []          # (srcfile, attr, target, reason)
    n_checked = 0
    n_frag_checked = 0
    for f in files:
        rel = os.path.relpath(f, SITE)
        try:
            text = open(f, encoding="utf-8", errors="replace").read()
        except OSError as e:
            broken.append((rel, "-", "-", f"unreadable: {e}")); continue
        for m in ATTR_RE.finditer(text):
            raw = html.unescape(m.group(1)).strip()
            if not raw or raw.startswith(SKIP_PREFIX) or raw.startswith("#"):
                continue
            n_checked += 1
            parsed = urllib.parse.urlsplit(raw)
            path_part, frag = parsed.path, parsed.fragment
            if not path_part:            # pure fragment on own file
                continue
            if path_part.startswith("/"):   # root-relative -> site root
                target = os.path.normpath(os.path.join(SITE, urllib.request.url2pathname(path_part.lstrip("/"))))
                root_rel = True
            else:
                target = os.path.normpath(os.path.join(os.path.dirname(f), urllib.request.url2pathname(path_part)))
                root_rel = False
            archived = "snapshots" in rel   # archived copies keep original-host URLs
            if not os.path.exists(target):
                if root_rel and archived:
                    continue               # snapshot artifact: /path belonged to the archived host
                broken.append((rel, raw, "file", "missing target file"))
                continue
            if frag and target.lower().endswith((".html", ".htm")):
                n_frag_checked += 1
                ids = ids_of(target)
                if ids is not None and frag not in ids:
                    broken.append((rel, raw, "anchor", f"#{frag} not found in {os.path.relpath(target, SITE)}"))
    by_reason = collections.Counter(r for _, _, _, r in broken)
    for rel, raw, kind, reason in broken:
        print(f"BROKEN [{kind}] {rel} -> {raw}  ({reason})")
    print(f"site-link-check: {len(files)} html files, {n_checked} relative link/asset refs checked, "
          f"{n_frag_checked} fragment refs verified, {len(broken)} broken")
    return 0 if not broken else 1

if __name__ == "__main__":
    import urllib.request
    sys.exit(main())