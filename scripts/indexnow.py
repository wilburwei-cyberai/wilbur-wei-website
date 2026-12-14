#!/usr/bin/env python3
"""Map this site's changed files to IndexNow URLs.

The site is static HTML published from the repository root. Public pages use
directory indexes:

  index.html              -> https://wilburwei.com/
  foo/index.html          -> https://wilburwei.com/foo/
  en/guides/x/index.html  -> https://wilburwei.com/en/guides/x/

Other public HTML files keep their path (404.html -> https://wilburwei.com/404.html).
Assets, workflows, source files, and markdown are not pages.

This script never contacts the network. The workflow posts the payload.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

HOST = "wilburwei.com"
ORIGIN = f"https://{HOST}"
KEY = "df33d01a5c3806da7471650b8975607b"
KEY_LOCATION = f"{ORIGIN}/{KEY}.txt"
MAX_URLS = 10000

# Source and asset trees are not canonical pages, even if a file ends in .html.
IGNORED_PREFIXES = (
    ".github/",
    "assets/",
    "content/",
    "node_modules/",
    "scripts/",
)

ROOT = Path(__file__).resolve().parents[1]


def host_ok(url: str) -> bool:
    """True only for https URLs whose host is exactly wilburwei.com."""
    if not url or any(ord(char) < 32 or char in " \t" for char in url):
        return False
    parsed = urlsplit(url)
    if parsed.scheme != "https":
        return False
    if parsed.hostname != HOST:
        return False
    if parsed.port is not None:
        return False
    if parsed.username is not None or parsed.password is not None:
        return False
    return True


def unquote_git_path(path: str) -> str:
    """Undo git's C-style quoting of unusual paths. Plain paths pass through."""
    path = path.strip()
    if len(path) < 2 or path[0] != '"' or path[-1] != '"':
        return path
    inner = path[1:-1]
    out = bytearray()
    index = 0
    while index < len(inner):
        char = inner[index]
        if char != "\\" or index + 1 >= len(inner):
            out.append(ord(char))
            index += 1
            continue
        escaped = inner[index + 1]
        if escaped == "n":
            out.append(10)
            index += 2
        elif escaped == "t":
            out.append(9)
            index += 2
        elif escaped == "\\":
            out.append(0x5C)
            index += 2
        elif escaped == '"':
            out.append(0x22)
            index += 2
        elif escaped in "01234567":
            octal = escaped
            index += 2
            for _ in range(2):
                if index < len(inner) and inner[index] in "01234567":
                    octal += inner[index]
                    index += 1
                else:
                    break
            out.append(int(octal, 8))
        else:
            out.append(ord(escaped))
            index += 2
    return out.decode("utf-8")


def canonical_url(path: str) -> str | None:
    """Return the public URL for a repository path, or None if it is not a page."""
    path = unquote_git_path(path).replace("\\", "/").strip()
    if path.startswith("./"):
        path = path[2:]
    path = path.lstrip("/")
    if not path.endswith(".html"):
        return None
    parts = path.split("/")
    if any(part in ("", ".", "..") or part.startswith(".") for part in parts):
        return None
    if path.startswith(IGNORED_PREFIXES):
        return None
    if path == "index.html":
        url = f"{ORIGIN}/"
    elif path.endswith("/index.html"):
        url = f"{ORIGIN}/{path[: -len('index.html')]}"
    else:
        url = f"{ORIGIN}/{path}"
    if not host_ok(url):
        return None
    return url


def parse_diff(text: str) -> list[tuple[str, str]]:
    """Parse a diff list.

    Each line is either a plain path (treated as a modification) or
    `git diff --name-status` output: STATUS<TAB>PATH. Rename and copy
    lines (`R100<TAB>old<TAB>new`) become a deletion plus an addition.
    """
    rows: list[tuple[str, str]] = []
    for raw in text.splitlines():
        if not raw.strip():
            continue
        fields = raw.rstrip("\r\n").split("\t")
        if len(fields) == 1:
            rows.append(("M", unquote_git_path(fields[0].strip())))
            continue
        status = fields[0].strip()
        if not status:
            continue
        code = status[0].upper()
        if code in {"R", "C"} and len(fields) >= 3:
            rows.append(("D", unquote_git_path(fields[1].strip())))
            rows.append(("A", unquote_git_path(fields[-1].strip())))
            continue
        rows.append((code, unquote_git_path(fields[1].strip())))
    return rows


def parse_sitemap(path: Path) -> list[tuple[str, str]]:
    try:
        root = ET.fromstring(path.read_bytes())
    except ET.ParseError as exc:
        raise ValueError(f"could not parse sitemap {path}: {exc}") from exc
    rows: list[tuple[str, str]] = []
    for node in root.findall("{*}url"):
        loc_el = node.find("{*}loc")
        if loc_el is None or not (loc_el.text or "").strip():
            continue
        lastmod_el = node.find("{*}lastmod")
        lastmod = (lastmod_el.text or "").strip() if lastmod_el is not None else ""
        rows.append((loc_el.text.strip(), lastmod))
    return rows


def dedupe(urls: list[str]) -> list[str]:
    seen: set[str] = set()
    unique: list[str] = []
    for url in urls:
        if url in seen:
            continue
        seen.add(url)
        unique.append(url)
    return unique


def log(message: str) -> None:
    print(message, file=sys.stderr)


def urls_from_diff(diff_text: str) -> tuple[list[str], set[str]]:
    """Return (urls in diff order, urls whose file was deleted and not re-added)."""
    urls: list[str] = []
    deleted: set[str] = set()
    for status, path in parse_diff(diff_text):
        url = canonical_url(path)
        if url is None:
            log(f"ignore {path}")
            continue
        if status == "D":
            deleted.add(url)
            log(f"page {path} -> {url} (deleted)")
        else:
            deleted.discard(url)
            log(f"page {path} -> {url}")
        urls.append(url)
    return urls, deleted


def urls_from_sitemap_changes(old_path: Path | None, new_path: Path) -> list[str]:
    new_rows = parse_sitemap(new_path)
    old_map = dict(parse_sitemap(old_path)) if old_path is not None else {}
    changed: list[str] = []
    for loc, lastmod in new_rows:
        if loc in old_map and old_map[loc] == lastmod:
            continue
        if not host_ok(loc):
            log(f"drop {loc} (host is not {HOST})")
            continue
        if loc in old_map:
            log(f"lastmod {loc} {old_map[loc] or '(none)'} -> {lastmod or '(none)'}")
        else:
            log(f"lastmod {loc} (new)")
        changed.append(loc)
    return changed


def collect_urls(args: argparse.Namespace) -> tuple[list[str], str]:
    if args.full:
        rows = parse_sitemap(args.sitemap)
        urls: list[str] = []
        for loc, _lastmod in rows:
            if host_ok(loc):
                urls.append(loc)
            else:
                log(f"drop {loc} (host is not {HOST})")
        urls = dedupe(urls)
        probe = urls[0] if urls else ""
        return urls, probe

    diff_text = args.diff.read_text(encoding="utf-8")
    urls, deleted = urls_from_diff(diff_text)
    if args.new_sitemap is not None:
        urls.extend(urls_from_sitemap_changes(args.old_sitemap, args.new_sitemap))
    urls = dedupe(urls)
    probe = next((url for url in urls if url not in deleted), "")
    return urls, probe


def enforce_limit(urls: list[str]) -> list[str]:
    if len(urls) > MAX_URLS:
        raise ValueError(f"{len(urls)} URLs exceeds the IndexNow limit of {MAX_URLS}")
    return urls


def key_body_matches(data: bytes) -> bool:
    key = KEY.encode("ascii")
    return data in (key, key + b"\n", key + b"\r\n")


def repo_key_file() -> Path:
    return ROOT / f"{KEY}.txt"


def payload_for(urls: list[str]) -> dict[str, object]:
    rejected = [url for url in urls if not host_ok(url)]
    if rejected:
        for url in rejected:
            log(f"refusing URL whose host is not {HOST}: {url}")
        raise ValueError("url list failed the wilburwei.com host filter")
    enforce_limit(urls)
    if not urls:
        raise ValueError("no URLs to submit")
    return {
        "host": HOST,
        "key": KEY,
        "keyLocation": KEY_LOCATION,
        "urlList": urls,
    }


def read_url_lines(path: Path) -> list[str]:
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Map site changes to IndexNow URLs (no network).")
    sub = parser.add_subparsers(dest="command", required=True)

    map_parser = sub.add_parser("map", help="Print canonical URLs, one per line")
    map_parser.add_argument("--diff", type=Path, help="Path list or git diff --name-status output")
    map_parser.add_argument("--full", action="store_true", help="Submit every sitemap <loc>")
    map_parser.add_argument("--sitemap", type=Path, help="sitemap.xml used with --full")
    map_parser.add_argument("--old-sitemap", type=Path, help="Previous sitemap.xml")
    map_parser.add_argument("--new-sitemap", type=Path, help="Current sitemap.xml")
    map_parser.add_argument("--probe-out", type=Path, help="Write the first live URL here")

    payload_parser = sub.add_parser("payload", help="Write the IndexNow JSON body to stdout")
    payload_parser.add_argument("--urls", type=Path, required=True)

    sub.add_parser("key-url", help="Print the public key file URL")

    match_parser = sub.add_parser("key-matches", help="Exit 0 if a file body is the key")
    match_parser.add_argument("body", type=Path)
    return parser


def command_map(args: argparse.Namespace) -> int:
    if args.full and (args.diff is not None or args.old_sitemap is not None or args.new_sitemap is not None):
        raise ValueError("--full cannot be combined with --diff or a sitemap diff")
    if args.full:
        if args.sitemap is None:
            raise ValueError("--full requires --sitemap")
    elif args.diff is None:
        raise ValueError("provide --diff, or --full with --sitemap")
    if args.old_sitemap is not None and args.new_sitemap is None:
        raise ValueError("--old-sitemap requires --new-sitemap")
    urls, probe = collect_urls(args)
    urls = enforce_limit(urls)
    if args.probe_out is not None:
        args.probe_out.write_text(f"{probe}\n" if probe else "", encoding="utf-8")
    for url in urls:
        print(url)
    log(f"{len(urls)} URL(s); probe: {probe or '(none)'}")
    return 0


def command_payload(args: argparse.Namespace) -> int:
    body = payload_for(read_url_lines(args.urls))
    json.dump(body, sys.stdout, ensure_ascii=True, separators=(",", ":"))
    sys.stdout.write("\n")
    return 0


def command_key_url() -> int:
    path = repo_key_file()
    if not path.is_file():
        raise ValueError(f"missing key file {path.name}")
    if not key_body_matches(path.read_bytes()):
        raise ValueError(f"{path.name} contents do not match the IndexNow key")
    print(KEY_LOCATION)
    return 0


def command_key_matches(args: argparse.Namespace) -> int:
    if key_body_matches(args.body.read_bytes()):
        return 0
    log("key file body does not match")
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "map":
            return command_map(args)
        if args.command == "payload":
            return command_payload(args)
        if args.command == "key-url":
            return command_key_url()
        if args.command == "key-matches":
            return command_key_matches(args)
    except ValueError as exc:
        log(f"error: {exc}")
        return 1
    parser.error(f"unknown command {args.command}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
