#!/usr/bin/env python3
"""lab-archive server: static files from ~/lab-archive/site plus an OSM tile
proxy at /tiles/<z>/<x>/<y>.png with an on-disk cache.

Why a proxy: OSM's tile servers 403 some residential / bot-flagged client
paths but fully trust this VM's egress IP (verified: 200 for every UA,
referer, and a 40-tile burst). Routing tile requests through here means the
viewer's browser never talks to OSM directly; the VM makes cached, polite
requests (descriptive User-Agent, disk cache) that stay well inside OSM's
usage policy. Static files are served exactly as `python -m http.server` did.
"""
import http.server
import socketserver
import urllib.request
import urllib.error
import os
import sys
import time

SITE = os.environ.get("LAB_ARCHIVE_SITE", os.path.expanduser("~/lab-archive/site"))
CACHE = os.environ.get("LAB_ARCHIVE_CACHE", os.path.expanduser("~/lab-archive/.tilecache"))
UPSTREAM = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
UA = "MakiseLab-archive/1.0 (lab-archive tile proxy; contact makise@limebox.se)"
PORT = int(os.environ.get("LAB_ARCHIVE_PORT", "8080"))
CACHE_TTL = 7 * 86400   # reuse a cached tile for up to 7 days
MAX_ZOOM = 19


class LabArchiveHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        kwargs["directory"] = SITE
        super().__init__(*args, **kwargs)

    # ---- tile proxy ----
    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path.startswith("/tiles/"):
            self._serve_tile(path)
            return
        super().do_GET()

    def _serve_tile(self, path):
        parts = path[len("/tiles/"):].split("/")
        if len(parts) != 3:
            self.send_error(400, "bad tile path")
            return
        z, x, yfile = parts
        y = yfile[:-4] if yfile.endswith(".png") else yfile
        if not (z.isdigit() and x.isdigit() and y.isdigit()):
            self.send_error(400, "bad tile coords")
            return
        if not (0 <= int(z) <= MAX_ZOOM):
            self.send_error(400, "zoom out of range")
            return

        cdir = os.path.join(CACHE, z)
        cpath = os.path.join(cdir, f"{x}_{y}.png")
        fresh = os.path.exists(cpath) and (time.time() - os.path.getmtime(cpath) < CACHE_TTL)

        if fresh:
            with open(cpath, "rb") as f:
                self._send_tile(f.read(), "cache")
            return

        url = UPSTREAM.format(z=z, x=x, y=y)
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "image/png,*/*"})
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                data = r.read()
                ctype = r.headers.get("Content-Type", "image/png")
            os.makedirs(cdir, exist_ok=True)
            tmp = cpath + ".tmp"
            with open(tmp, "wb") as f:
                f.write(data)
            os.replace(tmp, cpath)
            self._send_tile(data, "upstream", ctype)
        except urllib.error.HTTPError as e:
            self.send_error(e.code, f"upstream {e.code}")
        except Exception as e:
            if os.path.exists(cpath):          # serve-stale beats a hard failure
                with open(cpath, "rb") as f:
                    self._send_tile(f.read(), "stale")
            else:
                self.send_error(502, f"tile fetch failed: {e}")

    def _send_tile(self, data, origin, ctype="image/png"):
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "public, max-age=3600")  # browser caches 1h
        self.send_header("X-Tile-Origin", origin)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        sys.stderr.write("[lab-archive] %s %s\n" % (self.address_string(), fmt % args))


class ThreadedServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    os.makedirs(CACHE, exist_ok=True)
    srv = ThreadedServer(("0.0.0.0", PORT), LabArchiveHandler)
    sys.stderr.write("[lab-archive] serving %s + OSM tile proxy on 0.0.0.0:%d (cache %s)\n"
                     % (SITE, PORT, CACHE))
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()