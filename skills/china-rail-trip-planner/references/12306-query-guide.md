# 12306 Live Ticket Query Guide

## Table of Contents
1. [Endpoint & Compliance Rules](#endpoint--compliance-rules)
2. [City-Level Query Strategy](#city-level-query-strategy)
3. [Data Fields to Capture](#data-fields-to-capture)
4. [Fallback Query Rules](#fallback-query-rules)
5. [Browser Subagent Prompt Template](#browser-subagent-prompt-template)

---

## Endpoint & Compliance Rules

- **Official public inquiry URL**: `https://kyfw.12306.cn/otn/leftTicket/init`
- **No authentication**: Do not log in or prompt the user for 12306 credentials during ticket lookup.
- **Anti-bot & CAPTCHA rule**: Never attempt to solve, wait out, or bypass any CAPTCHA or human-verification gate. If blocked or gated, stop immediately and tell the user clearly.
- **Data integrity**: Only report train numbers, times, prices, and remaining seat counts directly observed on the loaded 12306 table. Never extrapolate or fabricate seat availability from cached web pages.

---

## City-Level Query Strategy

When querying a multi-station destination city (Shanghai, Beijing, Guangzhou, Shenzhen, Hangzhou, Nanjing, Chengdu, Wuhan, Xi'an, etc.):

1. **Outbound**: Set departure to the user's specific origin station (e.g., `杭州西`) and destination to the **city-level entry** (e.g., `上海`).
   - Why: City-level search returns all destination stations (`上海南`, `上海虹桥`, `上海站`, `上海松江`) in one query, revealing immediately whether the closest station has direct trains and exposing faster/closer alternatives.
   - Note: 12306 may still include other stations in the origin city; apply the page's origin-station checkbox filter (e.g., check only `杭州西`) so results strictly match the user's origin.
2. **Return**: Set departure to the **city-level entry** (e.g., `上海`) and destination to the user's preferred origin station (e.g., `杭州西`), then filter arrival station strictly to `杭州西`.

---

## Data Fields to Capture

For every candidate train inside the target window (plus 1-2 boundary trains immediately before/after the window):

| Field | Detail |
| :--- | :--- |
| Train No. | e.g., `C3088`, `G3068`, `C3059` |
| Departure & Arrival Stations | Exact station names (distinguish `上海南` vs `上海虹桥` vs `上海松江`) |
| Departure & Arrival Time | `HH:MM` (note `+1` if next-day arrival) |
| Duration | `HH:MM` |
| Seat Availability | `商务座/特等座`, `一等座`, `二等座`, `无座` (`有` / exact number / `候补` / `无`) |
| Ticket Prices | Read from 12306 table cell accessibility labels (`票价`) or click-to-display fare row when available |

---

## Fallback Query Rules

Run fallback searches automatically when the primary return query has **zero or inconvenient** late-evening options:

1. **Alternate Origin-City Station Fallback**: Query `Destination City -> Origin City` (city-level) after `event_end` to check if late trains still run to a sister station (e.g., `杭州东` or `杭州` instead of `杭州西`).
2. **Next-Morning Return Fallback**: Query `Date + 1` from `06:30` to `10:30` to the user's preferred station so the user can weigh an overnight hotel stay against an early-leave rush.
3. **Transfer Warning**: If no direct train serves the nearest station at any time of day, explicitly state `"No direct trains from <Origin> to <Nearest Station>"` and promote the second-best station with direct service.

---

## Browser Subagent Prompt Template

Use this structure when delegating live 12306 lookup to a browser agent:

```text
Go to https://kyfw.12306.cn/otn/leftTicket/init (do NOT log in; if a CAPTCHA appears or the page is blocked, stop immediately and report BLOCKED).

1. Outbound on <YYYY-MM-DD>:
   - Departure: <ORIGIN_STATION>
   - Destination: <DEST_CITY> (city-level)
   - Filter departure station strictly to <ORIGIN_STATION>.
   - Record all trains arriving between <ARR_START> and <ARR_END> (plus 1-2 boundary trains), with: train number, departure station, arrival station, depart time, arrive time, duration, seat availability (商务座/特等座, 一等座, 二等座, 无座), and prices (from cell labels / fare rows).
   - Explicitly note which destination stations have zero direct trains.

2. Return on <YYYY-MM-DD> (if round-trip):
   - Departure: <DEST_CITY> (city-level)
   - Destination: <ORIGIN_STATION>
   - Filter arrival station strictly to <ORIGIN_STATION>.
   - Record all trains departing from <RET_START> through the very last train of the day. Highlight the very last train.

3. Fallback (ONLY if fewer than 2 return trains depart after <EVENT_END>):
   - Check <YYYY-MM-DD> from <DEST_CITY> to <ORIGIN_CITY> departing after <EVENT_END>.
   - Check <NEXT_DATE> morning (06:30-10:30) from <DEST_CITY> to <ORIGIN_STATION>.
```
