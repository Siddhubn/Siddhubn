"""Render the profile streak card from GitHub calendar days (UTC)."""
import json
import os
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen

UTC = timezone.utc
DAY = timedelta(days=1)
ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets/build-pulse.svg"
TEMPLATE = r"""<svg xmlns="http://www.w3.org/2000/svg" width="444" height="88" viewBox="0 0 444 88" role="img" aria-labelledby="title desc">
<title id="title">Build Pulse, GitHub streak tracker</title><desc id="desc">Highest streak: {best} days. Current streak: {current} days.</desc>
<defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#171023"/><stop offset="1" stop-color="#0d0b17"/></linearGradient></defs>
<rect x=".5" y=".5" width="443" height="87" rx="13" fill="url(#bg)" stroke="#493469"/>
<path d="M13 1h82" stroke="#a57ae9" stroke-linecap="round"/>
<path d="M22 44l18-10 18 10-18 10z" fill="#a174e0" stroke="#c4a1f2"/>
<path d="M22 44v10l18 10V54z" fill="#35234e" stroke="#8758c0"/>
<path d="M58 44v10L40 64V54z" fill="#5e3e8e" stroke="#9870d4"/>
<path d="M31 39l18 10m0-10L31 49M40 54v10m9-15v10m-18-10v10" fill="none" stroke="#e0c6ff" stroke-opacity=".56" stroke-width=".7"/>
<circle cx="60" cy="30" r="2" fill="#c8a3fb"/><circle cx="18" cy="36" r="1.2" fill="#7850ab"/>
<text x="75" y="40" fill="#f2e9ff" font-family="monospace" font-weight="bold" font-size="15">BUILD PULSE</text>
<text x="75" y="58" fill="#b6a8c8" font-family="sans-serif" font-size="11.5">GitHub streak tracker</text>
<path d="M210 22v44m114-44v44" stroke="#3b2b51"/>
<g text-anchor="middle" font-family="monospace">
 <text x="267" y="32" fill="#c0adcf" font-size="10" letter-spacing="1">HIGHEST STREAK</text>
 <text x="267" y="60" fill="#d9b7ff" font-size="23" font-weight="bold">{best}<tspan font-size="11" font-weight="normal"> d</tspan></text>
 <text x="383" y="32" fill="#c0adcf" font-size="10" letter-spacing="1">CURRENT STREAK</text>
 <text x="383" y="60" fill="#eee6fb" font-size="23" font-weight="bold">{current}<tspan font-size="11" font-weight="normal"> d</tspan></text>
</g></svg>
"""

ACCOUNT = """query($login: String!) {
  user(login: $login) { createdAt contributionsCollection { contributionYears } }
}"""
CALENDAR = """query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}"""


def query(token, document, variables):
    request = Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": document, "variables": variables}).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "github-profile-build-pulse",
        },
    )
    with urlopen(request, timeout=20) as response:
        result = json.load(response)
    if result.get("errors") or not result.get("data", {}).get("user"):
        raise RuntimeError("GitHub did not return a complete contribution calendar")
    return result["data"]["user"]


def streaks(active, today):
    """An empty today doesn't break yesterday's streak until today ends."""
    active = {day for day in active if day <= today}
    best = running = 0
    previous = None
    for day in sorted(active):
        running = running + 1 if previous is not None and day - previous == DAY else 1
        best = max(best, running)
        previous = day
    day = today if today in active else today - DAY
    current = 0
    while day in active:
        current += 1
        day -= DAY
    return best, current


def fetch_days(token, login, now):
    today = now.date()
    account = query(token, ACCOUNT, {"login": login})
    joined = date.fromisoformat(account["createdAt"][:10])
    # Include every year back to the oldest contribution GitHub reports.
    years = account["contributionsCollection"]["contributionYears"]
    first_year = min([joined.year, *years])
    for year in range(first_year, today.year + 1):
        start = date(year, 1, 1)
        end = min(today, date(year, 12, 31))
        begin_time = datetime.combine(start, time.min, UTC)
        end_time = min(now, datetime.combine(end, time(23, 59, 59), UTC))
        if end_time == begin_time:
            end_time += timedelta(seconds=1)
        collection = query(token, CALENDAR, {
            "login": login,
            "from": begin_time.isoformat(),
            "to": end_time.isoformat(),
        })["contributionsCollection"]["contributionCalendar"]
        calendar = {
            date.fromisoformat(day["date"]): day["contributionCount"]
            for week in collection["weeks"] for day in week["contributionDays"]
        }
        if not calendar:
            raise RuntimeError(f"GitHub returned no calendar days for {year}")
        for day, count in calendar.items():
            if start <= day <= end and count > 0:
                yield day


def render(best, current):
    return TEMPLATE.replace("{best}", str(best)).replace("{current}", str(current))


def main():
    now = datetime.now(UTC)
    token = os.environ["GITHUB_TOKEN"]
    login = os.environ["GITHUB_REPOSITORY_OWNER"]
    best, current = streaks(fetch_days(token, login, now), now.date())
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(render(best, current), encoding="utf-8")
    print(f"Build Pulse: highest={best} days, current={current} days")


if __name__ == "__main__":
    main()
