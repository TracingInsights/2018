#!/usr/bin/env python3
"""Save official 2018 Formula 1 driver and car images into images/.

formula1.com only serves current-season assets today, so the 2018 images are
recovered from the Internet Archive's Wayback Machine copies of the 2018
formula1.com website. Two sets are collected, keyed by the `team` and `driver`
fields of the per-session drivers.json files so a path can be built straight
from any entry:

  images/drivers/<team>/<driver>.jpg   1920x1920 (or 1024x1024) driver
                                       portrait used on the 2018
                                       https://www.formula1.com/en/drivers.html
                                       and driver pages
  images/cars/<team>.png               car side view (transparent PNG) used on
                                       the 2018 https://www.formula1.com/en/teams.html

There is no headshot set: the 2018 site had no separate headshot asset (the
840x840 `drivers/<L>/<CODE>_<Name>/<code>.png` headshots appear in 2019) and
every 2018 drivers.json `url` is "None".

Driver + team pairing matters: Force India became Racing Point Force India
mid-season, so Ocon, Perez and Latifi have one image per team name.

Only genuine 2018 assets are saved:
  * only Wayback captures taken in 2018 are used;
  * driver portraits are AEM adaptive-image renditions whose cache-busting
    suffix (the asset's last-modified time, epoch ms) must also be in 2018, so
    a driver whose page still carried an older portrait is skipped;
  * the largest archived rendition is taken (no resizing or re-encoding here);
  * a capture that is missing, redirects to a capture outside 2018, is not an
    image, or is byte-identical to another driver's portrait (a placeholder) is
    never saved and the pairing is reported instead.

The file extension follows the actual content (jpg/png/webp).
images/manifest.json lists every saved file with pixel size, format, the
original formula1.com URL, the capture time and the Wayback URL it came from.

  python3 download_images.py                 # fetch what is missing
  python3 download_images.py --force         # re-download everything
  python3 download_images.py --only cars     # one set: drivers | cars
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
IMAGES = ROOT / "images"
SEASON = 2018
SITE = "https://www.formula1.com"
WAYBACK = "https://web.archive.org"
CDX = f"{WAYBACK}/cdx/search/cdx"
USER_AGENT = "Mozilla/5.0 (TracingInsights image sync)"
SKIP_PREFIXES = (".", "cache", "_")
SETS = ("drivers", "cars")
EXTS = ("jpg", "png", "webp")

DELAY = 1.5  # seconds between Wayback requests
RETRIES = 6
TIMEOUT = 180

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
# /content/fom-website/en/drivers/<slug>/_jcr_content/image.img.<width>.<quality>.jpg/<epoch ms>.jpg
DRIVER_RENDITION_RE = re.compile(r"/_jcr_content/image\.img\.(?P<width>\d+)\.[a-z]+\.jpg/(?P<suffix>\d{13})\.jpg$")
CAR_TRANSFORM_RE = re.compile(r"\.png\.transform/(?P<rendition>[^/]+)/image\.png$")
MEMENTO_RE = re.compile(r"/web/(?P<ts>\d{14})id_/(?P<url>.+)$")
# AEM transform renditions, largest first ("original" = the untransformed asset).
RENDITIONS = ("original", "12col", "9col", "4col-retina", "6col", "4col", "3col", "2col-retina", "2col", "1col")

# formula1.com 2018 driver page slug when it is not "<first>-<last>".
SLUG_OVERRIDES: dict[str, str] = {}
# 2018 car asset name: /content/dam/fom-website/teams/2018-Team-Pages/teamcar-<key>.png
CAR_KEYS: dict[str, str] = {
    "Haas F1 Team": "haas",
    "Red Bull Racing": "redbull",
    # Racing Point Force India kept the Force India car asset after the rename.
    "Racing Point": "forceindia",
}


class Unavailable(Exception):
    """The archive has no genuine 2018 copy of the asset."""


# --------------------------------------------------------------------------- data

def _real(value: object) -> str | None:
    return value if isinstance(value, str) and value and value != "None" else None


def collect_pairings(root: Path) -> dict[tuple[str, str], dict]:
    """Return {(driver, team): {"fn", "ln"}} from every drivers.json."""
    pairings: dict[tuple[str, str], dict] = {}
    for path in sorted(root.glob("*/*/drivers.json")):
        if path.relative_to(root).parts[0].startswith(SKIP_PREFIXES):
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            print(f"skip {path.relative_to(root)}: {exc}", file=sys.stderr)
            continue
        for entry in data.get("drivers", []):
            code, team = _real(entry.get("driver")), _real(entry.get("team"))
            if not code or not team:
                continue
            info = pairings.setdefault((code, team), {"fn": None, "ln": None})
            info["fn"] = info["fn"] or _real(entry.get("fn"))
            info["ln"] = info["ln"] or _real(entry.get("ln"))
    return pairings


def _ascii(text: str) -> str:
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()


def team_slug(team: str) -> str:
    return re.sub(r"[^a-z0-9]", "", _ascii(team).lower())


def driver_slug(code: str, info: dict) -> str | None:
    if code in SLUG_OVERRIDES:
        return SLUG_OVERRIDES[code]
    fn, ln = info.get("fn"), info.get("ln")
    if fn and ln:
        return re.sub(r"[^a-z0-9]+", "-", _ascii(f"{fn} {ln}").lower()).strip("-")
    return None


def _in_season(ts: str) -> bool:
    return ts[:4] == str(SEASON)


# ---------------------------------------------------------------------- fetching

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):  # noqa: ANN002, ANN003
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)
_last_request = 0.0


def _request(url: str) -> tuple[int, dict, bytes]:
    """GET politely: sequential, spaced, retried on 429/5xx/timeouts/outages."""
    global _last_request
    for attempt in range(RETRIES):
        wait = DELAY - (time.monotonic() - _last_request)
        if wait > 0:
            time.sleep(wait)
        _last_request = time.monotonic()
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with _OPENER.open(req, timeout=TIMEOUT) as resp:  # noqa: S310
                status, headers, body = resp.status, dict(resp.headers), resp.read()
        except urllib.error.HTTPError as exc:
            status, headers = exc.code, dict(exc.headers or {})
            body = b""
            if status not in (429,) and status < 500:
                return status, headers, body
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            status, headers, body = 0, {}, str(exc).encode()
        outage = status == 200 and b"Temporarily Offline" in body[:4000] and b"Internet Archive" in body[:4000]
        if status == 200 and not outage or 300 <= status < 500 and status != 429:
            return status, headers, body
        backoff = min(15 * 2**attempt, 300)
        print(f"  wayback {status or 'error'} ({'outage' if outage else 'retry'}), waiting {backoff}s", file=sys.stderr)
        time.sleep(backoff)
    raise RuntimeError(f"giving up on {url}")


def cdx(url: str, prefix: bool = True) -> list[dict]:
    """2018 captures (HTTP 200) of `url` (a URL prefix by default)."""
    params = {
        "url": url,
        "from": str(SEASON),
        "to": str(SEASON),
        "output": "json",
        "filter": "statuscode:200",
        "fl": "timestamp,original,mimetype,digest,length",
    }
    if prefix:
        params["matchType"] = "prefix"
    status, _, body = _request(f"{CDX}?{urllib.parse.urlencode(params)}")
    if status != 200:
        raise RuntimeError(f"CDX {status} for {url}")
    rows = json.loads(body or b"[]")
    if not rows:
        return []
    head, *rest = rows
    return [dict(zip(head, r)) for r in rest]


def sniff(data: bytes) -> str | None:
    if data.startswith(PNG_MAGIC):
        return "png"
    if data.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    return None


def _same_url(a: str, b: str) -> bool:
    def norm(u: str) -> str:
        u = re.sub(r"^https?://", "", u)
        return re.sub(r"^(www\.)?formula1\.com(:80|:443)?", "formula1.com", u)
    return norm(a) == norm(b)


def fetch(ts: str, original: str) -> tuple[bytes, str, str]:
    """Raw archived bytes of `original` captured at `ts` -> (data, ext, wayback url)."""
    url = f"{WAYBACK}/web/{ts}id_/{original}"
    for _ in range(4):
        status, headers, body = _request(url)
        if 300 <= status < 400:
            loc = urllib.parse.urljoin(url, headers.get("Location") or headers.get("location") or "")
            m = MEMENTO_RE.search(urllib.parse.urlparse(loc).path)
            if not m or not _in_season(m["ts"]) or not _same_url(m["url"], original):
                raise Unavailable(f"redirects to {loc}")
            url = loc
            continue
        if status != 200:
            raise Unavailable(str(status))
        memento = headers.get("Memento-Datetime") or headers.get("memento-datetime")
        if memento and str(SEASON) not in memento:
            raise Unavailable(f"capture dated {memento}")
        ext = sniff(body)
        if not ext:
            raise Unavailable("archived response is not an image")
        return body, ext, url
    raise Unavailable("too many redirects")


def image_size(data: bytes) -> tuple[int, int] | None:
    if data.startswith(PNG_MAGIC):
        return struct.unpack(">II", data[16:24])
    if data.startswith(b"\xff\xd8"):
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7 or marker == 0xFF:
                i += 1 if marker == 0xFF else 2
                continue
            seg = struct.unpack(">H", data[i + 2:i + 4])[0]
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h
            i += 2 + seg
        return None
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        chunk = data[12:16]
        if chunk == b"VP8X":
            return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
        if chunk == b"VP8L":
            b0, b1, b2, b3 = data[21:25]
            return 1 + (b0 | (b1 & 0x3F) << 8), 1 + ((b1 >> 6) | b2 << 2 | (b3 & 0x0F) << 10)
        if chunk == b"VP8 ":
            return (int.from_bytes(data[26:28], "little") & 0x3FFF,
                    int.from_bytes(data[28:30], "little") & 0x3FFF)
    return None


# -------------------------------------------------------------------- candidates

def _epoch_year(ms: str) -> int:
    return datetime.fromtimestamp(int(ms) / 1000, tz=timezone.utc).year


def driver_candidates(slug: str) -> list[dict]:
    """2018 portrait renditions of a driver, best first."""
    rows = cdx(f"formula1.com/content/fom-website/en/drivers/{slug}/_jcr_content/image.img.")
    out, seen = [], set()
    for r in rows:
        m = DRIVER_RENDITION_RE.search(r["original"])
        if not m or not r["mimetype"].startswith("image/"):
            continue
        if not _in_season(r["timestamp"]) or _epoch_year(m["suffix"]) != SEASON:
            continue
        key = (m["width"], m["suffix"], r["digest"])
        if key in seen:
            continue
        seen.add(key)
        out.append({"ts": r["timestamp"], "original": r["original"], "rendition": m["width"],
                    "rank": (-int(m["width"]), -int(m["suffix"]), -int(r["timestamp"]))})
    return sorted(out, key=lambda c: c["rank"])


def car_candidates(key: str) -> list[dict]:
    """2018 captures of the team-page car asset, untransformed first."""
    asset = f"formula1.com/content/dam/fom-website/teams/{SEASON}-Team-Pages/teamcar-{key}.png"
    rows = cdx(asset)
    out, seen = [], set()
    for r in rows:
        if not r["mimetype"].startswith("image/") or not _in_season(r["timestamp"]):
            continue
        path = urllib.parse.urlparse(r["original"]).path
        if path.endswith(f"teamcar-{key}.png"):
            rendition = "original"
        else:
            m = CAR_TRANSFORM_RE.search(path)
            if not m or m["rendition"] not in RENDITIONS:
                continue
            rendition = m["rendition"]
        if (rendition, r["digest"]) in seen:
            continue
        seen.add((rendition, r["digest"]))
        out.append({"ts": r["timestamp"], "original": r["original"], "rendition": rendition,
                    "rank": (RENDITIONS.index(rendition), -int(r["timestamp"]))})
    return sorted(out, key=lambda c: c["rank"])


# ------------------------------------------------------------------------ runner

def existing_file(stem: Path) -> Path | None:
    for ext in EXTS:
        p = stem.with_name(f"{stem.name}.{ext}")
        if p.exists():
            return p
    return None


class Runner:
    def __init__(self, force: bool, previous: dict[str, dict]):
        self.force = force
        self.previous = previous  # file -> previous manifest entry
        self.downloaded = self.kept = self.failed = 0
        self.unavailable: list[str] = []
        self.hashes: dict[str, str] = {}  # sha256 -> owner (driver slug / team)

    def acquire(self, label: str, owner: str, stem: Path, candidates, extra: dict) -> dict | None:
        """Save the first genuine candidate to `stem`.<real ext>; `candidates` is a callable."""
        dest = existing_file(stem)
        if dest and not self.force:
            self.kept += 1
            data = dest.read_bytes()
            self.hashes.setdefault(hashlib.sha256(data).hexdigest(), owner)
            rel = dest.relative_to(IMAGES).as_posix()
            prev = self.previous.get(rel, {})
            meta = {k: prev.get(k) for k in ("rendition", "captured", "original", "source")}
        else:
            try:
                cands = candidates()
            except Exception as exc:  # noqa: BLE001
                print(f"FAILED {label}: {exc}", file=sys.stderr)
                self.failed += 1
                return None
            data, meta, reasons, errored = b"", {}, [], False
            for c in cands:
                try:
                    got, ext, source = fetch(c["ts"], c["original"])
                except Unavailable as exc:
                    reasons.append(f"{c['rendition']}@{c['ts']}: {exc}")
                    continue
                except Exception as exc:  # noqa: BLE001
                    print(f"  {label}: {c['original']} -> {exc}", file=sys.stderr)
                    errored = True
                    continue
                digest = hashlib.sha256(got).hexdigest()
                if self.hashes.get(digest, owner) != owner:
                    reasons.append(f"{c['rendition']}@{c['ts']}: identical to {self.hashes[digest]} (placeholder)")
                    continue
                self.hashes[digest] = owner
                data = got
                meta = {"rendition": c["rendition"], "captured": c["ts"], "original": c["original"], "source": source}
                break
            if not data:
                if errored:
                    self.failed += 1
                    print(f"FAILED {label}", file=sys.stderr)
                else:
                    why = "; ".join(reasons) if reasons else f"no {SEASON} capture in the Wayback Machine"
                    self.unavailable.append(f"{label} ({why})")
                return None
            if dest and dest.suffix != f".{ext}":
                dest.unlink()
            dest = stem.with_name(f"{stem.name}.{ext}")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            self.downloaded += 1
            size = image_size(data)
            dims = f"{size[0]}x{size[1]}" if size else "?"
            print(f"saved {dest.relative_to(ROOT).as_posix()} ({dims}, {meta['rendition']}, {len(data)} bytes)")

        size = image_size(data)
        entry = {**extra, "file": dest.relative_to(IMAGES).as_posix(), "format": sniff(data)}
        if size:
            entry["width"], entry["height"] = size
        entry.update(meta)
        return entry


def load_previous(path: Path) -> dict[str, dict]:
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    out: dict[str, dict] = {}
    for entries in doc.values() if isinstance(doc, dict) else []:
        for e in entries if isinstance(entries, list) else []:
            if isinstance(e, dict) and e.get("file"):
                out[e["file"]] = e
    return out


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", type=Path, default=ROOT, help="repo root to scan for drivers.json")
    p.add_argument("--force", action="store_true", help="re-download images that already exist")
    p.add_argument("--only", choices=SETS, action="append", help="limit to one or more sets")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    sets = tuple(args.only) if args.only else SETS
    pairings = collect_pairings(args.root)
    if not pairings:
        print("no driver/team pairings found", file=sys.stderr)
        return 1

    IMAGES.mkdir(parents=True, exist_ok=True)
    manifest_path = IMAGES / "manifest.json"
    previous = load_previous(manifest_path)
    run = Runner(args.force, previous)
    manifest: dict[str, list[dict]] = {s: [] for s in SETS}
    for e in previous.values():  # keep entries for sets not refreshed this run
        top = e["file"].split("/", 1)[0]
        if top in SETS and top not in sets:
            manifest[top].append(e)

    if "drivers" in sets:
        cache: dict[str, list[dict]] = {}

        def candidates_for(slug: str):
            def get() -> list[dict]:
                if slug not in cache:
                    cache[slug] = driver_candidates(slug)
                return cache[slug]
            return get

        for (code, team), info in sorted(pairings.items(), key=lambda kv: (kv[0][1], kv[0][0])):
            ident = {"driver": code, "team": team, "fn": info["fn"], "ln": info["ln"]}
            label = f"driver {code} @ {team}"
            slug = driver_slug(code, info)
            if not slug:
                run.unavailable.append(f"{label} (no name to build a slug)")
                continue
            entry = run.acquire(label, slug, IMAGES / "drivers" / team / code, candidates_for(slug), ident)
            if entry:
                manifest["drivers"].append(entry)

    if "cars" in sets:
        for team in sorted({team for _, team in pairings}):
            key = CAR_KEYS.get(team, team_slug(team))
            entry = run.acquire(f"car {team}", key, IMAGES / "cars" / team,
                                lambda key=key: car_candidates(key), {"team": team})
            if entry:
                manifest["cars"].append(entry)

    for s in SETS:
        manifest[s].sort(key=lambda e: e["file"])
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if run.unavailable:
        print(f"no genuine {SEASON} image (not saved):")
        for item in run.unavailable:
            print(f"  {item}")
    print(
        f"done: {run.downloaded} downloaded, {run.kept} already present, {run.failed} failed, "
        f"manifest -> images/manifest.json"
    )
    return 1 if run.failed else 0


if __name__ == "__main__":
    sys.exit(main())
