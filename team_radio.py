"""
Team Radio Download
===================
Downloads the team radio recordings (MP3) that F1 broadcast during each 2018
session, straight from the official F1 live timing archive.

OpenF1 (the source used from 2023 onwards) has no data before 2023, so for
2018 the clips are read from the archive's ``TeamRadio.jsonStream`` feed:

    https://livetiming.formula1.com/static/<session path>/TeamRadio.jsonStream
    https://livetiming.formula1.com/static/<session path>/TeamRadio/<clip>.mp3

The archive requires an F1 TV subscription token since October 2026 (see
https://github.com/theOehrly/Fast-F1/issues/978). The token is handled by
FastF1 >= 3.9.0a0: it reuses the token stored in
``~/.local/share/fastf1/f1auth_token.json`` and, when that has expired, signs
in again with ``F1_USERNAME`` / ``F1_PASSWORD`` from the environment.

Output per session:
    {event_name}/{session_name}/{driver}/radio/{original_file_name}.mp3
    {event_name}/{session_name}/team_radio.json   (columnar index, sorted by time)

team_radio.json columns (identical to the 2023+ repositories):
    drv   - driver abbreviation (e.g. "HAM")
    dNum  - driver number as a string
    date  - UTC timestamp of the message (ISO 8601)
    file  - MP3 path relative to the session folder ("None" if download failed)
    url   - original recording URL on livetiming.formula1.com

Usage:
    python team_radio.py                         # every session of the season
    python team_radio.py "Monaco Grand Prix"     # one or more events
Existing MP3 files are skipped, so re-running only fetches what is missing.
"""

from __future__ import annotations

import logging
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, List, Optional

import orjson
import requests

logger = logging.getLogger("team_radio")

YEAR = 2018
EVENTS = [
    "Australian Grand Prix",
    "Bahrain Grand Prix",
    "Chinese Grand Prix",
    "Azerbaijan Grand Prix",
    "Spanish Grand Prix",
    "Monaco Grand Prix",
    "Canadian Grand Prix",
    "French Grand Prix",
    "Austrian Grand Prix",
    "British Grand Prix",
    "German Grand Prix",
    "Hungarian Grand Prix",
    "Belgian Grand Prix",
    "Italian Grand Prix",
    "Singapore Grand Prix",
    "Russian Grand Prix",
    "Japanese Grand Prix",
    "United States Grand Prix",
    "Mexican Grand Prix",
    "Brazilian Grand Prix",
    "Abu Dhabi Grand Prix",
]
SESSIONS = ["Practice 1", "Practice 2", "Practice 3", "Qualifying", "Race"]

LIVETIMING_STATIC = "https://livetiming.formula1.com"
DOWNLOAD_WORKERS = 8
DOWNLOAD_RETRIES = 3
DOWNLOAD_TIMEOUT = 30

TEAM_RADIO_INDEX_KEYS = ("drv", "dNum", "date", "file", "url")


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------


def make_http_session() -> requests.Session:
    """requests session that sends the F1 TV token to livetiming only."""
    from utils import livetiming_http_session

    http = livetiming_http_session()
    http.headers["User-Agent"] = "TracingInsights team radio backfill"
    return http


def _parse_json_stream(text: str) -> List[Dict[str, Any]]:
    """Parse a livetiming .jsonStream: one ``HH:MM:SS.mmm{json}`` per line."""
    messages = []
    for line in text.splitlines():
        brace = line.find("{")
        if brace < 0:
            continue
        try:
            messages.append(orjson.loads(line[brace:]))
        except orjson.JSONDecodeError:
            logger.debug("Skipping malformed stream line: %.80s", line)
    return messages


def fetch_team_radio(http: requests.Session, api_path: str) -> Optional[List[Dict]]:
    """Return the session's radio captures sorted by time.

    Each entry has ``Utc``, ``RacingNumber`` and ``Path`` (relative to the
    session folder). Returns [] when the session has no radio feed and None
    when the feed could not be read (e.g. authentication failed).
    """
    url = f"{LIVETIMING_STATIC}{api_path}TeamRadio.jsonStream"
    response = http.get(url, timeout=DOWNLOAD_TIMEOUT)
    if response.status_code in (403, 404):
        # The archive answers missing files with 403 (S3) or 404.
        return []
    if response.status_code == 401:
        logger.error("Livetiming rejected the request (401). Is the F1 TV "
                     "token valid? See the module docstring.")
        return None
    response.raise_for_status()

    captures: Dict[str, Dict[str, Any]] = {}
    for message in _parse_json_stream(response.content.decode("utf-8-sig")):
        items = message.get("Captures") or []
        # The first message is a list, later ones are {"<index>": {...}}.
        if isinstance(items, dict):
            items = list(items.values())
        for item in items:
            if isinstance(item, dict) and item.get("Path"):
                captures[item["Path"]] = item
    return sorted(captures.values(), key=lambda c: str(c.get("Utc") or ""))


# ---------------------------------------------------------------------------
# Download & index
# ---------------------------------------------------------------------------


def _download_file(http: requests.Session, url: str, dest: str) -> bool:
    if os.path.isfile(dest) and os.path.getsize(dest) > 0:
        return True
    tmp = dest + ".part"
    for attempt in range(DOWNLOAD_RETRIES):
        try:
            with http.get(url, timeout=DOWNLOAD_TIMEOUT, stream=True) as response:
                if response.status_code in (403, 404):
                    logger.warning("Team radio not found: %s", url)
                    return False
                response.raise_for_status()
                with open(tmp, "wb") as f:
                    for chunk in response.iter_content(chunk_size=64 * 1024):
                        f.write(chunk)
            if os.path.getsize(tmp) == 0:
                raise requests.exceptions.RequestException("empty response")
            os.replace(tmp, dest)
            return True
        except (requests.exceptions.RequestException, OSError) as exc:
            logger.warning(
                "Team radio download failed (%d/%d) %s: %s",
                attempt + 1, DOWNLOAD_RETRIES, url, exc,
            )
            if attempt < DOWNLOAD_RETRIES - 1:
                time.sleep(0.5 * (2**attempt))
    if os.path.exists(tmp):
        os.remove(tmp)
    return False


def load_driver_codes(base_dir: str) -> Dict[str, str]:
    """Driver number -> abbreviation from the session's drivers.json."""
    path = os.path.join(base_dir, "drivers.json")
    try:
        with open(path, "rb") as f:
            drivers = orjson.loads(f.read()).get("drivers", [])
    except (OSError, orjson.JSONDecodeError):
        return {}
    return {str(d.get("dn")): str(d.get("driver")) for d in drivers if d.get("dn")}


def _driver_code(number: str, file_name: str, driver_codes: Dict[str, str]) -> str:
    if driver_codes.get(number):
        return driver_codes[number]
    # 2018 clip names look like "LEWHAM01_44_20180408_174440.mp3": the first
    # three letters of the first name and of the last name. Fall back to the
    # number, which is unambiguous within a session.
    return number or "UNK"


def save_session_radios(
    captures: List[Dict[str, Any]],
    api_path: str,
    base_dir: str,
    http: requests.Session,
) -> Dict[str, list]:
    """Download the session's clips into driver folders and write the index."""
    index: Dict[str, list] = {k: [] for k in TEAM_RADIO_INDEX_KEYS}
    if not captures:
        return index

    driver_codes = load_driver_codes(base_dir)
    jobs = []
    for capture in captures:
        number = str(capture.get("RacingNumber") or "")
        file_name = os.path.basename(capture["Path"]) or "radio.mp3"
        code = _driver_code(number, file_name, driver_codes)
        rel_path = f"{code}/radio/{file_name}"
        url = f"{LIVETIMING_STATIC}{api_path}{capture['Path']}"
        os.makedirs(os.path.join(base_dir, code, "radio"), exist_ok=True)
        jobs.append((capture, number, code, rel_path, url))

    with ThreadPoolExecutor(max_workers=DOWNLOAD_WORKERS) as pool:
        results = list(pool.map(
            lambda job: _download_file(http, job[4], os.path.join(base_dir, job[3])),
            jobs,
        ))

    for (capture, number, code, rel_path, url), ok in zip(jobs, results):
        index["drv"].append(code)
        index["dNum"].append(number or "None")
        index["date"].append(str(capture.get("Utc") or "None"))
        index["file"].append(rel_path if ok else "None")
        index["url"].append(url)

    with open(os.path.join(base_dir, "team_radio.json"), "wb") as f:
        f.write(orjson.dumps(index))

    failed = results.count(False)
    logger.info("%s: %d team radio clips saved%s", base_dir,
                len(results) - failed, f", {failed} failed" if failed else "")
    return index


# ---------------------------------------------------------------------------
# Season backfill
# ---------------------------------------------------------------------------


def download_season_radios(year: int, events: List[str]) -> int:
    """Download radios for every session of ``events``. Returns the number of
    sessions whose feed could not be read."""
    import fastf1

    http = make_http_session()
    errors = 0
    for event_name in events:
        for session_name in SESSIONS:
            base_dir = f"{event_name}/{session_name}"
            if not os.path.isdir(base_dir):
                continue
            try:
                api_path = fastf1.get_session(year, event_name, session_name).api_path
                captures = fetch_team_radio(http, api_path)
            except Exception as exc:
                logger.error("%s: could not read team radio feed: %s", base_dir, exc)
                errors += 1
                continue
            if captures is None:
                errors += 1
                continue
            if not captures:
                logger.info("%s: no team radio available", base_dir)
                continue
            save_session_radios(captures, api_path, base_dir, http)
    return errors


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    logging.getLogger("fastf1").setLevel(logging.WARNING)

    import fastf1

    os.makedirs("cache", exist_ok=True)
    fastf1.Cache.enable_cache("cache")

    events = sys.argv[1:] or EVENTS
    unknown = sorted(set(events) - set(EVENTS))
    if unknown:
        logger.error("Unknown event(s): %s", ", ".join(unknown))
        return 2
    return 1 if download_season_radios(YEAR, events) else 0


if __name__ == "__main__":
    raise SystemExit(main())
