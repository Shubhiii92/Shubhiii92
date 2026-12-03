"""Draw a GitHub-compatible SVG dashboard from public profile statistics."""

from datetime import timedelta
from html import escape


WEEKS = 26
DAY_COLORS = ("#27364b", "#305991", "#477ec2", "#75abed", "#c8e1ff")
LANGUAGE_COLORS = {
    "Python": "#75b7ff",
    "JavaScript": "#a8a7ed",
    "TypeScript": "#8dd0ee",
    "CSS": "#c5a9eb",
    "HTML": "#bfcce3",
    "Java": "#6e93c9",
}
TEXT = "#eff5ff"
MUTED = "#bacce6"
HIGHLIGHT = "#75b7ff"
SECONDARY = "#8e9fca"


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
        '<path d="M251 21v80M500 21v80M749 21v80M26 122h948" stroke="#344a68"/>',
    ]
    items = (
        (f"{total:,}", "Past-year contributions", HIGHLIGHT),
        (f"{repository_count:,}", "Public project repos", TEXT),
        (f"{current_streak:,}d", "Current streak", TEXT),
        (f"{longest_streak:,}d", "Longest streak", TEXT),
    )
    for index, (value, caption, color) in enumerate(items):
        x = 26 + index * 250
        parts.append(label(value, x, 65, 47, color, 790))
        parts.append(label(caption, x, 96, 18))
    return parts


def language_card(languages):
    parts = [
        '<path d="M26 426h948" stroke="#344a68"/>',
        label("Languages", 26, 465, 28, TEXT, 730),
        label("By primary language across public projects", 974, 465, 17, MUTED, 550, "end"),
    ]
    total = languages.total()
    if not total:
        parts.append(label("No primary languages reported yet", 26, 518))
        return parts

    displayed = top_languages(languages)
    remaining = total - sum(count for _, count in displayed)
    if remaining:
        displayed.append(("Other", remaining))
    bar_x = 26
    for index, (language, count) in enumerate(displayed):
        color = LANGUAGE_COLORS.get(language, SECONDARY)
        bar_width = 948 * count / total
        parts.append(rect(round(bar_x, 2), 485, round(bar_width, 2), 12, color))
        bar_x += bar_width
        legend_x = 26 + index * 137
        parts.append(rect(legend_x, 521, 9, 9, color))
        parts.append(label(f"{language} {count / total:.0%}", legend_x + 16, 531, 15, TEXT, 550))
    return parts


def calendar_card(days, latest):
    parts = [
        label("Contributions", 26, 168, 28, TEXT, 730),
        label("Last 26 weeks", 974, 168, 18, MUTED, 550, "end"),
    ]
    weeks = calendar_weeks(latest)
    previous_month = None
    for column, week in enumerate(weeks):
        x = 89 + column * 34
        month = min(week + timedelta(days=6), latest).strftime("%b")
        if month != previous_month:
            parts.append(label(month, x, 203, 16))
        previous_month = month
        for row in range(7):
            level = days.get(week + timedelta(days=row))
            if level is not None:
                parts.append(rect(x, 217 + row * 23, 25, 16, DAY_COLORS[level], 1))

    for row, day in enumerate(("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat")):
        parts.append(label(day, 26, 230 + row * 23, 16))

    parts.append(label(f"Through {latest:%b} {latest.day}, {latest.year}", 26, 403, 17))
    parts.append(label("Less", 777, 403, 16))
    for index, color in enumerate(DAY_COLORS):
        parts.append(rect(820 + index * 20, 389, 14, 14, color, 1))
    parts.append(label("More", 925, 403, 16))
    return parts


def render_metrics(*, total, repository_count, current_streak, longest_streak, days, latest, languages):
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="554" '
        'viewBox="0 0 1000 554" role="img" aria-labelledby="title description">',
        '<title id="title">GitHub activity for Shubhiii92</title>',
        f'<desc id="description">{total:,} contributions in the last year, '
        f'{repository_count:,} public project repositories, '
        f'{current_streak:,}-day current streak, and {longest_streak:,}-day longest streak. '
        'Includes a primary language breakdown and a 26-week contribution heatmap.</desc>',
        '<g font-family="system-ui, -apple-system, Segoe UI, sans-serif">',
        rect(0.5, 0.5, 999, 553, "#101827", stroke="#344a68"),
        *stat_card(total, repository_count, current_streak, longest_streak),
        *calendar_card(days, latest),
        *language_card(languages),
        '</g>',
        '</svg>',
    ]
    return "\n".join(parts) + "\n"
