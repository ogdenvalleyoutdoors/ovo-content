#!/usr/bin/env python3
"""
Fetch live summer hydrology and recreation conditions for Ogden Valley Outdoors:
  - Pineview Reservoir water elevation (USBR RISE API, item 656)
  - South Fork Ogden River near Huntsville (USGS 10137500)
  - Ogden River below Pineview Dam (USGS 10140100)
Merges manual overrides from data/summer/summer-overrides.json and writes
data/summer/live-summer.json.
"""

import json
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "data" / "summer" / "live-summer.json"
OVERRIDES_PATH = ROOT / "data" / "summer" / "summer-overrides.json"

PINEVIEW_FULL_POOL_FT = 4900.0
PINEVIEW_MIN_POOL_FT = 4818.0  # Dead/minimum operating pool reference

USBR_PINEVIEW_ELEV_URL = (
    "https://data.usbr.gov/rise/api/result"
    "?itemId=656&order%5BdateTime%5D=DESC&itemsPerPage=5"
)

USGS_IV_URL = (
    "https://waterservices.usgs.gov/nwis/iv/"
    "?format=json&sites=10137500,10140100&parameterCd=00060,00065"
)


def fetch_json(url: str, headers: dict | None = None, timeout: int = 20) -> dict:
    req_headers = {"User-Agent": "OgdenValleyOutdoors-DataBot/1.0"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def load_existing_output() -> dict:
    if OUT_PATH.exists():
        try:
            return json.loads(OUT_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def load_overrides() -> dict:
    if OVERRIDES_PATH.exists():
        try:
            return json.loads(OVERRIDES_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def evaluate_ramp_status(elev_ft: float | None) -> list[dict]:
    """Estimate Pineview boat ramp usability based on reservoir water elevation."""
    ramps = [
        {"id": "cemetery-point", "name": "Cemetery Point", "min_ft": 4872.0},
        {"id": "port-ramp", "name": "Port Ramp (Huntsville)", "min_ft": 4876.0},
        {"id": "anderson-cove", "name": "Anderson Cove", "min_ft": 4880.0},
        {"id": "spring-creek", "name": "Spring Creek (Non-Motorized)", "min_ft": 4868.0},
    ]
    results = []
    for r in ramps:
        if elev_ft is None:
            status = "unknown"
            note = "Elevation data unavailable"
        elif elev_ft >= r["min_ft"] + 3.0:
            status = "open"
            note = "Normal launch conditions"
        elif elev_ft >= r["min_ft"]:
            status = "low-water-caution"
            note = "Usable; shallow near end of concrete ramp"
        else:
            status = "closed-low-water"
            note = f"Below typical launch threshold ({r['min_ft']:.0f} ft)"
        results.append({
            "id": r["id"],
            "name": r["name"],
            "status": status,
            "note": note,
        })
    return results


def fetch_pineview(previous: dict) -> dict:
    try:
        payload = fetch_json(
            USBR_PINEVIEW_ELEV_URL,
            headers={"Accept": "application/vnd.api+json"},
        )
        records = payload.get("data", [])
        latest = None
        for rec in records:
            attrs = rec.get("attributes", {})
            val = attrs.get("result")
            if val is not None:
                latest = (float(val), attrs.get("dateTime"))
                break

        if latest is None:
            raise ValueError("No non-null elevation records returned from USBR RISE")

        elev_ft, recorded_at = latest
        feet_below_full = round(PINEVIEW_FULL_POOL_FT - elev_ft, 2)
        pct_range = max(
            0.0,
            min(
                100.0,
                round(
                    ((elev_ft - PINEVIEW_MIN_POOL_FT)
                     / (PINEVIEW_FULL_POOL_FT - PINEVIEW_MIN_POOL_FT))
                    * 100.0,
                    1,
                ),
            ),
        )

        return {
            "name": "Pineview Reservoir",
            "source": "USBR RISE (item 656)",
            "elevation_ft": round(elev_ft, 2),
            "full_pool_ft": PINEVIEW_FULL_POOL_FT,
            "feet_below_full": feet_below_full,
            "level_pct_estimate": pct_range,
            "recorded_at": recorded_at,
            "status": "ok",
            "ramps": evaluate_ramp_status(elev_ft),
        }
    except Exception as exc:
        fallback = previous.get("pineview", {})
        fallback["status"] = "stale"
        fallback["error"] = str(exc)
        if "ramps" not in fallback:
            fallback["ramps"] = evaluate_ramp_status(fallback.get("elevation_ft"))
        return fallback


def fetch_usgs_streams(previous: dict) -> dict:
    sites_meta = {
        "10137500": {
            "key": "south_fork_ogden",
            "name": "South Fork Ogden River near Huntsville",
        },
        "10140100": {
            "key": "ogden_river_below_pineview",
            "name": "Ogden River below Pineview Dam",
        },
    }
    streams = {}

    try:
        payload = fetch_json(USGS_IV_URL)
        time_series = payload.get("value", {}).get("timeSeries", [])

        parsed: dict[str, dict] = {
            site_id: {
                "site_id": site_id,
                "name": meta["name"],
                "discharge_cfs": None,
                "gage_height_ft": None,
                "recorded_at": None,
                "status": "ok",
            }
            for site_id, meta in sites_meta.items()
        }

        for ts in time_series:
            site_code = (
                ts.get("sourceInfo", {}).get("siteCode", [{}])[0].get("value")
            )
            param_code = (
                ts.get("variable", {}).get("variableCode", [{}])[0].get("value")
            )
            if site_code not in parsed:
                continue

            values_list = ts.get("values", [{}])[0].get("value", [])
            if not values_list:
                continue

            latest_pt = values_list[-1]
            raw_val = latest_pt.get("value")
            dt_str = latest_pt.get("dateTime")

            try:
                num_val = float(raw_val)
                if num_val <= -999999:
                    num_val = None
            except (TypeError, ValueError):
                num_val = None

            if param_code == "00060":
                parsed[site_code]["discharge_cfs"] = num_val
                parsed[site_code]["recorded_at"] = dt_str
            elif param_code == "00065":
                parsed[site_code]["gage_height_ft"] = num_val
                if not parsed[site_code]["recorded_at"]:
                    parsed[site_code]["recorded_at"] = dt_str

        for site_id, meta in sites_meta.items():
            streams[meta["key"]] = parsed[site_id]

        return streams
    except Exception as exc:
        prev_streams = previous.get("streams", {})
        for site_id, meta in sites_meta.items():
            entry = prev_streams.get(
                meta["key"],
                {"site_id": site_id, "name": meta["name"]},
            )
            entry["status"] = "stale"
            entry["error"] = str(exc)
            streams[meta["key"]] = entry
        return streams


def main() -> None:
    previous = load_existing_output()
    overrides = load_overrides()

    pineview = fetch_pineview(previous)
    streams = fetch_usgs_streams(previous)

    # Apply manual ramp overrides if configured in summer-overrides.json
    ramp_overrides = overrides.get("ramp_overrides", {})
    for ramp in pineview.get("ramps", []):
        if ramp["id"] in ramp_overrides:
            ov = ramp_overrides[ramp["id"]]
            if ov.get("status"):
                ramp["status"] = ov["status"]
            if ov.get("note"):
                ramp["note"] = ov["note"]
            ramp["overridden"] = True

    output = {
        "updated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "pineview": pineview,
        "streams": streams,
        "advisories": overrides.get("advisories", []),
        "trail_alerts": overrides.get("trail_alerts", []),
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()