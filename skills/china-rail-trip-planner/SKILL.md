---
name: china-rail-trip-planner
description: End-to-end China high-speed rail (HSR / 12306) trip and station planner covering 43 major Chinese cities (120 stations) from text queries or event invitation posters/screenshots. Verifies exact venue-to-metro and station proximity via a 4-tier distance verification engine (Amap API, web maps, OSM+Haversine calibration, and cross-verified search), back-calculates exact departure/arrival time budgets, queries live 12306 schedules, fares, and seat availability, and recommends outbound and return train combos. Use whenever the user asks which train station is closest to an address or venue, uploads an event/meeting/dinner poster to plan rail travel, asks which train or ticket to buy from A to B, asks when to leave or how to catch a return train, or needs round-trip China HSR planning (查高铁票、离哪个高铁站最近、从哪到哪买什么票、几点出发、活动行程规划、12306查余票).
---

# China Rail Trip Planner

Plan door-to-door intercity China railway trips—especially event-anchored day trips or round trips—by combining verified venue-to-metro proximity, 43-city hub knowledge, deterministic time-budgeting, and live 12306 schedule/ticket verification.

## Workflow Overview

Execute these five steps in order:

1. **Parse Trip & Event Constraints** — Extract origin, destination address, date, time window, and preferences from user text and/or uploaded images.
2. **Verify Venue-to-Metro Distance & Rank Destination Stations** — Run `scripts/geo_distance.py` and follow the 4-tier distance verification ladder across candidate stations in the destination city.
3. **Calculate Time Budgets** — Run `scripts/time_budget.py` to compute safe, tight, and cutoff arrival/departure windows.
4. **Query Live 12306 Schedules & Tickets** — Use browser automation on 12306 public ticket search (no login) to verify real direct trains, fares, and remaining seats.
5. **Deliver Actionable Recommendation** — Present a structured station comparison (with distance verification source), outbound/return ticket tables, best combo, and last-mile/late-night warnings.

---

## Step 1: Parse Trip & Event Constraints

Extract from user text and any uploaded poster, calendar screenshot, or invitation image:

- **Origin**: City or specific departure station (e.g., `杭州西`, `北京南`, `深圳福田`).
- **Destination address / venue**: Exact street address or landmark (e.g., `上海市徐汇区华亭路72号`).
- **Travel date(s)**: Resolve relative dates ("tomorrow", "this Friday") against the current local date and identify day of week (Friday evenings and Sunday evenings have severe traffic and tight tickets).
- **Event window**: Start time and end time (e.g., `18:00–21:00`), or desired arrival/departure window.
- **Trip type & preferences**: Round-trip same day vs overnight vs one-way; metro vs taxi; seat class; luggage/mobility needs.

If critical inputs are missing (e.g., no origin city and no date), ask one brief clarifying question before querying tickets. Otherwise proceed directly.

---

## Step 2: Verify Venue-to-Metro Distance & Rank Destination Stations

Never guess walking distance to a metro station or rank railway stations solely by straight-line distance. Follow [references/distance-verification-guide.md](references/distance-verification-guide.md) and execute the 4-tier verification ladder:

1. **Run `scripts/geo_distance.py`** first:
   ```bash
   python scripts/geo_distance.py --city 上海 --address "上海市徐汇区华亭路72号"
   ```
   - **Tier 1 (Exact)**: If `AMAP_KEY` env var is configured, the script automatically queries Amap Web Service API for street-level geocoding, nearest metro stations, and real transit/driving routes to every station in the city.
   - **Tier 2/3 (Zero-API-key)**: Without `AMAP_KEY`, the script geocodes via OSM Nominatim, searches nearby subway entrances via Overpass, and ranks all railway stations in [references/china_stations.json](references/china_stations.json) (43 cities, 120 stations) using Haversine distance calibrated by urban detour factors (`walk x1.30`, `drive x1.35`).
   - **Coordinate Mode**: If OSM misses a Chinese street number, obtain coordinates or exact walking/metro routes via browser web map (`https://ditu.amap.com` / `https://map.baidu.com`, no login) or cross-verified web search (`"<地址> 最近地铁站 几号口 步行 几米"`), then optionally re-run with `--lat` and `--lon` for deterministic station ranking.
2. **Evaluate top 2–4 stations across four dimensions**:
   - Nearest metro station, exact exit, and walking minutes to the venue.
   - **Direct (0-transfer) metro line** vs multi-transfer routes.
   - Normal vs peak-hour driving time (`07:30–09:30`, `17:00–19:30`, especially Friday evening).
   - **Actual direct-train coverage from the user's origin station** (verified in Step 4).
3. Consult [references/major-hub-playbook.md](references/major-hub-playbook.md) covering **43 major Chinese HSR cities** across all 7 regions (East, North, South/HK, Central, Southwest, Northwest, Northeast) for newly opened HSR corridors, metro bottlenecks, and cross-border immigration buffers (e.g., 香港西九龙 requires >=45 min).

---

## Step 3: Calculate Time Budgets

Run the bundled deterministic calculator before filtering trains so buffer math is exact:

```bash
python scripts/time_budget.py \
  --event-start 18:00 \
  --event-end 21:00 \
  --last-mile-min 20 \
  --station-size medium \
  --mode metro \
  --day-of-week fri \
  --rail-duration-min 80
```

Use `--check-return-train HH:MM` to test whether a specific return train allows staying until event end or requires leaving early:

```bash
python scripts/time_budget.py \
  --event-start 18:00 \
  --event-end 21:00 \
  --last-mile-min 20 \
  --station-size medium \
  --mode metro \
  --rail-duration-min 79 \
  --check-return-train 21:35
```

Match `--station-size` (`large` vs `medium`) to the `size` field reported by `scripts/geo_distance.py` / `references/china_stations.json`.

---

## Step 4: Query Live 12306 Schedules & Tickets

Always verify live schedules, remaining seat counts, and fares via the official public 12306 ticket inquiry page (`https://kyfw.12306.cn/otn/leftTicket/init`) rather than relying on cached web snippets.

Read [references/12306-query-guide.md](references/12306-query-guide.md) before launching browser automation. Key rules:

- **Query at city level, then filter**: Query `<ORIGIN_STATION>` to `<DEST_CITY>` (e.g., `杭州西` → `上海`) and filter strictly by origin station so every valid destination station is discovered in one pass.
- **No login required**: Use the public left-ticket inquiry page directly. Never ask for or enter user credentials.
- **Strict anti-bot compliance**: Never attempt to solve or bypass CAPTCHAs or anti-bot challenges. If 12306 presents a CAPTCHA or is unreachable, stop and inform the user clearly.
- **Verify return & fallback options**:
  - Check all return trains from `event_end - 30m` through the very last train of the day.
  - If no suitable return train exists to the preferred origin station after the event, automatically check: (a) late trains to sister stations in the origin city, and (b) next-morning trains (`06:30–10:30`).

---

## Step 5: Deliver Actionable Recommendation

Format the final answer using [references/output-template.md](references/output-template.md). Every recommendation must clearly provide:

1. **Optimal station & verified distance source** (comparison table + explicit verification tier label: Amap API / web map / OSM+Haversine+search).
2. **Curated outbound trains** (2–4 options spanning comfortable, balanced, and tight, with live seats & fares).
3. **Exact departure guidance** (both train departure and door-to-door leave-home time).
4. **Curated return trains** (explicitly flagging early-leave minutes vs full-event stay, plus the last train of the day).
5. **Best Combo + Practical Warnings** (rush-hour metro vs taxi advice, late-night arrival ride-hailing warning when local metro is closed, and live-availability reminder).
