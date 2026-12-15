"""Prepare a reviewable static manifest from a dedicated local HTML export."""
import json
import os
import re
import stat
from pathlib import Path
from urllib.parse import urlsplit

from .core import (Head, MAX_FILE, MAX_PAGES, MAX_TOTAL, Snapshot, checked_url,
                   path_parts, require, safe_join, validate_manifest)

MAX_ENTRIES = 4096
MAX_DEPTH = 32


def _html_paths(root):
    """Bound traversal even when an export contains many non-HTML assets."""
    paths = []
    remaining = MAX_ENTRIES
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW

    def walk(fd, prefix, depth):
        nonlocal remaining
        with os.scandir(fd) as entries:
            for entry in entries:
                remaining -= 1
                require(remaining >= 0, "Snapshot exceeds directory entry limit")
                info = entry.stat(follow_symlinks=False)
                require(not stat.S_ISLNK(info.st_mode), "Snapshot contains a symlink")
                path = prefix + entry.name
                if stat.S_ISDIR(info.st_mode):
                    require(depth < MAX_DEPTH, "Snapshot exceeds directory depth limit")
                    path_parts(path)
                    child = os.open(entry.name, flags, dir_fd=fd)
                    try:
                        walk(child, path + "/", depth + 1)
                    finally:
                        os.close(child)
                else:
                    require(stat.S_ISREG(info.st_mode), "Unexpected special file in snapshot")
                    if entry.name.lower().endswith((".html", ".htm")):
                        path_parts(path)
                        require(path.endswith((".html", ".htm")), "Use lowercase HTML extensions")
                        require(len(paths) < MAX_PAGES, "Declare at most 100 pages")
                        paths.append(path)

    fd = os.open(root, flags)
    try:
        walk(fd, "", 0)
    finally:
        os.close(fd)
    require(paths, "No HTML pages found")
    return sorted(paths)


def _canonical(head, url, origin):
    hrefs = [link.get("href", "") for link in head.links
             if "canonical" in link.get("rel", "").lower().split()]
    if head.base_seen or len(hrefs) != 1 or not hrefs[0].strip():
        return url
    try:
        return checked_url(safe_join(url, hrefs[0]), origin)
    except ValueError:
        return url


def draft_manifest(root, origin):
    checked_url(origin)
    require(origin == "https://" + urlsplit(origin).hostname, "Origin must not have a path")
    path = Path(root).absolute()
    require(not any(p.is_symlink() for p in (*reversed(path.parents), path)), "Symlink in root path")
    snap = Snapshot(path)
    pages = []
    for name in _html_paths(snap.root):
        filename = name.rsplit("/", 1)[-1]
        suffix = name if filename not in ("index.htm", "index.html") else name[:-len(filename)]
        url = origin + "/" + suffix
        head = Head(snap.read(name).decode("utf-8-sig"))
        lang = head.lang.strip()
        if not re.fullmatch(r"[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*", lang):
            lang = "und"
        pages.append({"file": name, "url": url, "language": lang,
                      "canonical": _canonical(head, url, origin), "indexable": True,
                      "alternates": {}})
    manifest = validate_manifest({"origin": origin, "pages": pages, "sitemap": None})
    # Reserve space for the indented JSON the operator may save and audit.
    size = len(json.dumps(manifest, indent=2, ensure_ascii=True)) + 1
    require(size <= MAX_FILE and size + snap.total <= MAX_TOTAL, "Draft exceeds snapshot byte limit")
    return manifest
