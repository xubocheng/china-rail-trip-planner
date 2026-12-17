# Target-to-Metro & Station Distance Verification Guide

## Table of Contents
1. [Why Naive Distance Estimation Fails](#why-naive-distance-estimation-fails)
2. [4-Tier Verification Ladder](#4-tier-verification-ladder)
3. [Running geo_distance.py](#running-geo_distancepy)
4. [Transparent Confidence Labeling](#transparent-confidence-labeling)

---

## Why Naive Distance Estimation Fails

Never guess walking minutes to a metro station from memory alone:

- **Straight-line vs walking distance**: Urban walking routes average **1.25x–1.35x** straight-line distance (and can exceed **2.0x** across rivers, elevated expressways, railway corridors, or gated campuses).
- **Station center vs exit**: Large transfer hubs (e.g., 人民广场, 徐家汇, 静安寺, 车公庙, 西直门) span 400–800 meters underground; picking the wrong exit adds 8–12 minutes of walking.
- **Map data bias**: OpenStreetMap (OSM) has uneven Chinese street-number coverage, while Amap (高德) and Baidu Map have street-number precision.

---

## 4-Tier Verification Ladder

Always climb from the highest available tier downwards; stop as soon as you have verified both (a) nearest metro station + exit + walking minutes, and (b) transit & driving time from each candidate railway station.

| Tier | Method | Precision | When to Use |
| :--- | :--- | :--- | :--- |
| **Tier 1 (Best)** | `scripts/geo_distance.py` with `AMAP_KEY` (Amap Web Service API) | Street-level exact walking meters, real metro routing & live-calibrated driving time | Whenever `AMAP_KEY` env var is available |
| **Tier 2** | Browser Web Map (`https://ditu.amap.com` or `https://map.baidu.com`, no login) | Exact walking route, exact exit number, exact metro transfer count & driving km | When `AMAP_KEY` is unset AND address is obscure, newly built, or user demands exact exit/meters |
| **Tier 3** | `scripts/geo_distance.py` (Zero-key OSM Nominatim + Overpass + 43-city station DB, or `--lat/--lon`) | Exact Haversine geodesic distance x calibrated urban detour (`walk x1.30`, `drive x1.35`) + nearby subway entrances | Default fast programmatic check without API keys |
| **Tier 4 (Fallback)** | Multi-query cross-verified web search (`"<地址> 最近地铁站 几号口 步行 几米"` + `"<地址> 到 <高铁站> 地铁 打车 公里"`) + `geo_distance.py --city` | High reliability for known venues/roads; lower precision for obscure door numbers | When OSM lacks the street number and web map is blocked/unnecessary |

---

## Running `geo_distance.py`

### 1. List all 43 supported cities & 120 stations
```bash
python scripts/geo_distance.py --list-cities
```

### 2. Tier 1 (Exact Amap API, if `AMAP_KEY` is configured)
```bash
AMAP_KEY=your_key python scripts/geo_distance.py --city 上海 --address "徐汇区华亭路72号"
```

### 3. Tier 2/3 (Zero-API-key OSM geocode + Overpass nearest metro + 43-city station ranking)
```bash
python scripts/geo_distance.py --city 上海 --address "上海市徐汇区华亭路72号"
```

### 4. Tier 3 Offline/Coordinate Mode (when coordinates were obtained from map/search)
```bash
python scripts/geo_distance.py --city 上海 --address "华亭路72号" --lat 31.2127 --lon 121.4519
```

---

## Transparent Confidence Labeling

Always state how distances were verified in the output (1 short line under the station comparison table) so the user knows the precision level:

- `数据来源：高德 API 实测路径规划` (Tier 1)
- `数据来源：网页地图实测步行/地铁路线` (Tier 2)
- `数据来源：地理坐标测距（绕行系数校准）+ 联网多源核验` (Tier 3/4)

If the destination is a brand-new industrial park, hotel, or suburban campus where exit walking distance is uncertain, explicitly advise the user to double-check the exact metro exit in Amap/Baidu Map upon arrival.
