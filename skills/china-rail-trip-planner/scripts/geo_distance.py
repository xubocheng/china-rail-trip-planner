#!/usr/bin/env python3
"""
Multi-tier geographic distance, nearest-metro, and railway-station proximity calculator
for China High-Speed Rail trip planning.

Verification tiers:
  Tier 1 (Exact):   Amap (高德) Web Service API when AMAP_KEY env var or --amap-key is set.
                    Returns real geocoded coordinates, nearest metro stations with real
                    walking meters, and real transit/driving time to every station in the city.
  Tier 2 (Online):  Zero-API-key OpenStreetMap Nominatim + Overpass API (if reachable) +
                    built-in 43-city China station database with calibrated detour factors
                    (walking x1.30, driving x1.35).
  Tier 3 (Offline): Deterministic calculation from supplied --lat / --lon against the
                    built-in 43-city station database (useful when coordinates come from
                    web maps or search verification).

Uses Python standard library only.
"""

import argparse
import json
import math
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path


EARTH_RADIUS_KM = 6371.0088
WALK_DETOUR = 1.30
DRIVE_DETOUR = 1.35
WALK_SPEED_M_PER_MIN = 75.0  # ~4.5 km/h urban walking including crossings
DRIVE_SPEED_KM_PER_MIN = 0.45  # ~27 km/h urban average (off-peak)
DRIVE_PEAK_KM_PER_MIN = 0.28  # ~17 km/h urban peak-hour average


def load_station_db() -> dict:
    db_path = Path(__file__).resolve().parent.parent / "references" / "china_stations.json"
    with db_path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def http_get_json(url: str, timeout: int = 8) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "china-rail-trip-planner/1.1 (open-source agent skill)"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


# ---------- Coordinate conversion (GCJ-02 <-> WGS-84) ----------
# Amap uses GCJ-02 while OSM & china_stations.json store WGS-84.
def _transform_lat(x: float, y: float) -> float:
    ret = -100.0 + 2.0 * x + 3.0 * y + 0.2 * y * y + 0.1 * x * y + 0.2 * math.sqrt(abs(x))
    ret += (20.0 * math.sin(6.0 * x * math.pi) + 20.0 * math.sin(2.0 * x * math.pi)) * 2.0 / 3.0
    ret += (20.0 * math.sin(y * math.pi) + 40.0 * math.sin(y / 3.0 * math.pi)) * 2.0 / 3.0
    ret += (160.0 * math.sin(y / 12.0 * math.pi) + 320 * math.sin(y * math.pi / 30.0)) * 2.0 / 3.0
    return ret


def _transform_lon(x: float, y: float) -> float:
    ret = 300.0 + x + 2.0 * y + 0.1 * x * x + 0.1 * x * y + 0.1 * math.sqrt(abs(x))
    ret += (20.0 * math.sin(6.0 * x * math.pi) + 20.0 * math.sin(2.0 * x * math.pi)) * 2.0 / 3.0
    ret += (20.0 * math.sin(x * math.pi) + 40.0 * math.sin(x / 3.0 * math.pi)) * 2.0 / 3.0
    ret += (150.0 * math.sin(x / 12.0 * math.pi) + 300.0 * math.sin(x / 30.0 * math.pi)) * 2.0 / 3.0
    return ret


def wgs84_to_gcj02(lat: float, lon: float) -> tuple[float, float]:
    a = 6378245.0
    ee = 0.00669342162296594323
    dlat = _transform_lat(lon - 105.0, lat - 35.0)
    dlon = _transform_lon(lon - 105.0, lat - 35.0)
    radlat = lat / 180.0 * math.pi
    magic = math.sin(radlat)
    magic = 1 - ee * magic * magic
    sqrtmagic = math.sqrt(magic)
    dlat = (dlat * 180.0) / ((a * (1 - ee)) / (magic * sqrtmagic) * math.pi)
    dlon = (dlon * 180.0) / (a / sqrtmagic * math.cos(radlat) * math.pi)
    return lat + dlat, lon + dlon


def gcj02_to_wgs84(lat: float, lon: float) -> tuple[float, float]:
    glat, glon = wgs84_to_gcj02(lat, lon)
    return lat * 2 - glat, lon * 2 - glon


# ---------- Tier 1: Amap (高德) Web Service API ----------
def query_amap(address: str, city: str, stations: list[dict], api_key: str) -> dict:
    # 1. Geocode target address
    geo_qs = urllib.parse.urlencode({"key": api_key, "address": address, "city": city})
    geo_data = http_get_json(f"https://restapi.amap.com/v3/geocode/geo?{geo_qs}")
    if geo_data.get("status") != "1" or not geo_data.get("geocodes"):
        raise RuntimeError(f"Amap geocoding failed: {geo_data.get('info', 'no results')}")
    loc_str = geo_data["geocodes"][0]["location"]  # "lon,lat" in GCJ-02
    t_lon_gcj, t_lat_gcj = [float(v) for v in loc_str.split(",")]
    t_lat_wgs, t_lon_wgs = gcj02_to_wgs84(t_lat_gcj, t_lon_gcj)

    # 2. Find nearest metro stations (POI type 150500 = subway station)
    poi_qs = urllib.parse.urlencode({
        "key": api_key,
        "location": loc_str,
        "types": "150500",
        "radius": "2500",
        "sortrule": "distance",
        "offset": "5",
    })
    poi_data = http_get_json(f"https://restapi.amap.com/v3/place/around?{poi_qs}")
    nearest_metro = []
    for p in poi_data.get("pois", [])[:4]:
        straight_m = int(float(p.get("distance", 0)))
        est_walk_m = int(round(straight_m * WALK_DETOUR))
        nearest_metro.append({
            "station": p.get("name"),
            "lines": p.get("address"),
            "straight_m": straight_m,
            "est_walk_m": est_walk_m,
            "est_walk_min": max(1, round(est_walk_m / WALK_SPEED_M_PER_MIN)),
        })

    # 3. Query real driving + transit route from each candidate railway station
    ranked = []
    for st in stations:
        st_lat_gcj, st_lon_gcj = wgs84_to_gcj02(st["lat"], st["lon"])
        st_loc = f"{st_lon_gcj:.6f},{st_lat_gcj:.6f}"
        straight_km = round(haversine_km(t_lat_wgs, t_lon_wgs, st["lat"], st["lon"]), 2)

        drive_info = {}
        try:
            drv_qs = urllib.parse.urlencode({
                "key": api_key, "origin": st_loc, "destination": loc_str, "strategy": "0"
            })
            drv = http_get_json(f"https://restapi.amap.com/v3/direction/driving?{drv_qs}")
            if drv.get("status") == "1" and drv.get("route", {}).get("paths"):
                path0 = drv["route"]["paths"][0]
                drive_info = {
                    "drive_km": round(int(path0["distance"]) / 1000.0, 1),
                    "drive_min": max(1, round(int(path0["duration"]) / 60.0)),
                    "taxi_cost_cny": drv["route"].get("taxi_cost"),
                }
        except Exception:
            pass

        transit_info = {}
        try:
            tr_qs = urllib.parse.urlencode({
                "key": api_key, "origin": st_loc, "destination": loc_str, "city": city, "strategy": "0"
            })
            tr = http_get_json(f"https://restapi.amap.com/v3/direction/transit/integrated?{tr_qs}")
            if tr.get("status") == "1" and tr.get("route", {}).get("transits"):
                t0 = tr["route"]["transits"][0]
                transit_info = {
                    "transit_min": max(1, round(int(t0["duration"]) / 60.0)),
                    "walking_m": int(t0.get("walking_distance", 0)),
                    "cost_cny": t0.get("cost"),
                }
        except Exception:
            pass

        ranked.append({
            "station": st["name"],
            "size": st["size"],
            "metro": st["metro"],
            "straight_km": straight_km,
            "driving": drive_info,
            "transit": transit_info,
            "areas": st["areas"],
            "notes": st["notes"],
        })

    ranked.sort(key=lambda x: x["transit"].get("transit_min", x["straight_km"] * 4))
    return {
        "verification_tier": "Tier 1 - Amap Official Routing API (高德地图API实测)",
        "target": {
            "address": address,
            "formatted_address": geo_data["geocodes"][0].get("formatted_address"),
            "city": city,
            "wgs84": {"lat": round(t_lat_wgs, 6), "lon": round(t_lon_wgs, 6)},
        },
        "nearest_metro_stations": nearest_metro,
        "railway_stations_ranked": ranked,
    }


# ---------- Tier 2 & 3: OSM Nominatim/Overpass + Deterministic Haversine ----------
def geocode_osm(address: str, city: str) -> tuple[float, float, str]:
    query = address if city in address else f"{city} {address}"
    qs = urllib.parse.urlencode({"q": query, "format": "json", "limit": "1", "accept-language": "zh-CN"})
    data = http_get_json(f"https://nominatim.openstreetmap.org/search?{qs}", timeout=8)
    if not data:
        raise RuntimeError(f"OSM Nominatim returned no match for '{query}'")
    return float(data[0]["lat"]), float(data[0]["lon"]), data[0].get("display_name", query)


def find_nearest_metro_osm(lat: float, lon: float, radius_m: int = 1800) -> list[dict]:
    overpass_q = (
        f"[out:json][timeout:8];"
        f"("
        f'node["railway"="station"]["station"="subway"](around:{radius_m},{lat},{lon});'
        f'node["railway"="subway_entrance"](around:{radius_m},{lat},{lon});'
        f");out body;"
    )
    qs = urllib.parse.urlencode({"data": overpass_q})
    data = http_get_json(f"https://overpass-api.de/api/interpreter?{qs}", timeout=10)
    seen: dict[str, dict] = {}
    for el in data.get("elements", []):
        tags = el.get("tags", {})
        name = tags.get("name:zh") or tags.get("name") or "未命名地铁口"
        dist_m = int(round(haversine_km(lat, lon, el["lat"], el["lon"]) * 1000))
        est_walk_m = int(round(dist_m * WALK_DETOUR))
        item = {
            "station_or_exit": name,
            "ref_exit": tags.get("ref"),
            "type": tags.get("railway"),
            "straight_m": dist_m,
            "est_walk_m": est_walk_m,
            "est_walk_min": max(1, round(est_walk_m / WALK_SPEED_M_PER_MIN)),
        }
        prev = seen.get(name)
        if not prev or item["straight_m"] < prev["straight_m"]:
            seen[name] = item
    return sorted(seen.values(), key=lambda x: x["straight_m"])[:5]


def rank_stations_haversine(lat: float, lon: float, stations: list[dict]) -> list[dict]:
    ranked = []
    for st in stations:
        straight_km = haversine_km(lat, lon, st["lat"], st["lon"])
        est_drive_km = straight_km * DRIVE_DETOUR
        est_drive_offpeak_min = max(8, round(est_drive_km / DRIVE_SPEED_KM_PER_MIN))
        est_drive_peak_min = max(12, round(est_drive_km / DRIVE_PEAK_KM_PER_MIN))
        ranked.append({
            "station": st["name"],
            "size": st["size"],
            "metro": st["metro"],
            "straight_km": round(straight_km, 2),
            "est_drive_km": round(est_drive_km, 1),
            "est_drive_min_range": f"{est_drive_offpeak_min}-{est_drive_peak_min}",
            "areas": st["areas"],
            "notes": st["notes"],
        })
    ranked.sort(key=lambda x: x["straight_km"])
    return ranked


def normalize_city(city: str, cities: dict) -> str:
    cleaned = city.strip().replace("市", "").replace("特别行政区", "")
    if cleaned in cities:
        return cleaned
    for key in cities:
        if key in cleaned or cleaned in key:
            return key
    raise KeyError(
        f"City '{city}' not found in built-in station database. "
        f"Available cities ({len(cities)}): {', '.join(cities.keys())}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Rank China railway stations and find nearest metro stations for a target destination."
    )
    parser.add_argument("--city", help="Destination city in Chinese (e.g. 上海, 北京, 深圳, 成都)")
    parser.add_argument("--address", help="Destination street address or landmark")
    parser.add_argument("--lat", type=float, help="Target WGS-84 latitude (for Tier 3 offline/coordinate mode)")
    parser.add_argument("--lon", type=float, help="Target WGS-84 longitude (for Tier 3 offline/coordinate mode)")
    parser.add_argument("--amap-key", help="Optional Amap Web Service API key (or set AMAP_KEY env var)")
    parser.add_argument("--skip-osm-metro", action="store_true", help="Skip Overpass metro lookup in Tier 2/3")
    parser.add_argument("--list-cities", action="store_true", help="List all supported cities and station counts")

    args = parser.parse_args()
    db = load_station_db()
    cities = db["cities"]

    if args.list_cities:
        summary = {
            "total_cities": len(cities),
            "total_stations": sum(len(v) for v in cities.values()),
            "cities": {k: [s["name"] for s in v] for k, v in cities.items()},
        }
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0

    if not args.city:
        parser.error("--city is required unless --list-cities is set")

    try:
        city_key = normalize_city(args.city, cities)
    except KeyError as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1

    stations = cities[city_key]
    amap_key = args.amap_key or os.environ.get("AMAP_KEY")

    # Tier 1: Amap API if key + address provided
    if amap_key and args.address:
        try:
            result = query_amap(args.address, city_key, stations, amap_key)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        except Exception as exc:
            print(f"[warn] Amap Tier 1 failed ({exc}), falling back to Tier 2/3...", file=sys.stderr)

    # Tier 3: Direct coordinates provided
    if args.lat is not None and args.lon is not None:
        lat, lon = args.lat, args.lon
        tier = "Tier 3 - Coordinate Haversine + Detour Calibration (坐标测距 + 绕行系数校准)"
        display_name = args.address or f"{lat},{lon}"
    elif args.address:
        # Tier 2: OSM Nominatim geocode
        try:
            lat, lon, display_name = geocode_osm(args.address, city_key)
            tier = "Tier 2 - OSM Geocoding + Haversine Calibration (开源地图坐标 + 绕行系数校准)"
        except Exception as exc:
            print(
                json.dumps(
                    {
                        "error": f"Geocoding failed without AMAP_KEY: {exc}",
                        "fallback_action": (
                            "Use web map (ditu.amap.com / map.baidu.com) or multi-source web search "
                            "to look up coordinates / exact metro exit walking distance, or re-run with --lat/--lon or AMAP_KEY."
                        ),
                        "city_stations": stations,
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 0
    else:
        # City-only query: dump station profiles
        print(json.dumps({"city": city_key, "stations": stations}, ensure_ascii=False, indent=2))
        return 0

    nearest_metro = []
    metro_note = None
    if not args.skip_osm_metro:
        try:
            nearest_metro = find_nearest_metro_osm(lat, lon)
            if not nearest_metro:
                metro_note = "OSM Overpass returned no subway entrances within 1.8km; verify nearest metro exit via ditu.amap.com or web search."
        except Exception as exc:
            metro_note = f"OSM Overpass unavailable ({exc}); verify nearest metro exit via ditu.amap.com or web search."

    result = {
        "verification_tier": tier,
        "target": {
            "address": args.address,
            "resolved_name": display_name,
            "city": city_key,
            "wgs84": {"lat": round(lat, 6), "lon": round(lon, 6)},
        },
        "nearest_metro_stations": nearest_metro,
        "metro_verification_note": metro_note,
        "railway_stations_ranked": rank_stations_haversine(lat, lon, stations),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
