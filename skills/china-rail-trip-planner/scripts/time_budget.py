#!/usr/bin/env python3
"""
Deterministic time-budget calculator for China high-speed rail trip planning.

Computes comfortable, tight, and hard-cutoff arrival/departure windows based on
event times, last-mile transit duration, station size, day of week, and rail time.
Uses Python standard library only.
"""

import argparse
import json
import sys
from datetime import datetime, timedelta


STATION_BUFFERS = {
    # exit_min: deboarding to metro/taxi pickup
    # board_min: arriving at station entrance to gate closing (12306 closes 3-5 min before departure)
    "medium": {"exit_min": 12, "board_min": 20},
    "large": {"exit_min": 18, "board_min": 28},
}


def parse_hhmm(value: str) -> datetime:
    try:
        return datetime.strptime(value.strip(), "%H:%M")
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"Invalid time '{value}', expected HH:MM") from exc


def fmt_hhmm(dt: datetime, base_date: datetime) -> str:
    day_diff = (dt.date() - base_date.date()).days
    suffix = f" (+{day_diff}d)" if day_diff > 0 else (f" ({day_diff}d)" if day_diff < 0 else "")
    return dt.strftime("%H:%M") + suffix


def is_rush_hour(dt: datetime, day_of_week: str | None) -> tuple[bool, str | None]:
    if day_of_week in {"sat", "sun"}:
        return False, None
    minutes = dt.hour * 60 + dt.minute
    if 7 * 60 + 30 <= minutes <= 9 * 60 + 30:
        return True, "Weekday morning rush hour (07:30-09:30): prefer metro over taxi."
    if 17 * 60 <= minutes <= 19 * 60 + 30:
        if day_of_week == "fri":
            return True, "Friday evening rush hour (17:00-19:30): severe road congestion expected; strongly prefer metro."
        return True, "Weekday evening rush hour (17:00-19:30): prefer metro over taxi."
    return False, None


def calculate_budget(args: argparse.Namespace) -> dict:
    base = datetime(2026, 1, 1)
    event_start = base.replace(hour=args.event_start.hour, minute=args.event_start.minute)
    buffers = STATION_BUFFERS[args.station_size]
    exit_min = buffers["exit_min"]
    board_min = buffers["board_min"]

    # Taxi rush-hour penalty
    rush_flag, rush_note = is_rush_hour(event_start - timedelta(minutes=args.last_mile_min), args.day_of_week)
    taxi_extra = 20 if (args.mode == "taxi" and rush_flag) else (10 if args.mode == "taxi" else 0)
    effective_last_mile = args.last_mile_min + taxi_extra

    # Outbound station arrival targets
    hard_cutoff_arr = event_start - timedelta(minutes=exit_min + effective_last_mile + 5)
    tight_arr = event_start - timedelta(minutes=exit_min + effective_last_mile + 15)
    comfortable_arr = event_start - timedelta(minutes=exit_min + effective_last_mile + 35)

    result: dict = {
        "inputs": {
            "event_start": args.event_start.strftime("%H:%M"),
            "event_end": args.event_end.strftime("%H:%M") if args.event_end else None,
            "last_mile_min": args.last_mile_min,
            "effective_last_mile_min": effective_last_mile,
            "mode": args.mode,
            "station_size": args.station_size,
            "day_of_week": args.day_of_week,
            "rail_duration_min": args.rail_duration_min,
            "home_to_origin_min": args.home_to_origin_min,
        },
        "outbound": {
            "comfortable_station_arrival_by": fmt_hhmm(comfortable_arr, base),
            "tight_station_arrival_by": fmt_hhmm(tight_arr, base),
            "hard_cutoff_station_arrival_by": fmt_hhmm(hard_cutoff_arr, base),
            "query_arrival_window_start": fmt_hhmm(event_start - timedelta(minutes=exit_min + effective_last_mile + 180), base),
            "query_arrival_window_end": fmt_hhmm(hard_cutoff_arr + timedelta(minutes=10), base),
        },
        "warnings": [],
    }

    if rush_note:
        result["warnings"].append(rush_note)

    if args.rail_duration_min:
        rail_td = timedelta(minutes=args.rail_duration_min)
        comp_dep = comfortable_arr - rail_td
        tight_dep = tight_arr - rail_td
        result["outbound"]["recommended_origin_departure"] = {
            "comfortable_by": fmt_hhmm(comp_dep, base),
            "tight_by": fmt_hhmm(tight_dep, base),
        }
        if args.home_to_origin_min:
            pre_train = timedelta(minutes=args.home_to_origin_min + board_min)
            result["outbound"]["leave_origin_address_by"] = {
                "comfortable": fmt_hhmm(comp_dep - pre_train, base),
                "tight": fmt_hhmm(tight_dep - pre_train, base),
            }

    if args.event_end:
        event_end = base.replace(hour=args.event_end.hour, minute=args.event_end.minute)
        if event_end <= event_start:
            event_end += timedelta(days=1)

        return_rush, return_rush_note = is_rush_hour(event_end, args.day_of_week)
        return_taxi_extra = 15 if (args.mode == "taxi" and return_rush) else (5 if args.mode == "taxi" else 0)
        return_last_mile = args.last_mile_min + return_taxi_extra

        tight_ret_dep = event_end + timedelta(minutes=return_last_mile + board_min)
        comfortable_ret_dep = event_end + timedelta(minutes=return_last_mile + board_min + 20)

        ret_block: dict = {
            "query_departure_from": fmt_hhmm(event_end - timedelta(minutes=30), base),
            "tight_return_departure_after": fmt_hhmm(tight_ret_dep, base),
            "comfortable_return_departure_after": fmt_hhmm(comfortable_ret_dep, base),
        }

        if return_rush_note and return_rush_note not in result["warnings"]:
            result["warnings"].append(f"Return window: {return_rush_note}")

        if args.check_return_train:
            train_dep = base.replace(hour=args.check_return_train.hour, minute=args.check_return_train.minute)
            if train_dep < event_start:
                train_dep += timedelta(days=1)
            leave_venue_latest = train_dep - timedelta(minutes=return_last_mile + board_min)
            can_stay_full = leave_venue_latest >= event_end
            verdict = {
                "train_departure": fmt_hhmm(train_dep, base),
                "latest_leave_venue_time": fmt_hhmm(leave_venue_latest, base),
                "can_stay_until_event_end": can_stay_full,
            }
            if not can_stay_full:
                early_min = int((event_end - leave_venue_latest).total_seconds() // 60)
                verdict["early_leave_minutes_required"] = early_min
                verdict["note"] = f"Must leave venue ~{early_min} min early (by {fmt_hhmm(leave_venue_latest, base)})."
            else:
                slack_min = int((leave_venue_latest - event_end).total_seconds() // 60)
                verdict["slack_minutes_after_event"] = slack_min
                verdict["note"] = f"Can stay until event end with ~{slack_min} min extra slack."

            if args.rail_duration_min:
                est_home_station_arr = train_dep + timedelta(minutes=args.rail_duration_min)
                verdict["estimated_origin_station_arrival"] = fmt_hhmm(est_home_station_arr, base)
                arr_minutes = est_home_station_arr.hour * 60 + est_home_station_arr.minute
                if est_home_station_arr.date() > base.date() or arr_minutes >= 22 * 60 + 45:
                    result["warnings"].append(
                        f"Late-night return arrival ({fmt_hhmm(est_home_station_arr, base)}): "
                        "origin-city metro lines are likely closed; plan ride-hailing or taxi in advance."
                    )

            ret_block["checked_return_train"] = verdict

        result["return"] = ret_block

    return result


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Calculate outbound and return time budgets for China HSR trips."
    )
    parser.add_argument("--event-start", required=True, type=parse_hhmm, help="Event start time (HH:MM)")
    parser.add_argument("--event-end", type=parse_hhmm, help="Event end time (HH:MM), optional for one-way")
    parser.add_argument("--last-mile-min", required=True, type=int, help="Transit minutes between destination station and venue")
    parser.add_argument("--mode", choices=["metro", "taxi"], default="metro", help="Last-mile transport mode")
    parser.add_argument("--station-size", choices=["medium", "large"], default="medium", help="Destination railway station scale")
    parser.add_argument(
        "--day-of-week",
        choices=["mon", "tue", "wed", "thu", "fri", "sat", "sun"],
        help="Day of week for rush-hour risk check",
    )
    parser.add_argument("--rail-duration-min", type=int, help="Typical HSR ride duration in minutes")
    parser.add_argument("--home-to-origin-min", type=int, help="Minutes from user's starting location to origin railway station")
    parser.add_argument("--check-return-train", type=parse_hhmm, help="Evaluate a specific return train departure time (HH:MM)")

    args = parser.parse_args()
    output = calculate_budget(args)
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
