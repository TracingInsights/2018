import json

import requests

def get_events(year):
    events = {
        2024: [
            "Pre-Season Testing",
            "Bahrain Grand Prix",
            "Saudi Arabian Grand Prix",
            "Australian Grand Prix",
            "Japanese Grand Prix",
            "Chinese Grand Prix",
            "Miami Grand Prix",
            "Emilia Romagna Grand Prix",
            "Monaco Grand Prix",
            "Canadian Grand Prix",
            "Spanish Grand Prix",
            "Austrian Grand Prix",
            "British Grand Prix",
            "Hungarian Grand Prix",
            "Belgian Grand Prix",
            "Dutch Grand Prix",
            "Italian Grand Prix",
            "Azerbaijan Grand Prix",
            "Singapore Grand Prix",
            "United States Grand Prix",
            "Mexico City Grand Prix",
            "São Paulo Grand Prix",
            "Las Vegas Grand Prix",
            "Qatar Grand Prix",
            "Abu Dhabi Grand Prix",
        ],
        2023: [
            "Abu Dhabi Grand Prix",
            "Las Vegas Grand Prix",
            "São Paulo Grand Prix",
            "Mexico City Grand Prix",
            "United States Grand Prix",
            "Qatar Grand Prix",
            "Japanese Grand Prix",
            "Singapore Grand Prix",
            "Italian Grand Prix",
            "Dutch Grand Prix",
            "Belgian Grand Prix",
            "Hungarian Grand Prix",
            "British Grand Prix",
            "Austrian Grand Prix",
            "Canadian Grand Prix",
            "Spanish Grand Prix",
            "Monaco Grand Prix",
            "Miami Grand Prix",
            "Azerbaijan Grand Prix",
            "Australian Grand Prix",
            "Saudi Arabian Grand Prix",
            "Bahrain Grand Prix",
            "Pre-Season Testing",
        ],
        2022: [
            "Abu Dhabi Grand Prix",
            "São Paulo Grand Prix",
            "Mexico City Grand Prix",
            "United States Grand Prix",
            "Japanese Grand Prix",
            "Singapore Grand Prix",
            "Italian Grand Prix",
            "Dutch Grand Prix",
            "Belgian Grand Prix",
            "Hungarian Grand Prix",
            "French Grand Prix",
            "Austrian Grand Prix",
            "British Grand Prix",
            "Canadian Grand Prix",
            "Azerbaijan Grand Prix",
            "Monaco Grand Prix",
            "Spanish Grand Prix",
            "Miami Grand Prix",
            "Emilia Romagna Grand Prix",
            "Australian Grand Prix",
            "Saudi Arabian Grand Prix",
            "Bahrain Grand Prix",
            "Pre-Season Test",
        ],
        2021: [
            "Abu Dhabi Grand Prix",
            "Saudi Arabian Grand Prix",
            "Qatar Grand Prix",
            "São Paulo Grand Prix",
            "Mexico City Grand Prix",
            "United States Grand Prix",
            "Turkish Grand Prix",
            "Russian Grand Prix",
            "Italian Grand Prix",
            "Dutch Grand Prix",
            "Belgian Grand Prix",
            "Hungarian Grand Prix",
            "British Grand Prix",
            "Austrian Grand Prix",
            "Styrian Grand Prix",
            "French Grand Prix",
            "Azerbaijan Grand Prix",
            "Monaco Grand Prix",
            "Spanish Grand Prix",
            "Portuguese Grand Prix",
            "Emilia Romagna Grand Prix",
            "Bahrain Grand Prix",
        ],
        2020: [
            "Abu Dhabi Grand Prix",
            "Sakhir Grand Prix",
            "Bahrain Grand Prix",
            "Turkish Grand Prix",
            "Emilia Romagna Grand Prix",
            "Portuguese Grand Prix",
            "Eifel Grand Prix",
            "Russian Grand Prix",
            "Tuscan Grand Prix",
            "Italian Grand Prix",
            "Belgian Grand Prix",
            "Spanish Grand Prix",
            "70th Anniversary Grand Prix",
            "British Grand Prix",
            "Hungarian Grand Prix",
            "Styrian Grand Prix",
            "Austrian Grand Prix",
        ],
        2019: [
            "Abu Dhabi Grand Prix",
            "Brazilian Grand Prix",
            "United States Grand Prix",
            "Mexican Grand Prix",
            "Japanese Grand Prix",
            "Russian Grand Prix",
            "Singapore Grand Prix",
            "Italian Grand Prix",
            "Belgian Grand Prix",
            "Hungarian Grand Prix",
            "German Grand Prix",
            "British Grand Prix",
            "Austrian Grand Prix",
            "French Grand Prix",
            "Canadian Grand Prix",
            "Monaco Grand Prix",
            "Spanish Grand Prix",
            "Azerbaijan Grand Prix",
            "Chinese Grand Prix",
            "Bahrain Grand Prix",
            "Australian Grand Prix",
        ],
        2018: [
            "Abu Dhabi Grand Prix",
            "Brazilian Grand Prix",
            "Mexican Grand Prix",
            "United States Grand Prix",
            "Japanese Grand Prix",
            "Russian Grand Prix",
            "Singapore Grand Prix",
            "Italian Grand Prix",
            "Belgian Grand Prix",
            "Hungarian Grand Prix",
            "German Grand Prix",
            "British Grand Prix",
            "Austrian Grand Prix",
            "French Grand Prix",
            "Canadian Grand Prix",
            "Monaco Grand Prix",
            "Spanish Grand Prix",
            "Azerbaijan Grand Prix",
            "Chinese Grand Prix",
            "Bahrain Grand Prix",
            "Australian Grand Prix",
        ],
    }

    return events.get(year, [])


def get_sessions(year, event):
    p1_p2_p3 = ["Practice 1", "Practice 2", "Practice 3"]
    p1_p2_q_r = ["Practice 1", "Practice 2", "Qualifying", "Race"]
    p2_p3_q_r = ["Practice 2", "Practice 3", "Qualifying", "Race"]
    p3_q_r = ["Practice 3", "Qualifying", "Race"]
    p1_q_r = ["Practice 1", "Qualifying", "Race"]
    normal_sessions = [
        "Practice 1",
        "Practice 2",
        "Practice 3",
        "Qualifying",
        "Race",
    ]

    normal_sprint = [
        "Practice 1",
        "Qualifying",
        "Practice 2",
        "Sprint Qualifying",
        "Race",
    ]
    sprint_2022 = [
        "Practice 1",
        "Qualifying",
        "Practice 2",
        "Sprint",
        "Race",
    ]

    sprint_shootout = [
        "Practice 1",
        "Qualifying",
        "Sprint Shootout",
        "Sprint",
        "Race",
    ]
    sprint_shootout_2024 = [
        "Practice 1",
        "Sprint Shootout",
        "Sprint",
        "Qualifying",
        "Race",
    ]

    if year == 2018:
        return normal_sessions
    if year == 2019:
        if event == "Japanese Grand Prix":
            return p1_p2_q_r
        return normal_sessions
    if year == 2020:
        if event == "Styrian Grand Prix":
            return p1_p2_q_r
        if event == "Eifel Grand Prix":
            return p3_q_r
        if event == "Emilia Romagna Grand Prix":
            return p1_q_r

        return normal_sessions
    if year == 2021:
        if (
            event == "British Grand Prix"
            or event == "Italian Grand Prix"
            or event == "São Paulo Grand Prix"
        ):
            return normal_sprint
        else:
            return normal_sessions

    if year == 2022:
        if event == "Pre-Season Test":
            return p1_p2_p3
        if (
            event == "Austrian Grand Prix"
            or event == "Emilia Romagna Grand Prix"
            or event == "São Paulo Grand Prix"
        ):
            return sprint_2022
        else:
            return normal_sessions

    if year == 2023:
        if event == "Pre-Season Testing":
            return p1_p2_p3
        if event == "Hungarian Grand Prix":
            return p2_p3_q_r
        if (
            event == "Austrian Grand Prix"
            or event == "Azerbaijan Grand Prix"
            or event == "Belgium Grand Prix"
            or event == "Qatar Grand Prix"
            or event == "United States Grand Prix"
            or event == "São Paulo Grand Prix"
        ):
            return sprint_shootout
        else:
            return normal_sessions
    if year == 2024:
        if event == "Pre-Season Testing":
            return p1_p2_p3
        if (
            event == "Chinese Grand Prix"
            or event == "Miami Grand Prix"
            or event == "Austrian Grand Prix"
            or event == "United States Grand Prix"
            or event == "São Paulo Grand Prix"
            or event == "Qatar Grand Prix"
        ):
            return sprint_shootout_2024

        return normal_sessions

def livetiming_http_session() -> requests.Session:
    """requests session that authenticates to livetiming.formula1.com.

    Reuses FastF1's (>= 3.9.0a0) stored F1 TV token and its renewal logic,
    and only ever sends the token to livetiming.
    """
    from fastf1.internals.f1account import (
        LIVETIMING_URL,
        LivetimingAuthAdapter,
        token_manager,
    )

    http = requests.Session()
    http.mount(LIVETIMING_URL, LivetimingAuthAdapter(token_manager))
    return http


# make sure that year can be from 2018 to current year
class LatestData:

    def __init__(self, year):

        self.year = year
        self.data = self.get_f1_data()
        self.events = self.get_events()

    def get_f1_data(self):
        # The live timing archive requires an F1 TV token since October 2026
        # (https://github.com/theOehrly/Fast-F1/issues/978).
        response = livetiming_http_session().get(
            f"https://livetiming.formula1.com/static/{self.year}/Index.json", timeout=30)
        if response.status_code == 200:
            try:
                data = response.content.decode("utf-8-sig")
                return json.loads(data)
            except json.JSONDecodeError as e:
                print("Failed to parse JSON data:", e)
                return None
        else:
            print("Failed to get data. Status code:", response.status_code)
            return None

    def get_events(self):
        events = []
        for meeting in self.data['Meetings']:
            events.append(meeting['Name'])

        return events

    def get_sessions(self, event):
        sessions = []
        for meeting in self.data['Meetings']:
            if meeting['Name'] == event:
                for session in meeting['Sessions']:
                    sessions.append(session['Name'])

        return sessions


def team_colors(year: int) -> dict:
    team_colors = {}

    if year == 2023:
        team_colors = {
            "Red Bull Racing": "#ffe119",
            "Ferrari": "#e6194b",
            "Aston Martin": "#3cb44b",
            "Mercedes": "#00c0bf",
            "Alpine": "#f032e6",
            "Haas F1 Team": "#ffffff",
            "McLaren": "#f58231",
            "Alfa Romeo": "#800000",
            "AlphaTauri": "#dcbeff",
            "Williams": "#4363d8",

            "Red Bull Racing Honda RBPT": "#ffe119",
            "Ferrari": "#e6194b",
            "Aston Martin Aramco Mercedes": "#3cb44b",
            "Mercedes": "#00c0bf",
            "Alpine Renault": "#f032e6",
            "Haas Ferrari": "#ffffff",
            "McLaren Mercedes": "#f58231",
            "Alfa Romeo Ferrari": "#800000",
            "AlphaTauri Honda RBPT": "#dcbeff",
            "Williams Mercedes": "#4363d8",
            "Red Bull": "#ffe119",
            "Alpine F1 Team": "#f032e6",



        }
    if year == 2022:

        team_colors = {
            "Red Bull Racing": "#ffe119",
            "Ferrari": "#e6194b",
            "Aston Martin": "#3cb44b",
            "Mercedes": "#00c0bf",
            "Alpine": "#f032e6",
            "Haas F1 Team": "#ffffff",
            "McLaren": "#f58231",
            "Alfa Romeo": "#800000",
            "AlphaTauri": "#dcbeff",
            "Williams": "#4363d8",

            "Red Bull": "#ffe119",
            "Alpine F1 Team": "#f032e6",


        }

    if year == 2021:

        team_colors = {
            "Red Bull Racing": "#ffe119",
            "Mercedes": "#00c0bf",
            "Ferrari": "#e6194b",
            "Alpine": "#f032e6",
            "McLaren": "#f58231",
            "Alfa Romeo Racing": "#800000",
            "Aston Martin": "#3cb44b",
            "Haas F1 Team": "#ffffff",
            "AlphaTauri": "#dcbeff",
            "Williams": "#4363d8",

            "Red Bull": "#ffe119",
            "Alpine F1 Team": "#f032e6",
            "Alfa Romeo": "#800000",


        }

    if year == 2020:

        team_colors = {
            "Red Bull Racing": "#000099",
            "Renault": "#ffe119",
            "Racing Point": "#f032e6",
            "Mercedes": "#00c0bf",
            "Ferrari": "#e6194b",
            "McLaren": "#f58231",
            "Alfa Romeo Racing": "#800000",
            "Haas F1 Team": "#ffffff",
            "AlphaTauri": "#dcbeff",
            "Williams": "#4363d8",

            "Red Bull": "#000099",
            "Alfa Romeo": "#800000",


        }

    if year == 2019:

        team_colors = {
            "Red Bull Racing": "#000099",
            "Renault": "#ffe119",
            "Racing Point": "#f032e6",
            "Toro Rosso": "#dcbeff",
            "Mercedes": "#00c0bf",
            "Ferrari": "#e6194b",
            "McLaren": "#f58231",
            "Alfa Romeo Racing": "#800000",
            "Haas F1 Team": "#ffffff",
            "Williams": "#4363d8",

            "Red Bull": "#000099",
            "Alfa Romeo": "#800000",


        }

    if year == 2018:

        team_colors = {
            "Red Bull Racing": "#000099",
            "Renault": "#ffe119",
            "Toro Rosso": "#dcbeff",
            "Force India": "#f032e6",
            "Sauber": "#800000",
            "Mercedes": "#00c0bf",
            "Ferrari": "#e6194b",
            "McLaren": "#f58231",
            "Haas F1 Team": "#ffffff",
            "Williams": "#4363d8",

            "Red Bull": "#000099",



        }

    return team_colors


# ---------------------------------------------------------------------------
# Circuit / corner data (corners.json)
# ---------------------------------------------------------------------------
# Same output as the 2026 repository: FastF1 corner geometry, the circuit's
# section breakdown from sections/<circuit>.json, and extra MultiViewer
# circuit fields (marshal lights/sectors, pit loss, track outline, ...).

import logging as _logging
import math as _math
import os as _os

_circuit_logger = _logging.getLogger("circuit")

SECTIONS_DIR = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "sections")
VALID_SECTION_TYPES = {"Straight", "Low", "Medium", "High"}

# Event name -> sections/ file name (without .json). Circuits whose layout
# changed after 2018 have their own "-2018" file; the others share the file
# used by the later seasons. Explicit mapping, no fuzzy matching.
EVENT_SECTIONS_FILE = {
    "Australian Grand Prix": "albert-park-circuit-2018",
    "Bahrain Grand Prix": "bahrain-international-circuit",
    "Chinese Grand Prix": "shanghai-international-circuit",
    "Azerbaijan Grand Prix": "baku-city-circuit",
    "Spanish Grand Prix": "circuit-de-barcelona-catalunya-2018",
    "Monaco Grand Prix": "circuit-de-monaco",
    "Canadian Grand Prix": "canada",
    "French Grand Prix": "circuit-paul-ricard",
    "Austrian Grand Prix": "red-bull-ring",
    "British Grand Prix": "silverstone",
    "German Grand Prix": "hockenheimring",
    "Hungarian Grand Prix": "hungary",
    "Belgian Grand Prix": "circuit-de-spa-francorchamps",
    "Italian Grand Prix": "monza",
    "Singapore Grand Prix": "marina-bay-street-circuit-2018",
    "Russian Grand Prix": "sochi-autodrom",
    "Japanese Grand Prix": "suzuka-circuit",
    "United States Grand Prix": "circuit-of-the-americas",
    "Mexican Grand Prix": "autodrome-hermanos-rodriguez",
    "Brazilian Grand Prix": "interlagos-circuit",
    "Abu Dhabi Grand Prix": "yas-marina-circuit-2018",
}


def _float_or_none(value):
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if _math.isfinite(result) else None


def _int_or_none(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _column(values):
    """Corner column as written by the session scripts: numbers, with
    missing / non-finite values as the string "None"."""
    out = []
    for value in values:
        if isinstance(value, int) and not isinstance(value, bool):
            out.append(value)
        else:
            number = _float_or_none(value)
            out.append("None" if number is None else number)
    return out


def _mv_distance(entry):
    """MultiViewer's own marker distance from the start/finish line, in meters
    (the API's ``length`` is in decimeters)."""
    length = _float_or_none(entry.get("length"))
    return None if length is None else length / 10


def get_mv_circuit_payload(f1session):
    """Raw MultiViewer circuit payload for the session's circuit (served from
    FastF1's HTTP cache). Returns None if the request fails."""
    try:
        from fastf1.mvapi.api import get_circuit

        circuit_key = f1session.session_info["Meeting"]["Circuit"]["Key"]
        return get_circuit(year=f1session.event.year, circuit_key=circuit_key)
    except Exception as e:
        _circuit_logger.warning(f"Could not fetch MultiViewer circuit data: {e}")
        return None


def _marker_columns(prefix, entries, telemetry_distances):
    mv_distances = [_mv_distance(e) for e in entries]
    return {
        f"{prefix}Number": [_int_or_none(e.get("number")) for e in entries],
        f"{prefix}X": [
            _float_or_none((e.get("trackPosition") or {}).get("x")) for e in entries
        ],
        f"{prefix}Y": [
            _float_or_none((e.get("trackPosition") or {}).get("y")) for e in entries
        ],
        f"{prefix}Angle": [_float_or_none(e.get("angle")) for e in entries],
        f"{prefix}Distance": (
            telemetry_distances if telemetry_distances is not None else mv_distances
        ),
        f"{prefix}MVDistance": mv_distances,
    }


def build_circuit_details(payload, circuit_info=None):
    """Extra corners.json fields from the raw MultiViewer circuit payload.

    Per-corner columns are aligned with ``CornerNumber``. ``circuit_info`` is
    the FastF1 CircuitInfo whose marshal ``Distance`` values were computed
    from the reference lap's telemetry; without it marshal distances fall
    back to MultiViewer's own distance.
    """
    payload = payload or {}
    corners = payload.get("corners") or []
    letters = [str(c.get("letter") or "") for c in corners]
    pit_loss = payload.get("pitLoss") or {}
    lap = payload.get("candidateLap") or {}

    def telemetry_distances(df):
        if df is None:
            return None
        values = [_float_or_none(v) for v in df["Distance"]]
        return None if all(v is None for v in values) else values

    lights_df = circuit_info.marshal_lights if circuit_info is not None else None
    sectors_df = circuit_info.marshal_sectors if circuit_info is not None else None

    return {
        "CornerLetter": letters,
        "CornerLabel": [
            f"{c.get('number', '')}{letter}" for c, letter in zip(corners, letters)
        ],
        "MVDistance": [_mv_distance(c) for c in corners],
        **_marker_columns(
            "MarshalLight", payload.get("marshalLights") or [],
            telemetry_distances(lights_df),
        ),
        **_marker_columns(
            "MarshalSector", payload.get("marshalSectors") or [],
            telemetry_distances(sectors_df),
        ),
        "CircuitKey": _int_or_none(payload.get("circuitKey")),
        "CircuitName": payload.get("circuitName"),
        "Location": payload.get("location"),
        "CountryName": payload.get("countryName"),
        "CountryKey": _int_or_none(payload.get("countryKey")),
        "CountryIocCode": payload.get("countryIocCode"),
        "PitLossNormal": _float_or_none(pit_loss.get("normal")),
        "PitLossSC": _float_or_none(pit_loss.get("sc")),
        "PitLossVSC": _float_or_none(pit_loss.get("vsc")),
        "LayoutYear": _int_or_none(payload.get("year")),
        "LayoutRound": _int_or_none(payload.get("round")),
        "LayoutRaceDate": payload.get("raceDate"),
        "LayoutMeetingKey": _int_or_none(payload.get("meetingKey")),
        "LayoutMeetingName": payload.get("meetingName"),
        "LayoutMeetingOfficialName": payload.get("meetingOfficialName"),
        "LayoutLapDriverNumber": lap.get("driverNumber"),
        "LayoutLapNumber": _int_or_none(lap.get("lapNumber")),
        "LayoutLapSession": lap.get("session"),
        "LayoutLapTime": _float_or_none(lap.get("lapTime")),
        "LayoutLapStartDate": lap.get("lapStartDate"),
        "LayoutLapStartSessionTime": _float_or_none(lap.get("lapStartSessionTime")),
        "LayoutLapSessionStartTime": _float_or_none(lap.get("sessionStartTime")),
        "TrackX": list(payload.get("x") or []),
        "TrackY": list(payload.get("y") or []),
        "TrackTime": list(payload.get("trackPositionTime") or []),
        "MiniSectorIndex": list(payload.get("miniSectorsIndexes") or []),
    }


def parse_circuit_sections(raw):
    """Validate raw section rows [type, start_percent, end_percent]."""
    if not isinstance(raw, list) or not raw:
        raise ValueError("must be a non-empty list of section rows")
    rows = []
    for entry in raw:
        if isinstance(entry, dict):
            section_type = entry.get("Type") or entry.get("type")
            start = entry.get("StartPercent", entry.get("start"))
            end = entry.get("EndPercent", entry.get("end"))
        else:
            section_type, start, end = entry[0], entry[1], entry[2]
        section_type = str(section_type).strip().capitalize()
        if section_type not in VALID_SECTION_TYPES:
            raise ValueError(f"invalid section type {section_type!r}")
        start, end = float(start), float(end)
        if not 0.0 <= start < end <= 100.0:
            raise ValueError(f"invalid section bounds {start}-{end}")
        rows.append((section_type, start, end))
    return rows


def load_circuit_sections(event_name):
    """Section rows for the event's circuit, or None if it has no file."""
    stem = EVENT_SECTIONS_FILE.get(event_name)
    if stem is None:
        return None
    path = _os.path.join(SECTIONS_DIR, f"{stem}.json")
    try:
        with open(path, encoding="utf-8") as f:
            return parse_circuit_sections(json.load(f))
    except Exception as e:
        _circuit_logger.error(f"Error loading circuit sections from {path}: {e}")
        return None


def reference_lap_distance(f1session):
    """Total distance (m) of the session's fastest lap, the reference lap.

    Falls back to car data alone (distance integrated from speed) for 2018
    sessions whose position feed is missing from the archive.
    """
    try:
        fastest_lap = f1session.laps.pick_fastest()
        if fastest_lap is None:
            return None
    except Exception:
        return None
    for getter in (
        lambda: fastest_lap.get_telemetry(),
        lambda: fastest_lap.get_car_data().add_distance(),
    ):
        try:
            telemetry = getter()
            if telemetry is not None and not telemetry.empty:
                distance = float(telemetry["Distance"].max())
                if distance > 0:
                    return distance
        except Exception:
            continue
    return None


def _section_for_distance(distance, section_rows, total_distance):
    if not section_rows or total_distance is None:
        return None
    distance = _float_or_none(distance)
    if distance is None:
        return None
    percent = distance / total_distance * 100.0
    for index, (section_type, start, end) in enumerate(section_rows):
        if start <= percent < end:
            return section_type
        if index == len(section_rows) - 1 and percent >= end:
            return section_type
    return None


def add_sections_to_corner_info(corner_info, section_rows, total_distance):
    """Add the section breakdown as parallel column lists; distances and the
    per-corner classification use the reference lap's total distance."""
    section_rows = section_rows or []
    corner_info["Section"] = [
        _section_for_distance(d, section_rows, total_distance)
        for d in corner_info.get("Distance") or []
    ]
    corner_info["SectionType"] = [row[0] for row in section_rows]
    corner_info["SectionStartPercent"] = [row[1] for row in section_rows]
    corner_info["SectionEndPercent"] = [row[2] for row in section_rows]
    if section_rows and total_distance is not None:
        corner_info["SectionStartDistance"] = [
            row[1] / 100.0 * total_distance for row in section_rows]
        corner_info["SectionEndDistance"] = [
            row[2] / 100.0 * total_distance for row in section_rows]
    else:
        corner_info["SectionStartDistance"] = [None] * len(section_rows)
        corner_info["SectionEndDistance"] = [None] * len(section_rows)


REFERENCE_SESSION_ORDER = ["Qualifying", "Race", "Practice 3", "Practice 2", "Practice 1"]


def _corner_info(f1session, event_name):
    """Returns (payload or None, complete). ``complete`` is False when the
    corner distances or the reference lap distance could not be computed
    from this session's own telemetry."""
    section_rows = load_circuit_sections(event_name)
    total_distance = reference_lap_distance(f1session)
    payload = get_mv_circuit_payload(f1session)

    circuit_info = None
    try:
        circuit_info = f1session.get_circuit_info()
        distances = [_float_or_none(v) for v in circuit_info.corners["Distance"]]
        if all(v is None for v in distances):
            circuit_info = None
    except Exception as e:
        _circuit_logger.info(
            f"FastF1 circuit info unavailable for {event_name} "
            f"{f1session.name}: {e}")
        circuit_info = None

    if circuit_info is not None:
        corners = circuit_info.corners
        result = {
            "CornerNumber": _column(corners["Number"].tolist()),
            "X": _column(corners["X"].tolist()),
            "Y": _column(corners["Y"].tolist()),
            "Angle": _column(corners["Angle"].tolist()),
            "Distance": _column(corners["Distance"].tolist()),
            "Rotation": _float_or_none(circuit_info.rotation),
        }
    elif payload and payload.get("corners"):
        corners = payload["corners"]
        result = {
            "CornerNumber": [_int_or_none(c.get("number")) for c in corners],
            "X": _column([(c.get("trackPosition") or {}).get("x") for c in corners]),
            "Y": _column([(c.get("trackPosition") or {}).get("y") for c in corners]),
            "Angle": _column([c.get("angle") for c in corners]),
            "Distance": _column([_mv_distance(c) for c in corners]),
            "Rotation": _float_or_none(payload.get("rotation")),
        }
    else:
        return None, False

    add_sections_to_corner_info(result, section_rows, total_distance)
    result.update(build_circuit_details(payload, circuit_info))
    return result, circuit_info is not None and total_distance is not None


def session_corner_info(f1session, event_name, allow_reference_session=True):
    """Build the corners.json payload for a loaded FastF1 session.

    Corner and marker distances come from FastF1's ``add_marker_distance`` on
    the session's fastest lap, and section distances from that lap's total
    distance. A few 2018 sessions lack the position and/or car data feed in
    the F1 archive, so neither can be computed from them. Those sessions
    reuse the result of another session of the same event (Qualifying first,
    see REFERENCE_SESSION_ORDER); the circuit is the same, only the reference
    lap differs. As a last resort the corners keep MultiViewer's own
    distances and the section distances are None.
    """
    result, complete = _corner_info(f1session, event_name)
    if complete or not allow_reference_session:
        return result

    import fastf1

    for name in REFERENCE_SESSION_ORDER:
        if name == f1session.name:
            continue
        try:
            ref = fastf1.get_session(f1session.event.year, event_name, name)
            ref.load(laps=True, telemetry=True, weather=False, messages=False)
            ref_result, ref_complete = _corner_info(ref, event_name)
        except Exception as e:
            _circuit_logger.info(f"Reference session {event_name} {name} unusable: {e}")
            continue
        if ref_complete:
            _circuit_logger.info(
                f"{event_name} {f1session.name}: no usable telemetry for corner "
                f"distances, using the {name} reference lap")
            return ref_result
    return result
