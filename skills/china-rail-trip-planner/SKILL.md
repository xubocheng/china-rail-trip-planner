---
name: china-rail-trip-planner
description: End-to-end China high-speed rail (HSR / 12306) trip and station planner from text queries or event invitation posters/screenshots. Identifies the optimal railway station near a destination address (balancing distance, direct metro vs transfers, rush-hour taxi risk, and actual direct train availability), back-calculates exact departure/arrival time budgets, queries live 12306 schedules, fares, and seat availability, and recommends outbound and return train combos. Use whenever the user asks which train station is closest to an address or venue, uploads an event/meeting/dinner poster to plan rail travel, asks which train or ticket to buy from A to B, asks when to leave or how to catch a return train, or needs round-trip China HSR planning (查高铁票、离哪个高铁站最近、从哪到哪买什么票、几点出发、活动行程规划、12306查余票).
---

# China Rail Trip Planner

Plan door-to-door intercity China railway trips—especially event-anchored day trips or round trips—by combining destination station proximity, last-mile transit reality, deterministic time-budgeting, and live 12306 schedule/ticket verification.

## Workflow Overview

Execute these five steps in order:

1. **Parse Trip & Event Constraints** — Extract origin, destination address, date, time window, and preferences from user text and/or uploaded images.
2. **Rank Destination Stations & Last-Mile Transit** — Compare candidate railway stations by distance, direct metro access, peak-hour road congestion, and real direct-train connectivity.
3. **Calculate Time Budgets** — Run `scripts/time_budget.py` to compute safe, tight, and cutoff arrival/departure windows.
4. **Query Live 12306 Schedules & Tickets** — Use browser automation on 12306 public ticket search (no login) to verify real direct trains, fares, and remaining seats.
5. **Deliver Actionable Recommendation** — Present a structured station comparison, outbound/return ticket tables, best combo, and last-mile/late-night warnings.

---

## Step 1: Parse Trip & Event Constraints

Extract the following parameters from user text and any uploaded poster, calendar screenshot, or invitation image:

- **Origin**: City or specific departure station (e.g., `杭州西`, `北京南`, `深圳福田`). If only a city or district is given, note the closest departure hub.
- **Destination address / venue**: Exact street address or landmark (e.g., `上海市徐汇区华亭路72号`).
- **Travel date(s)**: Resolve relative dates ("tomorrow", "this Friday") against the current local date and identify day of week (Friday evenings and Sunday evenings have severe traffic and tight tickets).
- **Event window**: Start time and end time (e.g., `18:00–21:00`), or desired arrival/departure window.
- **Trip type**: Round-trip same day, overnight return, or one-way.
- **Preferences**: Metro vs taxi, seat class (二等座 / 一等座 / 商务座), willingness to leave an event slightly early or stay overnight.

If critical inputs are missing (e.g., no origin city and no date), ask one brief clarifying question before querying tickets. Otherwise proceed directly.

---

## Step 2: Rank Destination Stations & Last-Mile Transit

Never recommend a railway station solely by straight-line distance. Evaluate the top 2–4 stations in the destination city across **four dimensions**:

1. **Nearest metro station to the venue**: Identify the exact metro station, line(s), exit, and walking minutes to the venue.
2. **Metro route from each railway station**: Prioritize **direct (0-transfer) metro lines** over shorter straight-line distances that require awkward transfers.
3. **Taxi time & rush-hour risk**: Estimate normal vs peak-hour drive time (weekday `07:30–09:30` and `17:00–19:30`, especially Friday evenings).
4. **Actual direct-train availability from origin**: A physically closer station is useless if the user's origin station has no direct trains to it (e.g., Hangzhou West has abundant direct trains to Shanghai South and Shanghai Hongqiao, but zero direct trains to Shanghai Station).

Consult [references/major-hub-playbook.md](references/major-hub-playbook.md) when planning trips involving multi-station hubs (Shanghai, Hangzhou, Beijing, Guangzhou, Shenzhen, Nanjing, Chengdu, Wuhan, Xi'an, Suzhou) so recently opened HSR corridors (such as 沪苏湖高铁 serving Shanghai South and Shanghai Songjiang) are accounted for accurately.

Use web search to verify exact nearest metro exits, walking times, and driving distances for the venue.

---

## Step 3: Calculate Time Budgets

Run the bundled deterministic calculator before filtering trains so buffer math is consistent and never guesses:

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

Adjust `--station-size` to `large` for mega-hubs (e.g., 上海虹桥, 北京南, 广州南, 杭州东, 深圳北, 南京南, 成都东) and `medium` for faster-egress stations (e.g., 上海南, 杭州西, 福田, 广州东).

---

## Step 4: Query Live 12306 Schedules & Tickets

Always verify live schedules, remaining seat counts, and fares via the official public 12306 ticket inquiry page (`https://kyfw.12306.cn/otn/leftTicket/init`) rather than relying on stale web snippets or memorized timetables.

Read [references/12306-query-guide.md](references/12306-query-guide.md) before launching browser automation. Key rules:

- **Query at city level, then filter**: Query from the specific origin station (or city) to the **city-level destination** (e.g., `杭州西` → `上海`) so every valid destination station (`上海南`, `上海虹桥`, `上海站`, `上海松江`) is discovered in one pass.
- **No login required**: Use the public left-ticket inquiry page directly. Never ask for or enter user credentials.
- **Strict anti-bot compliance**: Never attempt to solve or bypass CAPTCHAs or anti-bot challenges. If 12306 presents a CAPTCHA or is unreachable, stop and inform the user clearly.
- **Verify return & fallback options**:
  - For same-day returns after an evening event, check all trains departing from `event_end - 30m` through the very last train of the day.
  - If no suitable return train exists to the user's preferred origin station after the event, automatically check: (a) late trains to other stations in the origin city (e.g., `杭州东` / `杭州`), and (b) next-morning trains (`06:30–10:30`) to the user's preferred station.

---

## Step 5: Deliver Actionable Recommendation

Format the final answer using [references/output-template.md](references/output-template.md). Every recommendation must clearly answer five user questions:

1. **Which station is best and why** (comparison table with distance, metro, taxi, and direct-train verdict).
2. **Which outbound train to buy** (2–4 curated choices spanning comfortable, balanced, and tight options, with real-time seats and prices).
3. **When to leave** (both train departure time and practical door-to-door departure guidance).
4. **Which return train to buy** (clearly flagging any train that requires leaving the event early vs staying until the end, plus identifying the last train of the day).
5. **Best Combo + Practical Warnings** (rush-hour metro vs taxi advice, late-night arrival ride-hailing warning when origin-city metro is closed, and reminder that 12306 availability updates in real time).
