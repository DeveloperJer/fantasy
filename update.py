"""Pull data from ESPN and write site/data.json."""
import json
import os
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from espn_api.basketball import League

TZ = ZoneInfo("America/Los_Angeles")


def local_day(when):
    return when.astimezone(TZ).date()


def game_days(league):
    """Map ESPN scoring period -> calendar day, using the whole NBA schedule."""
    days = {}
    for team in league.pro_schedule.values():
        for period, games in team.items():
            if games:
                days[str(period)] = local_day(datetime.fromtimestamp(games[0]["date"] / 1000, TZ))
    return days


def games_for(player, days, start, end):
    games = []
    for key, split in player.stats.items():
        day = days.get(key)  # only single-game entries have numeric keys
        total = split.get("total") or {}
        if day and start <= day <= end and total.get("MIN", 0) > 0:
            games.append({"date": day.isoformat(), "points": split["applied_total"]})
    return sorted(games, key=lambda g: g["date"])


def average(games):
    return round(sum(g["points"] for g in games) / len(games), 1) if games else None


def build(league, picks, now):
    days = game_days(league)
    ids = {k.lower(): v for k, v in league.player_map.items() if isinstance(k, str)}
    results, everything, errors, seen = [], [], [], set()

    for pick in picks:
        try:
            name = pick["name"].strip()
            start = date.fromisoformat(pick["start"])
            end = date.fromisoformat(pick["end"]) if pick.get("end") else local_day(now)
            player_id = ids.get(name.lower())
            if player_id is None:
                errors.append(f"No player found named '{name}'. Check the spelling on ESPN.")
                continue
            player = league.player_info(playerId=player_id)
            games = games_for(player, days, start, end)
        except (KeyError, ValueError, AttributeError) as err:
            errors.append(f"Could not read pick {pick}: {err!r}")
            continue
        results.append({"name": player.name, "start": pick["start"], "end": pick.get("end"),
                        "games": games, "average": average(games)})
        for game in games:  # never count the same game twice
            if (player_id, game["date"]) not in seen:
                seen.add((player_id, game["date"]))
                everything.append(game)

    key = f"{league.year}_last_7"
    hot = []
    for p in league.free_agents(size=200):
        recent = p.stats.get(key, {}).get("applied_avg", 0)
        if recent:
            hot.append({"name": p.name, "team": p.proTeam, "last7": recent,
                        "season": p.avg_points, "injury": p.injuryStatus or ""})
    hot.sort(key=lambda p: p["last7"], reverse=True)

    return {"updated": now.astimezone(TZ).strftime("%b %d, %I:%M %p PT"),
            "picks": results, "streamerAverage": average(everything),
            "gamesCounted": len(everything), "freeAgents": hot[:25], "errors": errors}


def main():
    league = League(
        league_id=int(os.environ["LEAGUE_ID"]),
        year=int(os.environ.get("SEASON") or 2027),
        espn_s2=os.environ.get("ESPN_S2") or None,
        swid=os.environ.get("SWID") or None,
    )
    picks = json.loads(Path("picks.json").read_text())
    data = build(league, picks, datetime.now(TZ))
    Path("site/data.json").write_text(json.dumps(data, indent=1))


if __name__ == "__main__":
    main()
