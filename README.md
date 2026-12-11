# Cambridge Street Cleaning

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)

A Home Assistant custom integration that tracks the next street cleaning date in Cambridge, MA based on a GPS-tracked vehicle's location.

## How it works

1. Monitors a `device_tracker` entity (e.g., your car) for GPS coordinates.
2. Queries the [Cambridge street cleaning districts](https://services1.arcgis.com/WnzC35krSYGuYov4/arcgis/rest/services/Street_Sweeping_Districts/FeatureServer) layer (point-in-polygon) to determine the cleaning district.
3. Reverse geocodes via [Nominatim/OpenStreetMap](https://nominatim.openstreetmap.org/) to get the street name.
4. Refines the side-of-street resolution by determining the car's position relative to the street's centerline (queried from the Cambridge GIS `Centerline_Web` layer) and mapping that side (left/right) to odd/even using the majority parity of the address points on that side (from the Cambridge `Master_Address_List_New` layer). This ensures highly accurate side resolution even when the closest Nominatim address point is on the opposite side of the street.
5. Looks up the next scheduled cleaning date from the 2026 city schedule, inclusive of today (so the sensor state shows today's date when cleaning is scheduled that day).
6. Exposes a sensor entity with the result.

## Installation


### Marketplace (recommended)

[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=hlgirard&repository=ha-cambridgema-street-cleaning&category=integration)

1. In Home Assistant, open the **Marketplace** and search for **Cambridge Street Cleaning**.
2. Open it and select **Download**.
3. Restart Home Assistant.

<details>
<summary>Fallback: add it from a link</summary>

If the integration doesn't show up in search, add it to the Marketplace by
hand:

1. In the **Marketplace**, click on "Add from link"
2. Enter `https://github.com/hlgirard/ha-cambridgema-street-cleaning`
3. Follow the steps above to download it and restart Home Assistant.

</details>

### Manual

Copy the `custom_components/cambridge_street_sweeping` directory into your Home Assistant `config/custom_components/` directory and restart.

## Configuration

1. Go to **Settings** > **Devices & Services** > **Add Integration**
2. Search for "Cambridge Street Cleaning"
3. Select the `device_tracker` entity for your vehicle

To track a different vehicle later, open the integration entry and choose **Reconfigure**.

## Sensor

The integration creates a service device with a **Next street cleaning** sensor:

| Property | Description |
|----------|-------------|
| **State** | Next cleaning date (e.g. `2026-06-01`), or `unknown` when outside Cambridge, the side of the street can't be determined, during the January–March off-season, or the schedule has expired |
| `district` | Cleaning district letter (A-K) |
| `side` | `odd` or `even` side of the street |
| `nearest_address` | Closest Cambridge address to GPS position |
| `next_sweep_formatted` | Human-readable date (e.g. "Monday, June 01, 2026") |
| `in_cambridge` | `true` when the vehicle is currently in Cambridge |
| `off_season` | `true` during the winter break (no street cleaning in January, February or March) after the last date of the built-in schedule |
| `season_resumes` | Date cleaning resumes (`April 1st`, e.g. `2027-04-01`); only present during the off-season |
| `schedule_expired` | `true` when the built-in calendar has no future dates and the next year's schedule is needed (from March 1st) |

The sensor uses `device_class: date` so tile cards render it as a friendly date. The icon switches from `mdi:broom` to `mdi:snowflake` during the off-season, and to `mdi:alert` when the schedule has expired, with a repair issue under **Settings** > **System** > **Repairs**.

## Dashboard card

A simple tile card works out of the box:

```yaml
type: tile
entity: sensor.street_cleaning_car_next_street_cleaning
```

The entity ID depends on your config entry title; check it under **Settings** > **Entities**. To conditionally color the tile based on schedule state, use a [card-mod](https://github.com/thomasloven/lovelace-card-mod) style or a conditional card:

```yaml
type: conditional
conditions:
  - condition: state
    entity: sensor.street_cleaning_car_next_street_cleaning
    state_not: unknown
card:
  type: tile
  entity: sensor.street_cleaning_car_next_street_cleaning
  color: green
```

## Development

The repo is a [uv](https://docs.astral.sh/uv/) project. `uv sync` creates `.venv` with the test dependencies from `uv.lock`:

```bash
uv sync
uv run ruff check . && uv run ruff format --check .
uv run pytest
```

When bumping the version, update `pyproject.toml`, `const.py` and `manifest.json` together.

The integration icon in `custom_components/cambridge_street_sweeping/brand/` is generated by `scripts/make_icon.py`: `uv run --with pillow python scripts/make_icon.py custom_components/cambridge_street_sweeping/brand`. Home Assistant 2026.3 and newer show it automatically; older versions show a generic icon.

## Update behavior

- Polls the GPS entity every **30 minutes**
- Only re-queries the Cambridge API if the vehicle has moved more than **50 meters**
- When stationary, still recalculates the next date (in case a cleaning date has passed)
- Refreshes right away when the tracker comes back from `unavailable`/`unknown`

## Schedule data

The 2026 schedule is sourced from the [City of Cambridge DPW](https://www.cambridgema.gov/services/streetcleaning). Cambridge does not clean streets in January, February or March; cleaning resumes on April 1st. Once a district's last date of the year has passed, the sensor state becomes `unknown` with `off_season: true` and `season_resumes` set to April 1st of the next year. The sensor does not show April 1st as the next date, because each district's first cleaning of the season falls on a different day.

If the next year's schedule hasn't shipped by March 1st, `schedule_expired` becomes `true`, the icon switches to a warning, and a repair issue is raised until an update adds the new schedule.

## Data sources

- **District lookup (point-in-polygon):** [Cambridge Street Sweeping Districts Feature Service (city GIS layer name)](https://services1.arcgis.com/WnzC35krSYGuYov4/arcgis/rest/services/Street_Sweeping_Districts/FeatureServer)
- **Street centerlines:** [Cambridge Centerline Web Feature Service](https://services1.arcgis.com/WnzC35krSYGuYov4/ArcGIS/rest/services/Centerline_Web/FeatureServer)
- **Address points:** [Cambridge Master Address List Feature Service](https://services1.arcgis.com/WnzC35krSYGuYov4/ArcGIS/rest/services/Master_Address_List_New/FeatureServer)
- **Reverse geocoding (street + house number):** [Nominatim / OpenStreetMap](https://nominatim.openstreetmap.org/)
- **District boundaries GeoJSON:** [cambridgegis/cambridgegis_data_dpw](https://github.com/cambridgegis/cambridgegis_data_dpw)
- **Schedule PDF:** [cambridgema.gov/services/streetcleaning](https://www.cambridgema.gov/services/streetcleaning)
