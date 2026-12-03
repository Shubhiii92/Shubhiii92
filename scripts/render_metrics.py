"""Draw a GitHub-compatible SVG dashboard from public profile statistics."""

from datetime import timedelta
from html import escape


WEEKS = 26
DAY_COLORS = ("#292c40", "#2c5c5f", "#398788", "#63c2ab", "#a8efd0")
LANGUAGE_COLORS = {
    "Python": "#77dac0",
    "JavaScript": "#f7ca72",
    "TypeScript": "#80b7f4",
    "CSS": "#c5a8ff",
    "HTML": "#f99a9b",
    "Java": "#fbb69f",
}
TEXT = "#f5f0fc"
MUTED = "#bcb8d2"


def calendar_weeks(latest):
    sunday = latest - timedelta(days=(latest.weekday() + 1) % 7)
    return [sunday - timedelta(weeks=offset) for offset in reversed(range(WEEKS))]


def top_languages(languages):
    return sorted(languages.items(), key=lambda item: (-item[1], item[0]))[:6]


def label(value, x, y, size=22, fill=MUTED, weight=500, anchor="start"):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
        f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>'
    )


def rect(x, y, width, height, fill, radius=0, stroke="none"):
    return (
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" '
        f'fill="{fill}" stroke="{stroke}"/>'
    )


def stat_card(total, repository_count, current_streak, longest_streak):
    parts = [
        rect(0.5, 0.5, 478, 271, "#19192b", 19, "#3f3a58"),
        label("GitHub at a glance", 26, 43, 28, TEXT, 700),
        '<path d="M26 61h427M26 165h427" stroke="#343047"/>',
    ]
    items = (
        (f"{total:,}", "Contributions · past year", 26, 112, "#fbb69f"),
        (f"{repository_count:,}", "Public project repos", 265, 112, "#c6b5ff"),
        (f"{current_streak:,}d", "Current streak", 26, 217, "#9ae5cb"),
        (f"{longest_streak:,}d", "Longest streak", 265, 217, "#fbb69f"),
    )
    for value, caption, x, y, color in items:
        parts.append(label(value, x, y, 44, color, 720))
        parts.append(label(caption, x, y + 27, 17))
    return parts


def language_card(languages):
    parts = [
        rect(497.5, 0.5, 502, 271, "#19192b", 19, "#3f3a58"),
        label("Top languages", 524, 43, 28, TEXT, 700),
        label("By primary language across public projects", 524, 70, 17),
    ]
    total = languages.total()
    if not total:
        parts.append(label("No primary languages reported yet", 524, 132))
        return parts

    for row, (language, count) in enumerate(top_languages(languages)):
        y = 101 + row * 27
        fraction = count / total
        color = LANGUAGE_COLORS.get(language, "#b8a7fb")
        parts.append(label(language, 524, y, 17, TEXT))
        parts.append(rect(681, y - 11, 219, 9, "#302c45", 4.5))
        parts.append(rect(681, y - 11, round(219 * fraction, 1), 9, color, 4.5))
        parts.append(label(f"{fraction:.0%}", 973, y, 17, MUTED, 650, "end"))
    return parts


def calendar_card(days, latest):
    parts = [
        rect(0.5, 291.5, 999, 338, "#161c27", 19, "#394656"),
        label("Contribution activity", 26, 335, 28, TEXT, 700),
        label("Last 26 weeks", 26, 363, 18),
    ]
    weeks = calendar_weeks(latest)
    previous_month = None
    for column, week in enumerate(weeks):
        x = 91 + column * 34
        month = min(week + timedelta(days=6), latest).strftime("%b")
        if month != previous_month:
            parts.append(label(month, x, 395, 17))
        previous_month = month
        for row in range(7):
            level = days.get(week + timedelta(days=row))
            if level is not None:
                parts.append(rect(x, 409 + row * 25, 25, 19, DAY_COLORS[level], 4))

    for row, day in enumerate(("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat")):
        parts.append(label(day, 27, 424 + row * 25, 17))

    parts.append(label(f"Through {latest:%b} {latest.day}, {latest.year}", 27, 604, 17))
    parts.append(label("Less", 749, 604, 16))
    for index, color in enumerate(DAY_COLORS):
        parts.append(rect(793 + index * 22, 589, 15, 15, color, 3))
    parts.append(label("More", 911, 604, 16))
    return parts


def render_metrics(*, total, repository_count, current_streak, longest_streak, days, latest, languages):
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="630" '
        'viewBox="0 0 1000 630" role="img" aria-labelledby="title description">',
        '<title id="title">GitHub activity for Shubhiii92</title>',
        f'<desc id="description">{total:,} contributions in the last year, '
        f'{repository_count:,} public project repositories, '
        f'{current_streak:,}-day current streak, and {longest_streak:,}-day longest streak. '
        'Includes a primary language breakdown and a 26-week contribution heatmap.</desc>',
        '<g font-family="system-ui, -apple-system, Segoe UI, sans-serif">',
        *stat_card(total, repository_count, current_streak, longest_streak),
        *language_card(languages),
        *calendar_card(days, latest),
        '</g>',
        '</svg>',
    ]
    return "\n".join(parts) + "\n"
