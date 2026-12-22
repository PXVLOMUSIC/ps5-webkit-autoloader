#!/usr/bin/env python3
"""Offline port check for the PS5 14.00 WebKit Autoloader.

Validates a staged dist tree (frontend/dist layout) without a PS5:
  - every CACHE entry exists on disk;
  - every FALLBACK entry resolves (both sides exist);
  - each cache-busted dynamic load of the probe has a self-fallback;
  - the entry page carries the AppCache manifest attribute;
  - the embedded payload is an ELF;
  - no external http(s) dependency in the cached page tree.

Usage: sim_port_1400.py <dist_dir>
Exit code 0 = all checks passed.
"""
import os
import re
import sys

DYNAMIC = (
    "src/main.js",
    "src/core.js",
    "src/firmware/offsets/14.00.js",
    "src/firmware/calibration/14.00.js",
    "src/firmware/impl.js",
    "src/webkit/arw.js",
    "src/native/boot.js",
    "src/native/rop.js",
    "src/native/call.js",
    "src/native/arena.js",
    "src/userland.js",
    "src/poc/payload.probe757.js",
    "src/poc/probe757_payload.elf",
)

failures = []
checks = 0


def check(ok, label):
    global checks
    checks += 1
    print(("PASS " if ok else "FAIL ") + label)
    if not ok:
        failures.append(label)


def main():
    if len(sys.argv) != 2:
        print("usage: sim_port_1400.py <dist_dir>")
        return 2
    dist = sys.argv[1]
    manifest_path = os.path.join(dist, "cache.appcache")
    if not os.path.isfile(manifest_path):
        print("no cache.appcache in " + dist)
        return 2
    text = open(manifest_path, encoding="utf-8").read()

    cache, fallback = [], []
    section = None
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line in ("CACHE:", "NETWORK:", "FALLBACK:"):
            section = line[:-1]
            continue
        if section == "CACHE":
            cache.append(line)
        elif section == "FALLBACK":
            parts = line.split()
            if len(parts) == 2:
                fallback.append(tuple(parts))

    cache_set = set(cache)
    for entry in cache:
        check(os.path.isfile(os.path.join(dist, entry.lstrip("/"))),
              "cache entry exists: " + entry)

    app_dirs = sorted({p.split("/src/")[0] for p in cache if "/src/" in p})
    check(len(app_dirs) == 1, "exactly one app dir: %r" % app_dirs)
    app_dir = app_dirs[0] if app_dirs else ""

    for entry, target in fallback:
        check(os.path.isfile(os.path.join(dist, target.lstrip("/"))),
              "fallback target exists: %s -> %s" % (entry, target))
    for rel in DYNAMIC:
        want = "%s/%s" % (app_dir, rel)
        check((want, want) in fallback, "self-fallback for " + want)

    index = os.path.join(dist, (app_dir + "/index.html").lstrip("/"))
    if os.path.isfile(index):
        head = open(index, encoding="utf-8", errors="replace").read(4096)
        check('manifest="/cache.appcache"' in head, "index.html has manifest attribute")
    else:
        check(False, "index.html exists")

    elf = os.path.join(dist, (app_dir + "/src/poc/probe757_payload.elf").lstrip("/"))
    if os.path.isfile(elf):
        magic = open(elf, "rb").read(4)
        check(magic == b"\x7fELF", "probe757_payload.elf is an ELF")
    else:
        check(False, "probe757_payload.elf exists")

    external = []
    app_root = os.path.join(dist, app_dir.lstrip("/"))
    for root, _dirs, names in os.walk(app_root):
        for name in names:
            if not name.endswith((".js", ".html")):
                continue
            path = os.path.join(root, name)
            body = open(path, encoding="utf-8", errors="replace").read()
            for url in re.findall(r"https?://[^\s'\"<>)]+", body):
                if url.startswith(("http://127.0.0.1", "http://localhost",
                                   "https://127.0.0.1", "https://localhost")):
                    continue
                external.append("%s: %s" % (os.path.relpath(path, dist), url))
    check(not external, "no external http(s) dependency (%d found)" % len(external))
    for item in external[:10]:
        print("     " + item)

    print("\n%d checks, %d failures" % (checks, len(failures)))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
