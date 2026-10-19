"""
Corner / circuit data extraction (corners.json)
===============================================
Regenerates ``{event}/{session}/corners.json`` for 2018 sessions in the same
column format as the 2023+ repositories:

- corner geometry (number, X/Y, angle, distance from the fastest lap)
- the circuit's section breakdown from ``sections/<circuit>.json``
  (Straight / Low / Medium / High, see utils.EVENT_SECTIONS_FILE)
- MultiViewer circuit details: corner letters/labels, marshal lights and
  sectors, pit-lane time loss, track outline, layout reference lap, ...

All the logic lives in ``utils.session_corner_info``, which the per-session
telemetry scripts (telFP1.py ... telR.py) use as well.

Usage:
    python corners.py                        # every 2018 session
    python corners.py "Monaco Grand Prix"    # one or more events
"""

import logging
import os
import sys

import fastf1
import orjson

import utils

YEAR = 2018

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logging.getLogger("fastf1").setLevel(logging.WARNING)
logger = logging.getLogger("corners")


def write_session_corners(event_name: str, session_name: str) -> bool:
    session = fastf1.get_session(YEAR, event_name, session_name)
    session.load(laps=True, telemetry=True, weather=False, messages=False)
    corner_info = utils.session_corner_info(session, event_name)
    if corner_info is None:
        logger.warning(f"No corner data for {event_name} {session_name}")
        return False

    out_dir = f"{event_name}/{session_name}"
    os.makedirs(out_dir, exist_ok=True)
    with open(f"{out_dir}/corners.json", "wb") as f:
        f.write(orjson.dumps(corner_info, option=orjson.OPT_SERIALIZE_NUMPY))

    sections = len(corner_info.get("SectionType") or [])
    logger.info(
        f"{out_dir}/corners.json: {len(corner_info['CornerNumber'])} corners, "
        f"{sections} sections, layout year {corner_info.get('LayoutYear')}"
    )
    return True


def main() -> int:
    os.makedirs("cache", exist_ok=True)
    fastf1.Cache.enable_cache("cache")

    events = [e for e in sys.argv[1:] if e != "run-all"] or list(
        reversed(utils.get_events(YEAR))
    )
    failures = 0
    for event_name in events:
        for session_name in utils.get_sessions(YEAR, event_name):
            try:
                if not write_session_corners(event_name, session_name):
                    failures += 1
            except Exception as e:
                logger.error(f"Failed {event_name} {session_name}: {e}")
                failures += 1
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
