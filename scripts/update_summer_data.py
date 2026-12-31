#!/usr/bin/env python3
"""Fetch live Summer conditions for Ogden Valley Outdoors -> data/summer/live-summer.json."""

from __future__ import annotations

import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SUMMER_DIR = REPO_ROOT / "data" / "summer"
OVERRIDES_PATH = SUMMER_DIR / "summer-overrides.json"
OUT_PATH = SUMMER_DIR / "live-summer.json"

# Pineview Reservoir center (41.262, -111.815)
OPEN_METEO_URL = (
    "https://api.open-meteo.com/v1/forecast?latitude=41.262&longitude=-111.815"
    "&current=temperature_2m,wind_speed_10m,wind_gusts_10m,wind_direction_10m,uv_index,weather_code"
    "&daily=precipitation_sum,temperature_2m_max,temperature_2m_min,uv_index_max"
    "&past_days=2&forecast_days=3&temperature_unit=fahrenheit&wind_speed_unit=mph"
    "&precipitation_unit=inch&timezone=America%2FDenver"
)

# USGS 10137500: South Fork Ogden River near Huntsville, UT (streamflow CFS)
USGS_SF_OGDEN_URL = (
    "https://waterservices.usgs.gov/nwis/iv/?format=json&sites=10137500&parameterCd=00060&siteStatus=all"
)


def fetch_json(url: str, timeout: int = 15) -> dict | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "OgdenValleyOutdoors/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        print(f"[WARN] Fetch failed for {url}: {exc}")
        return None


def compute_mud_risk(rain_48h_in: float) -> str:
    if rain_48h_in >= 0.50:
        return "High (Muddy — Avoid Clay Trails)"
    if rain_48h_in >= 0.15:
        return "Moderate (Soft / Tacky)"
    return "Low (Dry)"


def main() -> None:
    overrides = {}
    if OVERRIDES_PATH.exists():
        overrides = json.loads(OVERRIDES_PATH.read_text(encoding="utf-8"))

    # 1. Open-Meteo lake weather & 48h rainfall
    wx = fetch_json(OPEN_METEO_URL) or {}
    cur = wx.get("current", {})
    daily = wx.get("daily", {})
    precip_list = daily.get("precipitation_sum") or []
    # past_days=2 -> indices 0 and 1 are the past 2 days
    rain_48h = round(sum(float(x or 0) for x in precip_list[:2]), 2) if len(precip_list) >= 2 else 0.0

    # 2. USGS South Fork Ogden River CFS
    sf_cfs = None
    sf_time = None
    usgs = fetch_json(USGS_SF_OGDEN_URL)
    try:
        ts = usgs["value"]["timeSeries"][0]["values"][0]["value"][-1]
        val = float(ts["value"])
        if val >= 0:
            sf_cfs = round(val, 1)
            sf_time = ts.get("dateTime")
    except Exception:
        pass

    payload = {
        "updated_utc": datetime.now(timezone.utc).isoformat(),
        "pineview": {
            "air_temp_f": cur.get("temperature_2m"),
            "wind_mph": cur.get("wind_speed_10m"),
            "wind_gusts_mph": cur.get("wind_gusts_10m"),
            "wind_dir_deg": cur.get("wind_direction_10m"),
            "uv_index": cur.get("uv_index"),
            "water_temp_f": overrides.get("pineview", {}).get("water_temp_f"),
            "algae_advisory": overrides.get("pineview", {}).get("algae_advisory", "None"),
            "note": overrides.get("pineview", {}).get("note", ""),
        },
        "rivers": {
            "south_fork_ogden_cfs": sf_cfs,
            "south_fork_ogden_updated": sf_time,
            "usgs_site": "10137500",
        },
        "trails": {
            "rain_48h_in": rain_48h,
            "mud_risk": compute_mud_risk(rain_48h),
            "overrides": overrides.get("trail_status", {}),
        },
        "facility_status": overrides.get("facility_status", {}),
    }

    OUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH} | Temp: {payload['pineview']['air_temp_f']}F | Wind: {payload['pineview']['wind_mph']} mph | SF Ogden: {sf_cfs} CFS | 48h Rain: {rain_48h} in")


if __name__ == "__main__":
    main()