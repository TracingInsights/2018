

This guide walks through every field found in the TracingInsights GitHub telemetry data repositories and their JSON structures. Each one is clearly explained and expanded with practical context, making it easy to understand even if you're completely new to Formula 1 data analysis.

A machine-readable version of this reference is available at [`data_dictionary.json`](data_dictionary.json).

This copy describes the **2018 season**. The file formats are the same as in the 2023+ repositories; the differences that matter for 2018 are called out below and summarised in [Known Gaps in the 2018 Data](#known-gaps-in-the-2018-data).

## 🛠️ How This Data Is Generated

| Script | Primary Output | Extra Session Files | Notes |
|---|---|---|---|
| `telFP1.py`, `telFP2.py`, `telFP3.py`, `telQ.py`, `telR.py` | Per-driver `laptimes.json` and per-lap `{lap}_tel.json` telemetry | `weather.json`, `rcm.json`, `drivers.json`, `corners.json` | Full telemetry extraction, one script per session type (`telSQ.py`/`telSR.py` exist for parity with later seasons; 2018 had no sprints). Falls back to car data alone for laps without position data. |
| `LapTimes.py` | Per-driver `laptimes.json` only | None | Lap-time-only extraction; enriches Race laps with official Ergast/Jolpica lap times and positions and adds qualifying segments (`qs`). OpenF1 mini-sectors (`ms1`, `ms2`, `ms3`) are always `"None"` for 2018 because OpenF1 has no data before 2023. |
| `SessionLapTimes.py` | `session_laptimes.json` | None | Concatenates every driver's `laptimes.json` of a session into one file. |
| `corners.py` | `corners.json` | None | Regenerates `corners.json` for every session (corner geometry, track sections, MultiViewer circuit details). The telemetry scripts use the same code (`utils.session_corner_info`). |
| `team_radio.py` | Per-driver `radio/*.mp3` | `team_radio.json` | Downloads the broadcast team radio clips of every session from the F1 live timing archive. |
| `download_images.py` | `images/` | `images/manifest.json` | Official driver and car images, see the README. |

**Data sources:**
- **FastF1 (>= 3.9.0a0):** base lap timing, telemetry, weather, race control messages, circuit info, driver info.
- **F1 live timing archive:** the raw feeds behind FastF1, and the source of the team radio clips (`TeamRadio.jsonStream`). Since October 2026 the archive requires an F1 TV subscription token, see [Authentication](#-authentication).
- **Ergast/Jolpica:** official Race lap times and positions (used by `LapTimes.py` to overwrite FastF1 Race `LapTime` and `Position`).
- **MultiViewer API:** circuit corner geometry, marshal lights/sectors, pit loss and track outline. MultiViewer has 2018 layouts for 11 of the 21 circuits; the other 10 (Albert Park, Red Bull Ring, Baku, Bahrain, Silverstone, Montréal, Paul Ricard, Hockenheim, Monaco, Barcelona) use its 2019 data, with the same layout as in 2018 (see `LayoutYear`).
- **OpenF1:** not used for 2018, it only covers 2023 onwards.

### 🔑 Authentication

On 15 October 2026 F1 started requiring authentication for the live timing archive (`livetiming.formula1.com/static/...` answers `401` otherwise; see [FastF1 issue #978](https://github.com/theOehrly/Fast-F1/issues/978)). FastF1 3.9.0a0 adds support for an F1 TV token, so every script here needs:

- `fastf1==3.9.0a0` (pinned in `requirements.txt`; it is a pre-release, so it must be pinned explicitly).
- A valid token in `~/.local/share/fastf1/f1auth_token.json`. Create it with `python -m fastf1 auth f1tv --authenticate` (F1 TV Access or higher) and check it with `python -m fastf1 auth f1tv --status`. Tokens expire after a few days; FastF1 signs in again automatically when `F1_USERNAME` and `F1_PASSWORD` are set.
- In GitHub Actions, the `.github/actions/f1-auth` step restores the token from the `F1AUTH_TOKEN_JSON` secret and renews it with the `F1_USERNAME` / `F1_PASSWORD` secrets. The token is never printed.

Data already in this repository is unaffected; only re-extraction needs the token.

---

## Known Gaps in the 2018 Data

Some 2018 sessions are incomplete **in the official F1 archive itself** (the feed files do not exist there), so no tool can recover them:

| Session | Car data (`CarData.z`) | Position data (`Position.z`) | Telemetry in this repo |
|---|---|---|---|
| Australian Grand Prix – Practice 1 | ✅ | ❌ | Car channels only (see below) |
| Australian Grand Prix – Practice 2 | ✅ | ❌ (12 stationary samples) | Car channels only |
| Australian Grand Prix – Race | ✅ | ❌ | Car channels only |
| Bahrain Grand Prix – Race | ❌ | ❌ | None (lap times, weather and race control messages are complete) |
| Chinese Grand Prix – Practice 2 | ❌ | ✅ | None: without car data there is no speed, throttle or distance |
| Hungarian Grand Prix – Practice 1 | ❌ | ❌ | None |
| Hungarian Grand Prix – Practice 2 | ❌ | ❌ | None |
| Mexican Grand Prix – Practice 1 | ❌ | ✅ | None: without car data there is no speed, throttle or distance |

**Car channels only** means the `{lap}_tel.json` files have `time`, `rpm`, `speed`, `gear`, `throttle`, `brake`, `drs`, `distance`, `rel_distance` and `acc_x`, while `x`, `y`, `z`, `acc_y` and `acc_z` (which need the track position) are `"None"`. `DriverAhead`/`DistanceToDriverAhead` are filled where FastF1 can compute them from car data and `"None"` otherwise. Distance is integrated from speed, exactly as for the other sessions.

For sessions without usable telemetry, `corners.json` uses the reference (fastest) lap of the event's Qualifying session for corner, marshal and section distances; the circuit geometry is identical. This applies to the eight sessions above and to the Italian Grand Prix – Race.

**Italian Grand Prix – Race:** the archive data is complete, but FastF1 3.9.0a0 fails to process its lap timing (`IndexError` in `__fix_tyre_info`). The data in this repository was extracted before and is unaffected; re-extracting this one session has to wait for a FastF1 fix.

All sessions have team radio except Austrian Grand Prix – Practice 2, which has no radio feed in the archive.

---

## 📍 WEATHER DATA (`weather.json`)

Environmental conditions recorded approximately once per minute during the session.

| Abbreviation | Full Name | Description | Unit |
|---|---|---|---|
| **wT** | Time | Session time when this weather sample was recorded from the start of session | seconds |
| **wAT** | Air Temperature | Ambient air temperature around the track | °C (Celsius) |
| **wH** | Humidity | Relative humidity of the air | % (percentage) |
| **wP** | Pressure | Atmospheric air pressure | mbar (millibars) |
| **wR** | Rainfall | Boolean flag indicating whether it was raining at this moment | Boolean (`true`/`false`) |
| **wTT** | Track Temperature | Temperature of the asphalt surface | °C (Celsius) |
| **wWD** | Wind Direction | Direction the wind is coming from, measured as compass bearing | ° (degrees, 0-359) |
| **wWS** | Wind Speed | How fast the wind is blowing | m/s (meters per second) |

### Why Weather Matters in F1
Weather affects lap times dramatically. Cold air reduces engine power, hot tracks reduce tire grip, rain changes braking distances. Wind direction affects DRS (Drag Reduction System) effectiveness and how the car handles in turns.

---

## 📋 RACE CONTROL MESSAGES (`rcm.json`)

Messages sent by Race Control (the officials) to teams about track status, penalties, and incidents.

| Abbreviation | Full Name | Description | Values |
|---|---|---|---|
| **time** | Time | Session time when this message was issued | Time |
| **cat** | Category | Type of message being sent | "Other", "Flag", "Drs", "CarEvent" |
| **msg** | Message | Human-readable description of the event | Examples: "Yellow Flag", "DRS Enabled", "Unsafe Release" |
| **status** | Status | Additional context about the message state | Examples: "DISABLED", "ENABLED", depends on category |
| **flag** | Flag | Type of flag being waved (if applicable) | "GREEN", "RED", "YELLOW", "CLEAR", "CHEQUERED" |
| **scope** | Scope | How wide the impact of this message is | "Track" (entire track), "Sector" (one of 3 sectors), "Driver" (specific driver) |
| **sector** | Sector | Which mini sector is affected (if scope is "Sector") There are 3 sectors, each divided into 8 mini sectors | 1-24 |
| **dNum** | Driver Number / Racing Number | The driver's car number affected by the message (if scope is "Driver") | String: "1", "44", "63", etc. |
| **lap** | Lap | Which lap number this message refers to | Integer: lap number |

### What This Means
When a yellow flag is deployed due to debris in Sector 2, you might see: `{cat: "Flag", msg: "Yellow", flag: "YELLOW", scope: "Sector", sector: 2}`. This tells teams drivers must slow down in that sector.

---

## 🎯 TELEMETRY DATA (`tel.json`)

Detailed second-by-second (actually 3.7 Hz sampling, ~270ms intervals) data from the car's sensors and systems.

A JSON Schema for validating these files is available at [`schemas/telemetry.schema.json`](schemas/telemetry.schema.json).

### Basic Car Metrics
| Abbreviation | Full Name | Description | Unit | Notes |
|---|---|---|---|---|
| **time** | Time | Time when this data sample was recorded from start of the lap | seconds |  |
| **rpm** | Revolutions Per Minute | Engine rotations per minute | RPM | Higher on straights, lower in corners |
| **speed** | Speed | How fast the car is traveling | km/h | Derived from GPS/telemetry sources |
| **gear** | Gear | Current gear the car is in | 1-8 | F1 uses 8-speed gearboxes |
| **throttle** | Throttle Position | How much the driver is pressing the throttle pedal | 0-100% | 0% = fully released, 100% = floored |
| **brake** | Brake | Whether brakes are being applied | Boolean (0/1) | Binary: either braking or not |
| **drs** | Drag Reduction System | Status of DRS (rear wing flap that reduces drag). The raw FastF1 value is mapped to a binary open/closed state. | 0 or 1 | 0 = Off/closed; 1 = open. Raw FastF1 DRS values of `10`, `12`, or `14` are treated as open. |
| **distance** | Distance | Total distance driven since start of lap | meters | Increases monotonically (always increasing) |
| **rel_distance** | Relative Distance | Normalized distance along the lap, where 0.0 is the first sample and 1.0 is the last sample. | unitless (0.0–1.0) | Useful for aligning telemetry across different laps. |

### Driver and Car Ahead Information
| Abbreviation | Full Name | Description | Type |
|---|---|---|---|
| **DriverAhead** | Driver Ahead | The car number of the driver directly ahead in the race order | String or None |
| **DistanceToDriverAhead** | Distance To Driver Ahead | How far behind the next car is | meters |

### Acceleration Vectors (G-Forces)
The car experiences forces in three directions simultaneously. These are **computed by the extraction script** using gradient analysis of position, speed, and distance data. **These are NOT raw IMU sensor values**—they are mathematically derived and heavily processed.

| Abbreviation | Full Name | Axis Direction | Computation Formula | Outlier Handling | Smoothing |
|---|---|---|---|---|---|
| `acc_x` | Longitudinal Acceleration | Forward/backward (along track) | `ax = gradient(v_ms) / gradient(time)` where `v_ms = speed / 3.6` | If `ax > 25 m/s²` (one-sided, positive only), value is replaced with previous sample's value. Boundary samples (first/last) are excluded. | 3-point moving average |
| `acc_y` | Lateral Acceleration | Side-to-side (horizontal) | `ay = v² × C` where `C = dθ / (ds + 0.0001)`, `θ = arctan2(dy, dx)`, phase-unwrapped | **Stage 1 (intermediate):** if `\|dθ\| > 0.5 rad/sample`, replace with previous value before computing C and ay. **Stage 2:** hard-zero if `\|ay\| > 150 m/s²` (~15G) | 9-point moving average |
| `acc_z` | Vertical Acceleration | Up/down (elevation changes) | `az = v² × C_z` where `C_z = dθ_z / (ds + 0.0001)`, `θ_z = arctan2(dz, dx)`, phase-unwrapped | **Stage 1 (intermediate):** if `\|dθ_z\| > 0.5 rad/sample`, replace with previous value. **Stage 2:** hard-zero if `\|az\| > 150 m/s²` (~15G) | 9-point moving average |

### Position Data (3D Coordinates)
| Abbreviation | Full Name | Description | Unit | Details |
|---|---|---|---|---|
| **x** | X Position | Horizontal position on the track (left-right) | meters | Interpolated from GPS |
| **y** | Y Position | Horizontal position on the track (forward-backward) | meters | Interpolated from GPS |
| **z** | Z Position | Vertical height above track surface | meters | Curbs, jumps, and elevation changes |

**Note**: Position data is interpolated (estimated between actual measurements) to align with the higher-frequency car data. The car data comes at ~240ms intervals, position data at ~220ms, so they need to be matched up.

### Other Telemetry Fields
| Abbreviation | Full Name | Description |
|---|---|---|
| **dataKey** | Data Key | Unique identifier that links this telemetry data to a specific driver and lap |

This is of the format - "Year-EventName-Session-Driver 3 letter code-Lap Number"
eg. "2018-Monaco Grand Prix-Race-HAM-9"


---

## 👤 DRIVER DATA (`drivers.json`)

Static information about each driver that doesn't change during a session.

| Abbreviation | Full Name | Description | Type |
|---|---|---|---|
| **driver** | Driver (ID) | Unique 3 letter driver identifier | String: "VER" |
| **team** | Team | Team name the driver is racing for | String: "Red Bull Racing", "Ferrari", etc. |
| **dn** | Driver Number | The number on the car | String: "44" |
| **fn** | First Name | Driver's first name | String: "Lewis", "Max", "Kimi" |
| **ln** | Last Name | Driver's last name | String: "Hamilton", "Verstappen", "Räikkönen" |
| **tc** | Team Color | Official team color in hexadecimal format | Hex string: "00D2BE" (Mercedes), "DC0000" (Ferrari) |
| **url** | Headshot URL | Web link to the driver's official headshot photo. Always `"None"` for 2018: the live timing feed did not publish headshots yet. | URL string or "None" |

Official driver and car images for every 2018 driver/team pairing are stored under `images/`; see the README for the layout and sources. `images/manifest.json` lists the pixel size and source URL of every file.



## ⏱️ LAP TIMES DATA (`laptimes.json`)

Comprehensive timing and performance information for each completed lap.

### Core Timing Information
| Abbreviation | Full Name | Description | Unit | Notes |
|---|---|---|---|---|
| **time** | Lap Time | The actual lap time for this lap |  Seconds | For Race sessions this is overwritten with the official Ergast/Jolpica lap time when available. |
| **lap** | Lap Number | Which lap this is (1st, 2nd, 3rd, etc.) | Integer | Counts from 1 |
| **sesT** | Session Time | When this lap ended relative to session start |  Seconds |  |
| **lST** | Lap Start Time | When this lap started relative to session start |  Seconds | Lap ended at "sesT", started at "lST" |
| **lSD** | Lap Start Date | Calendar date/timestamp when lap started | Date string | Useful for multi-day sessions  |

### Sector Times (Track Divided into 3 Sections)
The track is divided into 3 sectors. Sector times help identify where a driver gained or lost time.

| Abbreviation | Full Name | Description | Notes |
|---|---|---|---|
| **s1** | Sector 1 Time | Time to complete first section of track |  Seconds |
| **s2** | Sector 2 Time | Time to complete second section of track |  Seconds |
| **s3** | Sector 3 Time | Time to complete final section of track |  Seconds |
| **s1T** | Sector 1 Session Time | Session time when the Sector 1 time was set relative to session start |  Seconds |
| **s2T** | Sector 2 Session Time | Session time when the Sector 2 time was set relative to session start |  Seconds |
| **s3T** | Sector 3 Session Time | Session time when the Sector 3 time was set relative to session start |  Seconds |



### Speed Trap Data (Measured at Fixed Points)
Modern F1 tracks have speed guns that measure top speed at specific locations:

| Abbreviation | Full Name | Description | Unit |
|---|---|---|---|
| **vi1** | Speed @ Intermediate Point 1 | Top speed measured at speed trap in Sector 1 | km/h |
| **vi2** | Speed @ Intermediate Point 2 | Top speed measured at speed trap in Sector 2 | km/h |
| **vfl** | Speed @ Finish Line | Top speed measured at the finish line | km/h |
| **vst** | Speed @ Longest Straight | Top speed measured on the longest straight | km/h |



### Tire Information
| Abbreviation | Full Name | Description | Type | Values |
|---|---|---|---|---|
| **compound** | Tire Compound | The type of tire being used | String | "SOFT", "MEDIUM", "HARD", "INTERMEDIATE", "WET", "UNKNOWN" |
| **life** | Tire Life | Laps driven on this tire (includes laps in other sessions for used sets of tires) | Integer (laps) |  |
| **fresh** | Fresh Tire | Was this a new (fresh) tire when fitted? | Boolean | `true` = new tire, `false` = used tire. Tyre had TyreLife=0 at stint start, i.e. was a new tire |
| **stint** | Stint Number | How many pit stops has this driver made | Integer | First stint = 1, after 1st pit stop = 2, etc. |

### Mini-Sector Segment Times (OpenF1)
Encoded strings showing per-mini-sector colour/segment classification for each sector. Only available when OpenF1 data can be matched to the session. **OpenF1 has no data before 2023, so these fields are always `"None"` in the 2018 files**; they are kept so the format matches the later seasons.

| Abbreviation | Full Name | Description | Values |
|---|---|---|---|
| **ms1** | Mini-Sector Sectors 1 | Encoded mini-sector classifications for Sector 1 | String of digits, e.g. `"01331111"` |
| **ms2** | Mini-Sector Sectors 2 | Encoded mini-sector classifications for Sector 2 | String of digits |
| **ms3** | Mini-Sector Sectors 3 | Encoded mini-sector classifications for Sector 3 | String of digits |

Each character is one mini-sector and is encoded using the following colour map:

| Encoded Digit | Meaning |
|---|---|
| `0` | Yellow |
| `1` | Green |
| `2` | Unknown |
| `3` | Purple |
| `4` | Unknown |
| `5` | Pitlane |
| `6` | Unknown |
| `7` | Not Available |

### Qualifying Segment
| Abbreviation | Full Name | Description | Values |
|---|---|---|---|
| **qs** | Qualifying Segment | Which qualifying segment this lap belongs to (Qualifying only; 2018 had no sprints) | `"Q1"`, `"Q2"`, `"Q3"` |


### Position and Status
| Abbreviation | Full Name | Description | Type |
|---|---|---|---|
| **pos** | Position | Driver's position in the race/sprint at the end of this lap. Position of the driver at the end of each lap. This value is "None" for FP1, FP2, FP3 and Qualifying as well as for crash laps. For Race sessions this may be overwritten with the Ergast/Jolpica position when available. | Integer: 1-20 |
| **status** | Track Status | A string that contains track status numbers for all track status that occurred during this lap.  | String: "1", "216" |
| **pb** | Personal Best | Indicates whether this lap is the official personal best lap of a driver. If any lap of a driver is quicker than their respective personal best lap, this means that the quicker lap is invalid and not counted. For example, this can happen if the track limits were exceeded. | Boolean (`true`/`false`) |

### Pit Stop Information
If a driver pitted during this lap, it was either an **in-lap** (driving into pits) or **out-lap** (driving out of pits):

| Abbreviation | Full Name | Description | Unit | Notes |
|---|---|---|---|---|
| **pin** | Pit In Time | When the driver entered the pit lane relative to session start |  Seconds | "None" if this wasn't an in-lap |
| **pout** | Pit Out Time | When the driver exited the pit lane relative to session start | Seconds | "None" if this wasn't an out-lap |



### Data Quality and Accuracy
| Abbreviation | Full Name | Description | Type | Notes |
|---|---|---|---|---|
| **iacc** | Is Accurate | Is this lap timing data considered accurate? | Boolean | Indicates that the lap start and end time are synced correctly with other laps. Do not confuse this with the accuracy of the lap time or sector times. They are always considered to be accurate if they exist! If this value is `true`, the lap has passed as basic accuracy check for timing data. This does not guarantee accuracy but laps marked as inaccurate need to be handled with caution. They might contain errors which can not be spotted easily. |
| **ff1G** | FastF1 Generated | Indicates that this lap was added by FastF1. Such a lap will generally have very limited information available and information is partly interpolated or based on reasonable assumptions. Cases were this is used are, for example, when a partial last lap is added for drivers that retired on track. | Boolean | `true` means some missing data was filled in |
| **del** | Deleted | Indicates that a lap was deleted by the stewards, for example because of a track limits violation. | Boolean |  |
| **delR** | Deleted Reason | Gives the reason for a lap time deletion.| String |  |

### Driver/Team Reference
| Abbreviation | Full Name | Type | Purpose |
|---|---|---|---|
| **drv** | Driver | String | Driver identifier/code. eg "LEC" |
| **dNum** | Driver Number | String | Car number for cross-referencing eg. "1" |
| **team** | Team | String | Team name eg. "Ferrari" |

### Per-Lap Weather
When weather data can be matched to individual laps, the following fields are appended to `laptimes.json`. These use the same abbreviations as `weather.json`.

| Abbreviation | Full Name | Description | Unit |
|---|---|---|---|
| **wT** | Time | Session time when this weather sample was recorded | seconds |
| **wAT** | Air Temperature | Ambient air temperature around the track | °C |
| **wH** | Humidity | Relative humidity of the air | % |
| **wP** | Pressure | Atmospheric air pressure | mbar |
| **wR** | Rainfall | Boolean flag indicating whether it was raining | Boolean (`true`/`false`) |
| **wTT** | Track Temperature | Temperature of the asphalt surface | °C |
| **wWD** | Wind Direction | Direction the wind is coming from, measured as compass bearing | ° (0-359) |
| **wWS** | Wind Speed | How fast the wind is blowing | m/s |

### Track Status Reference
| Status Code | Status Name                       | Description                                                                                                                                                                              | Typical When It Appears                                                                            | Notes                                                                                                                                                            |
| ----------- | --------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `'1'`       | Track Clear                       | Indicates normal racing conditions with no restrictions. The circuit is considered safe for full-speed racing.                                                                           | At the start of a session, after incidents are cleared, or when other track control statuses end.  | Often used as a reset state after other flags or control measures.                                                                                               |
| `'2'`       | Yellow Flag                       | Warns drivers of a hazard on the track (accident, debris, stopped car, etc.). Drivers must slow down and overtaking is prohibited in affected sectors.                                   | During incidents where marshals or recovery vehicles may be near the track.                        | Sector-level information may not always be specified in this status, meaning the exact affected sectors can be unknown in the data feed.                         |
| `'3'`       | Unknown / Unused                  | A status code listed in the system but rarely or never observed in real telemetry or timing data.                                                                                        | Not typically seen in real race data.                                                              | Likely reserved for a future state, legacy compatibility, or internal system use. In many datasets it appears unused.                                            |
| `'4'`       | Safety Car                        | A physical safety car is deployed on track to control the pace while marshals clear hazards or debris. Drivers must follow the safety car at reduced speed and overtaking is restricted. | Major accidents, heavy debris, or dangerous track conditions requiring neutralization of the race. | Race control manages field order behind the safety car. Lapped cars may be allowed to overtake depending on regulations.                                         |
| `'5'`       | Red Flag                          | The session or race is stopped due to unsafe conditions (serious accident, barrier damage, severe weather, etc.). Cars return to the pit lane or stop as directed.                       | Major incidents or conditions where continuing even behind a safety car is unsafe.                 | Timing may be paused depending on session type. Restart procedures vary by race regulations.                                                                     |
| `'6'`       | Virtual Safety Car (VSC) Deployed | A neutralization procedure where drivers must follow a controlled speed delta instead of following a physical safety car.                                                                | Smaller incidents where marshals need time on track but a full safety car is unnecessary.          | Drivers maintain a regulated pace via dashboard delta timing rather than forming a queue behind a safety car.                                                    |
| `'7'`       | Virtual Safety Car Ending         | Signals that the Virtual Safety Car period is about to end and racing will resume shortly.                                                                                               | Immediately before the VSC period concludes.                                                       | Drivers see the “VSC ending” notification on steering wheels and broadcast graphics. Status `'1'` will follow to confirm the return to normal racing conditions. |

---

## 🎙️ TEAM RADIO (`team_radio.json`)

Index of the team radio messages broadcast during the session, sorted by time. For 2018 the clips come straight from the F1 live timing archive (`TeamRadio.jsonStream` of each session), downloaded by `team_radio.py`. The audio files themselves are stored at `<driver>/radio/<file>.mp3` inside the session folder, using the original file name from the archive (`LEWHAM01_44_20180408_174440.mp3` = first three letters of the first and last name, number, local date, local time).

| Abbreviation | Full Name | Description | Type |
|---|---|---|---|
| **drv** | Driver | 3 letter driver identifier; matches the driver folder name | String: "HAM" |
| **dNum** | Driver Number | The number on the car | String: "44" |
| **date** | Date | UTC timestamp of the radio message, as recorded in the live timing archive | ISO 8601 string |
| **file** | File | Path of the MP3 relative to the session folder; `"None"` if the download failed | String: "HAM/radio/LEWHAM01_44_20180408_174440.mp3" |
| **url** | Recording URL | Original recording on `livetiming.formula1.com` | URL string |

Only the clips F1 chose to broadcast are published, so this is a selection of messages, not the full radio log. Austrian Grand Prix – Practice 2 has no clips at all.

---

## 🏁 CIRCUIT/CORNER DATA (`corners.json`)

Information about the physical corners of the racetrack layout.

| Abbreviation | Full Name | Description | Unit | Purpose |
|---|---|---|---|---|
| **CornerNumber** | Corner Number | Sequential number of this corner | Integer: 1+ | Identifies which corner (1st, 2nd, 3rd, etc.) |
| **X** | X Coordinate | Horizontal position of the corner on the track map |  meter |  |
| **Y** | Y Coordinate | Horizontal position of the corner on the track map |  meter |  |
| **Angle** | Angle | is an angle in degrees, used to visually offset the marker’s placement on a track map in a logical direction (usually orthogonal to the track). | ° (degrees) |  |
| **Distance** | Distance | Location of the marker as a distance from the start/finish line, computed from the session's fastest lap (or the event's Qualifying fastest lap for sessions without position data, see Known Gaps). | meter | Position relative to start/finish |
| **Section** | Corner Section Classification | The track section this corner is located in: `"Straight"`, `"Low"`, `"Medium"`, or `"High"` (low/medium/high speed). Derived from the circuit's section breakdown (`sections/<circuit>.json`) by converting the corner's `Distance` to a percentage of the reference (fastest) lap's total lap distance. `null` if no section breakdown exists for this circuit. | Category or None | Classifies corners by the speed regime of the track they sit on |
| **Rotation** | Rotation | Rotation of the circuit in degrees. This can be used to rotate the coordinate system of the telemetry (position) data to match the orientation of the official track map. | Degrees or None |  |

### Track Sections (`Section*` fields)

The section breakdown of the lap: how the circuit is divided into straights and low/medium/high-speed stretches, as a percentage of total lap distance. Source: `sections/<circuit>.json`, mapped to each event in `EVENT_SECTIONS_FILE` in `utils.py`. The percentage bands are converted to absolute distances using the reference (fastest) lap's total lap distance.

Each section band has five attributes, stored as parallel column lists with one entry per band (`SectionType`, `SectionStartPercent`, `SectionEndPercent`, `SectionStartDistance`, `SectionEndDistance`), alongside the per-corner `Section` array (aligned with `CornerNumber`):

| Field | Description | Unit |
| --- | --- | --- |
| **Type** | Section type: `"Straight"`, `"Low"`, `"Medium"`, or `"High"` (low/medium/high speed) | Category |
| **StartPercent** | Start of the section as a percentage of total lap distance | % |
| **EndPercent** | End of the section as a percentage of total lap distance | % |
| **StartDistance** | Start of the section as a distance from the start/finish line | meter |
| **EndDistance** | End of the section as a distance from the start/finish line | meter |

**Where the 2018 section files come from.** Every 2018 circuit has a file:

- **Shared with the later seasons (manually curated):** Bahrain, Baku, Monaco, Montréal, Red Bull Ring, Silverstone, Hungaroring, Spa-Francorchamps, Monza, Circuit of the Americas, Mexico City and Interlagos. Their layouts are unchanged since 2018, which was checked by overlaying the bands on the 2018 pole laps (full throttle on every `Straight` band, a lift or braking zone in every corner band).
- **Generated for 2018:** `albert-park-circuit-2018`, `circuit-de-barcelona-catalunya-2018`, `marina-bay-street-circuit-2018` and `yas-marina-circuit-2018` (these layouts were changed between 2021 and 2023, so the curated files no longer fit), plus `shanghai-international-circuit`, `circuit-paul-ricard`, `hockenheimring`, `sochi-autodrom` and `suzuka-circuit` (no curated file exists). They are derived from the 2018 Qualifying pole lap: full-throttle stretches of at least 120 m are `Straight`, and everything between them is a corner section classified by its minimum speed (`Low` < 127 km/h ≤ `Medium` < 175 km/h ≤ `High`). The thresholds were calibrated on the curated files, which the method reproduces for about 84% of the lap distance; the generated files are a good starting point but less hand-tuned than the curated ones.

### MultiViewer Circuit Data (column style)

`corners.py` and the telemetry scripts (`telFP1.py` … `telR.py`) also store everything else the MultiViewer circuit API returns, appended after the fields above (existing fields are unchanged). Built by `build_circuit_details()` in `utils.py`. Missing values are `null`; list fields that MultiViewer does not provide for a circuit are empty arrays.

Corner letters: a few corners share a number and are told apart by a letter (at the Hungaroring: 1, **1A**, ..., 12, **12A**). `CornerNumber` stays an integer (so it repeats for those corners); use `CornerLabel` for the full name.

**Per-corner**

| Field | Full Name | Description | Unit |
| --- | --- | --- | --- |
| **CornerLetter** | Corner Letter | Letter suffix that distinguishes corners sharing a number, e.g. 'A' for corner 1A at the Hungaroring. Empty string when the corner has no letter. Aligned with `CornerNumber`. | String |
| **CornerLabel** | Corner Label | Display label for the corner: CornerNumber followed by CornerLetter, e.g. '1', '1A', '12A'. Aligned with `CornerNumber`. | String |
| **MVDistance** | MultiViewer Distance | MultiViewer's own distance of the corner from the start/finish line (the API's 'length' field, converted from decimeters). It is fixed for the circuit layout, unlike Distance, which is computed from each session's fastest-lap telemetry, so it is useful as a cross-check when a session's reference lap has bad position data. Aligned with `CornerNumber`. | meter |

**Marshal lights (one entry per light)**

| Field | Full Name | Description | Unit |
| --- | --- | --- | --- |
| **MarshalLightNumber** | Marshal Light Number | Number of each marshal light. | Integer array |
| **MarshalLightX** | Marshal Light X Coordinate | Horizontal position of each marshal light on the track map (same coordinate system as the corner X). | Same unit as X |
| **MarshalLightY** | Marshal Light Y Coordinate | Vertical position of each marshal light on the track map (same coordinate system as the corner Y). | Same unit as Y |
| **MarshalLightAngle** | Marshal Light Angle | Angle in degrees used to visually offset the marshal light marker on a track map (usually orthogonal to the track). | ° (degrees) array |
| **MarshalLightDistance** | Marshal Light Distance | Location of each marshal light as a distance from the start/finish line, computed from the reference (fastest) lap's telemetry exactly like the corner Distance. Falls back to MarshalLightMVDistance when no reference lap with position data is available. | meter array |
| **MarshalLightMVDistance** | Marshal Light MultiViewer Distance | MultiViewer's own distance of each marshal light from the start/finish line (see MVDistance). | meter array |

**Marshal sectors (one entry per sector)**

| Field | Full Name | Description | Unit |
| --- | --- | --- | --- |
| **MarshalSectorNumber** | Marshal Sector Number | Number of each marshal sector. | Integer array |
| **MarshalSectorX** | Marshal Sector X Coordinate | Horizontal position of each marshal sector on the track map (same coordinate system as the corner X). | Same unit as X |
| **MarshalSectorY** | Marshal Sector Y Coordinate | Vertical position of each marshal sector on the track map (same coordinate system as the corner Y). | Same unit as Y |
| **MarshalSectorAngle** | Marshal Sector Angle | Angle in degrees used to visually offset the marshal sector marker on a track map (usually orthogonal to the track). | ° (degrees) array |
| **MarshalSectorDistance** | Marshal Sector Distance | Location of each marshal sector as a distance from the start/finish line, computed from the reference (fastest) lap's telemetry exactly like the corner Distance. Falls back to MarshalSectorMVDistance when no reference lap with position data is available. | meter array |
| **MarshalSectorMVDistance** | Marshal Sector MultiViewer Distance | MultiViewer's own distance of each marshal sector from the start/finish line (see MVDistance). | meter array |

**Circuit**

| Field | Full Name | Description | Unit |
| --- | --- | --- | --- |
| **CircuitKey** | Circuit Key | Unique circuit key from the F1 live timing API. | Integer |
| **CircuitName** | Circuit Name | Circuit name as listed by MultiViewer, e.g. 'Hungaroring'. | String |
| **Location** | Location | City or area of the circuit, e.g. 'Budapest'. | String |
| **CountryName** | Country Name | Country of the circuit. | String |
| **CountryKey** | Country Key | Country key from the F1 live timing API. | Integer |
| **CountryIocCode** | Country IOC Code | Three-letter IOC country code, e.g. 'HUN'. | String |
| **PitLossNormal** | Pit Loss (Green Flag) | Estimated time lost by making a pit stop under green-flag conditions. null when MultiViewer has no estimate for the circuit. | Seconds or None |
| **PitLossSC** | Pit Loss (Safety Car) | Estimated time lost by making a pit stop under the Safety Car. null when MultiViewer has no estimate for the circuit. | Seconds or None |
| **PitLossVSC** | Pit Loss (Virtual Safety Car) | Estimated time lost by making a pit stop under the Virtual Safety Car. null when MultiViewer has no estimate for the circuit. | Seconds or None |

**Layout source**

| Field | Full Name | Description | Unit |
| --- | --- | --- | --- |
| **LayoutYear** | Layout Year | Season of the MultiViewer layout data in this file. MultiViewer does not publish every season, so the nearest available year is used; for 2018 that is 2018 for 11 circuits and 2019 for the other 10. All Layout* fields, the Track* fields and the marker positions describe this season, not the current session. | Year |
| **LayoutRound** | Layout Round | Championship round of the layout source meeting. | Integer |
| **LayoutRaceDate** | Layout Race Date | Race date of the layout source meeting. | Date (YYYY-MM-DD) |
| **LayoutMeetingKey** | Layout Meeting Key | F1 live timing meeting key of the layout source meeting. null when not provided. | Integer or None |
| **LayoutMeetingName** | Layout Meeting Name | Name of the layout source meeting, e.g. 'Hungarian Grand Prix'. null when not provided. | String or None |
| **LayoutMeetingOfficialName** | Layout Meeting Official Name | Official (sponsor) name of the layout source meeting. null when not provided. | String or None |
| **LayoutLapDriverNumber** | Layout Lap Driver Number | Driver number of the reference lap MultiViewer used to build the track outline. | String |
| **LayoutLapNumber** | Layout Lap Number | Lap number of the reference lap. | Integer |
| **LayoutLapSession** | Layout Lap Session | Session of the reference lap, e.g. 'FP1' or 'Practice 1'. | String |
| **LayoutLapTime** | Layout Lap Time | Lap time of the reference lap. | Seconds |
| **LayoutLapStartDate** | Layout Lap Start Date | Timestamp at which the reference lap started. | ISO 8601 timestamp |
| **LayoutLapStartSessionTime** | Layout Lap Start Session Time | Session time at which the reference lap started. | Seconds |
| **LayoutLapSessionStartTime** | Layout Lap Session Start Time | Session time at which the reference lap's session started. | Seconds |

**Track outline**

| Field | Full Name | Description | Unit |
| --- | --- | --- | --- |
| **TrackX** | Track Outline X | X coordinates of points along the circuit, in lap order. Plot TrackX against TrackY to draw the track map. | Same unit as X |
| **TrackY** | Track Outline Y | Y coordinates of points along the circuit, aligned with TrackX. | Same unit as Y |
| **TrackTime** | Track Outline Time | Elapsed time along MultiViewer's reference lap at each TrackX/TrackY point. Empty when MultiViewer does not provide it for the circuit. | Seconds array |
| **MiniSectorIndex** | Mini-Sector Index | Indices into TrackX/TrackY marking the end of each mini-sector. Empty when MultiViewer does not provide it for the circuit. | Integer array |



## 📚 Where to Find More Information

Official FastF1 Documentation: https://docs.fastf1.dev/

- Detailed API documentation
- Examples and tutorials
- Data accuracy information
- Troubleshooting guides


