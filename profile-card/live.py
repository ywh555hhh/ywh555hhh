"""Collect public GitHub contribution data and Steam activity over the last 14 days."""
import datetime as dt
from concurrent.futures import ThreadPoolExecutor
import re
import time
from sources import portraits, stickers, read
import json, os, subprocess, urllib.parse, urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parent
ZONE = dt.timezone(dt.timedelta(hours=8))
TODAY = dt.datetime.now(ZONE).date()
FRIEND_CODE = 797682860
STEAM_ID = str(76561197960265728 + FRIEND_CODE)
DATA = ROOT / 'build'


def graphql(fields):
    query='query{user(login:"ywh555hhh"){'+fields+'}}'
    result=json.loads(subprocess.check_output(['gh','api','graphql','-f','query='+query]))
    if result.get("errors"):raise RuntimeError("GitHub stats unavailable")
    return result['data']['user']

def github(day):
    u=graphql("createdAt contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}")
    joined=dt.datetime.fromisoformat(u['createdAt']).astimezone(ZONE).date()
    # Calendar year windows do not overlap. Never add PRs or issues to the commit count.
    fields=' '.join('y%d:contributionsCollection(from:"%d-01-01T00:00:00Z",to:"%d-12-31T23:59:59Z"){totalCommitContributions}'%(y,y,y)
                    for y in range(joined.year,day.year+1))
    counts=graphql(fields)
    return dict(day=str(day),joined=str(joined),commits=sum(v['totalCommitContributions'] for v in counts.values()),
                calendar=u['contributionsCollection']['contributionCalendar'])

def top_games(response):
    """Pick up to four active games from a single Steam recent-games response."""
    if not isinstance(response, dict):
        raise ValueError("Invalid Steam response")
    if response.get("total_count") == 0 and not response.get("games"):
        return []
    games = response.get("games")
    if not isinstance(games, list) or (not games and response.get("total_count")):
        raise ValueError("Recent games unavailable")
    if any(g.get("playtime_2weeks") is None for g in games):
        raise ValueError("Steam did not provide recent playtime")
    rows = {}
    for game in games:
        minutes = int(game.get("playtime_2weeks") or 0)
        if minutes < 0: raise ValueError("Negative Steam minutes")
        if minutes == 0:
            continue
        app = int(game["appid"])
        name = str(game.get("name") or f"Steam App {app}")
        if app not in rows or rows[app]["minutes"] < minutes:
            rows[app] = dict(id=app, name=name, minutes=minutes)
    return sorted(rows.values(), key=lambda row: (-row["minutes"], row["id"]))[:4]


def fetch_games():
    account = os.environ.get("STEAM_USER_ID", "").strip()
    if account != STEAM_ID:
        raise ValueError("STEAM_USER_ID must match the displayed friend's SteamID64")
    params = urllib.parse.urlencode({
        "key": os.environ["STEAM_TOKEN"], "steamid": account,
        "count": 0, "format": "json",
    })
    endpoint = "https://api.steampowered.com/IPlayerService/GetRecentlyPlayedGames/v1/"
    for attempt in range(3):
        try:
            with urllib.request.urlopen(endpoint + "?" + params, timeout=25) as res:
                return top_games(json.load(res)["response"])
        except (OSError, KeyError, ValueError, TypeError):
            if attempt < 2:
                time.sleep(2 ** attempt)
    raise RuntimeError("No valid Steam response. Keeping the previous card.") from None


def cover(row):
    app = row["id"]
    file = DATA / f"{app}header.jpg"
    file.unlink(missing_ok=True)
    urls = [f"https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{app}/header.jpg"]
    try:
        meta = json.loads(read(f"https://store.steampowered.com/api/appdetails?appids={app}&filters=basic&l=english"))
        current = meta[str(app)]["data"]["header_image"]
        if re.fullmatch(r"https://[a-z0-9.-]+\.steamstatic\.com/[^ ]+", current):
            urls.insert(0,current)
    except (OSError, ValueError, KeyError, TypeError):
        pass
    for url in urls:
        try:
            raw = read(url, limit=2_000_000, attempts=2)
            if raw.startswith(b"\xff\xd8"):
                file.write_bytes(raw)
                return
        except (OSError, ValueError):
            pass
    print("::warning::Steam cover unavailable, using logo for", app)


def main():
    DATA.mkdir(exist_ok=True)
    file = DATA / "live.json"
    file.unlink(missing_ok=True)
    rows = fetch_games()
    info = github(TODAY)
    print("Steam (app ID, minutes):", [(g["id"],g["minutes"]) for g in rows], flush=True)
    print("GitHub:",info["commits"],info["calendar"]["totalContributions"], flush=True)
    with ThreadPoolExecutor(4) as pool:
        covers = list(pool.submit(cover, row) for row in rows)
        info.update(games=rows, people=portraits(), stickers=stickers(TODAY), friend=FRIEND_CODE)
        for job in covers:
            job.result()
    if dt.datetime.now(ZONE).date() != TODAY:
        raise RuntimeError("Shanghai date changed during collection, retry")
    file.write_text(json.dumps(info), "utf8")


if __name__ == "__main__":
    main()
