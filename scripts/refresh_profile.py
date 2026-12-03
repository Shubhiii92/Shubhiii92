"""Refresh the README with data visible on GitHub's signed-out profile."""

from collections import Counter
from datetime import date, timedelta
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen


PROFILE = "Shubhiii92"
README = Path(__file__).resolve().parents[1] / "README.md"
START = "<!-- github-activity:start -->"
END = "<!-- github-activity:end -->"
ACTIVITY_LEVELS = "·░▒▓█"
WEEKS = 16


class Contributions(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.days = {}
        self.heading = None
        self.in_heading = False
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if attrs.get("id") == "js-contribution-activity-description":
            self.heading = []
            self.in_heading = True
        if tag == "td" and "ContributionCalendar-day" in attrs.get("class", "").split():
            self.days[date.fromisoformat(attrs["data-date"])] = int(attrs["data-level"])

    def handle_endtag(self, tag):
        if tag == "h2":
            self.in_heading = False

    def handle_data(self, data):
        if self.in_heading:
            self.heading.append(data)

    def statistics(self):
        heading = " ".join("".join(self.heading or []).split())
        total = re.match(r"^([\d,]+) contributions? in the last year$", heading)
        if not total or len(self.days) < WEEKS * 7:
            raise ValueError("GitHub returned an unrecognized contribution calendar")

        first, latest = min(self.days), max(self.days)
        if len(self.days) != (latest - first).days + 1:
            raise ValueError("GitHub returned an incomplete contribution calendar")

        streak = longest = 0
        for day in sorted(self.days):
            streak = streak + 1 if self.days[day] else 0
            longest = max(longest, streak)
        return int(total[1].replace(",", "")), latest, longest


def fetch(url, accept):
    headers = {"Accept": accept, "User-Agent": f"{PROFILE}-profile-readme"}
    with urlopen(Request(url, headers=headers), timeout=20) as response:
        return response.read().decode("utf-8")


def repository_languages():
    page = 1
    projects = 0
    languages = Counter()
    while True:
        url = f"https://api.github.com/users/{PROFILE}/repos?type=owner&per_page=100&page={page}"
        repos = json.loads(fetch(url, "application/vnd.github+json"))
        for repo in repos:
            if repo["private"] or repo["name"].casefold() == PROFILE.casefold():
                continue
            projects += 1
            if not repo["fork"] and repo["language"]:
                languages[repo["language"]] += 1
        if len(repos) < 100:
            return projects, languages
        page += 1


def calendar_rows(days, latest):
    sunday = latest - timedelta(days=(latest.weekday() + 1) % 7)
    start = sunday - timedelta(weeks=WEEKS - 1)
    weeks = [start + timedelta(weeks=week) for week in range(WEEKS)]
    labels = [" "] * (WEEKS * 2 + 1)
    previous_month = None
    for index, week in enumerate(weeks):
        month = min(week + timedelta(days=6), latest).strftime("%b")
        if month != previous_month:
            labels[index * 2:index * 2 + 3] = month
        previous_month = month

    rows = ["    " + "".join(labels).rstrip()]
    for offset, weekday in enumerate(("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat")):
        dates = (week + timedelta(days=offset) for week in weeks)
        cells = (ACTIVITY_LEVELS[days[day]] if day in days else " " for day in dates)
        rows.append(f"{weekday} " + " ".join(cells).rstrip())
    return "\n".join(rows)


def language_rows(languages):
    if not languages:
        return "No primary languages reported yet."
    total = languages.total()
    rows = []
    for language, count in sorted(languages.items(), key=lambda item: (-item[1], item[0]))[:6]:
        filled = max(1, round(count * 12 / total))
        bar = "█" * filled + "░" * (12 - filled)
        rows.append(f"{language:12}  {bar}  {count:2} / {total}")
    return "\n".join(rows)


def main():
    readme = README.read_text(encoding="utf-8")
    before, start, remainder = readme.partition(START)
    _, end, after = remainder.partition(END)
    if not start or not end or readme.count(START) != 1 or readme.count(END) != 1:
        raise ValueError("Expected one activity section in README.md")

    contributions = Contributions(fetch(f"https://github.com/users/{PROFILE}/contributions", "text/html"))
    total, latest, longest = contributions.statistics()
    projects, languages = repository_languages()
    snapshot_date = f"{latest:%b} {latest.day}, {latest.year}"
    streak_unit = "day" if longest == 1 else "days"

    activity = f"""
**{total:,}** contributions in the last year · **{projects:,}** public project repositories · **{longest:,} {streak_unit}** longest contribution streak shown

### Contribution calendar

```text
{calendar_rows(contributions.days, latest)}
```

Last {WEEKS} weeks through {snapshot_date}. Each cell is one day. Less `· ░ ▒ ▓ █` more.

### Languages by repository

```text
{language_rows(languages)}
```

Counts use GitHub’s primary language for each public repository with a detected language, excluding forks and this profile repository.
"""

    updated = f"{before}{START}\n{activity}\n{END}{after}"
    if updated != readme:
        README.write_text(updated, encoding="utf-8")
        print(f"Updated activity through {snapshot_date}.")
    else:
        print("Activity is up to date.")


if __name__ == "__main__":
    main()
