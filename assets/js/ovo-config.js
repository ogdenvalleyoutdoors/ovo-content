/**
 * Ogden Valley Outdoors — Shared Frontend & 3D Map Configuration
 * Hosted at: https://ogdenvalleyoutdoors.github.io/ovo-content/assets/js/ovo-config.js
 */

const OVO_CONFIG_VERSION = "2026.12.30";
const OVO_BASE_URL = "https://ogdenvalleyoutdoors.github.io/ovo-content";
const OVO_SITE_URL = "https://ogdenvalleyoutdoors.com";

/**
 * Live telemetry, webcams, routing, map layers, and sponsor endpoints
 */
const OVO_FEEDS = {
  // Core (Year-Round)
  udot: `${OVO_BASE_URL}/data/core/udot.json`,
  webcams: `${OVO_BASE_URL}/data/core/webcams.json`,
  sponsors: `${OVO_BASE_URL}/data/core/sponsors.json`,
  mapConfig: `${OVO_BASE_URL}/data/core/map-config.json`,
  routes: `${OVO_BASE_URL}/data/core/routes.json`,
  directions: `${OVO_BASE_URL}/data/core/directions.json`,
  water: `${OVO_BASE_URL}/data/core/water.json`,
  trafficAadt: `${OVO_BASE_URL}/data/core/traffic-aadt.json`,

  // Winter Live Conditions & Layers
  liveWinter: `${OVO_BASE_URL}/data/winter/live-winter.json`,
  winterOverrides: `${OVO_BASE_URL}/data/winter/winter-overrides.json`,
  pistes: `${OVO_BASE_URL}/data/winter/pistes.json`,

  // Summer Live Hydrology & Overrides
  liveSummer: `${OVO_BASE_URL}/data/summer/live-summer.json`,
  summerOverrides: `${OVO_BASE_URL}/data/summer/summer-overrides.json`
};

/**
 * Top-level navigation groups for dashboard tabs and 3D map filter drawers
 */
const OVO_NAV_GROUPS = {
  "winter-rec": {
    label: "Winter Recreation",
    season: "winter",
    order: 1
  },
  water: {
    label: "Water & Reservoir",
    season: "summer",
    order: 2
  },
  trails: {
    label: "Trails & Land",
    season: "summer",
    order: 3
  },
  stay: {
    label: "Camping & Stay",
    season: "summer",
    order: 4
  },
  core: {
    label: "Year-Round & Community",
    season: "all",
    order: 5
  }
};

/**
 * All 15 recreation and community directory categories
 */
const OVO_CATEGORIES = {
  // --- WINTER ---
  "alpine-skiing": {
    id: "alpine-skiing",
    label: "Alpine Skiing",
    shortLabel: "Alpine Ski",
    season: "winter",
    group: "winter-rec",
    color: "#1d4ed8",
    icon: "ski",
    url: `${OVO_BASE_URL}/data/winter/alpine-skiing.json`
  },
  "nordic-skiing": {
    id: "nordic-skiing",
    label: "Nordic & Snowshoe",
    shortLabel: "Nordic",
    season: "winter",
    group: "winter-rec",
    color: "#0369a1",
    icon: "nordic",
    url: `${OVO_BASE_URL}/data/winter/nordic-skiing.json`
  },
  snowmobiling: {
    id: "snowmobiling",
    label: "Snowmobiling",
    shortLabel: "Snowmobile",
    season: "winter",
    group: "winter-rec",
    color: "#2563eb",
    icon: "snowmobile",
    url: `${OVO_BASE_URL}/data/winter/snowmobiling.json`
  },

  // --- SUMMER: WATER ---
  boating: {
    id: "boating",
    label: "Boating & Ramps",
    shortLabel: "Boating",
    season: "summer",
    group: "water",
    color: "#0284c7",
    icon: "boat",
    liveMergeKey: "pineview.ramps",
    url: `${OVO_BASE_URL}/data/summer/boating.json`
  },
  swimming: {
    id: "swimming",
    label: "Swimming & Beaches",
    shortLabel: "Swimming",
    season: "summer",
    group: "water",
    color: "#06b6d4",
    icon: "swim",
    url: `${OVO_BASE_URL}/data/summer/swimming.json`
  },
  fishing: {
    id: "fishing",
    label: "Fishing",
    shortLabel: "Fishing",
    season: "summer",
    group: "water",
    color: "#0d9488",
    icon: "fish",
    url: `${OVO_BASE_URL}/data/summer/fishing.json`
  },

  // --- SUMMER: TRAILS & LAND ---
  trails: {
    id: "trails",
    label: "Hiking & Trails",
    shortLabel: "Hiking",
    season: "summer",
    group: "trails",
    color: "#16a34a",
    icon: "hike",
    url: `${OVO_BASE_URL}/data/summer/trails.json`
  },
  bicycling: {
    id: "bicycling",
    label: "Bicycling",
    shortLabel: "Bicycling",
    season: "summer",
    group: "trails",
    color: "#ea580c",
    icon: "bike",
    url: `${OVO_BASE_URL}/data/summer/bicycling.json`
  },
  running: {
    id: "running",
    label: "Running",
    shortLabel: "Running",
    season: "summer",
    group: "trails",
    color: "#e11d48",
    icon: "run",
    url: `${OVO_BASE_URL}/data/summer/running.json`
  },
  equestrian: {
    id: "equestrian",
    label: "Equestrian",
    shortLabel: "Equestrian",
    season: "summer",
    group: "trails",
    color: "#92400e",
    icon: "horse",
    url: `${OVO_BASE_URL}/data/summer/equestrian.json`
  },
  "dirt-bikes": {
    id: "dirt-bikes",
    label: "Dirt Bikes",
    shortLabel: "Dirt Bikes",
    season: "summer",
    group: "trails",
    color: "#d97706",
    icon: "moto",
    url: `${OVO_BASE_URL}/data/summer/dirt-bikes.json`
  },

  // --- SUMMER: OVERNIGHT ---
  camping: {
    id: "camping",
    label: "Camping",
    shortLabel: "Camping",
    season: "summer",
    group: "stay",
    color: "#15803d",
    icon: "camp",
    url: `${OVO_BASE_URL}/data/summer/camping.json`
  },

  // --- YEAR-ROUND / CORE ---
  parks: {
    id: "parks",
    label: "Parks",
    shortLabel: "Parks",
    season: "all",
    group: "core",
    color: "#22c55e",
    icon: "park",
    url: `${OVO_BASE_URL}/data/core/parks.json`
  },
  hunting: {
    id: "hunting",
    label: "Hunting",
    shortLabel: "Hunting",
    season: "all",
    group: "core",
    color: "#78350f",
    icon: "hunt",
    url: `${OVO_BASE_URL}/data/core/hunting.json`
  },
  events: {
    id: "events",
    label: "Events Calendar",
    shortLabel: "Events",
    season: "all",
    group: "core",
    color: "#7c3aed",
    icon: "calendar",
    url: `${OVO_BASE_URL}/data/core/events.json`
  }
};

/**
 * Shared utility helpers for dashboard.js and ogden_valley_3d.html
 */
const OVO_HELPERS = {
  /**
   * Determine active season from ?season= query parameter or calendar month
   * (Nov–Apr => "winter", May–Oct => "summer")
   */
  getActiveSeason() {
    try {
      const params = new URLSearchParams(window.location.search);
      const override = (params.get("season") || "").toLowerCase();
      if (override === "winter" || override === "summer") {
        return override;
      }
    } catch (_) {
      // Ignore URL parsing errors in non-browser contexts
    }
    const month = new Date().getMonth(); // 0 = Jan, 11 = Dec
    return month >= 10 || month <= 3 ? "winter" : "summer";
  },

  /**
   * Return ordered category objects visible for the given season
   */
  getCategoriesForSeason(season = this.getActiveSeason()) {
    return Object.values(OVO_CATEGORIES).filter(
      (cat) => cat.season === season || cat.season === "all"
    );
  },

  /**
   * Append a cache-busting timestamp or version string to a JSON feed URL
   */
  withCacheBust(url, token = Date.now()) {
    const sep = url.includes("?") ? "&" : "?";
    return `${url}${sep}v=${encodeURIComponent(token)}`;
  },

  /**
   * Default MapLibre GL JS camera framing for Ogden Valley & Pineview Reservoir
   */
  defaultMapView: {
    center: [-111.795, 41.285],
    zoom: 11.2,
    pitch: 52,
    bearing: -15
  }
};

// Expose unified namespace alongside top-level constants
window.OVO_CONFIG = {
  version: OVO_CONFIG_VERSION,
  baseUrl: OVO_BASE_URL,
  siteUrl: OVO_SITE_URL,
  feeds: OVO_FEEDS,
  navGroups: OVO_NAV_GROUPS,
  categories: OVO_CATEGORIES,
  helpers: OVO_HELPERS
};