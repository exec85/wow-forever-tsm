"""Publish the dated sections of CHANGELOG.md as static, accessible disclosures."""
import argparse
from datetime import date
from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://exec85.github.io/wow-forever-tsm/"
LANGUAGES = {"Deutsch": "", "English": "en/"}
MONTHS = {
    "Deutsch": "Januar Februar März April Mai Juni Juli August September Oktober November Dezember".split(),
    "English": "January February March April May June July August September October November December".split(),
}
START, END = "<!-- releases:start -->", "<!-- releases:end -->"


def render_entry(lang, heading, body, latest):
    stamp, title = heading.split(" · ", 1)
    day = date.fromisoformat(stamp)
    month = MONTHS[lang][day.month - 1]
    label = (f"{day.day}. {month} {day.year}" if lang == "Deutsch"
             else f"{month} {day.day}, {day.year}")
    bullets, links = body.strip().split("\n\n")
    state = " open" if latest else ""
    rows = [f'<details id="release-{stamp}"{state}>',
            '  <summary>', f'    <time datetime="{stamp}">{label}</time>',
            f'    <span>{escape(title)}</span>', '  </summary>', '  <ul>']
    for line in bullets.splitlines():
        if not line.startswith("- ") or line.count("`") % 2:
            raise ValueError(f"Expected a bullet with balanced inline code in {heading}")
        text = re.sub(r"`([^`]+)`", r"<code>\1</code>", escape(line[2:], quote=False))
        rows.append(f"    <li>{text}</li>")
    actions = []
    for link in links.split(" · "):
        match = re.fullmatch(r"\[([^]]+)\]\((https://[^ )]+)\)", link)
        if not match:
            raise ValueError(f"Expected a Markdown link in {heading}")
        text, href = match.groups()
        if href.startswith(SITE + LANGUAGES[lang] + "#"):
            href = href.removeprefix(SITE + LANGUAGES[lang])
        elif href.startswith(SITE + "downloads/"):
            href = ("../" if LANGUAGES[lang] else "./") + href.removeprefix(SITE)
        actions.append(f'<a class="text-link" href="{escape(href)}">{escape(text)}</a>')
    rows.extend(["  </ul>", "  <p>" + " · ".join(actions) + "</p>", "</details>"])
    return day, "\n".join("        " + row for row in rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if either page is out of sync")
    args = parser.parse_args()
    md = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    sections = re.split(r"^## (.+)$", md, flags=re.M)
    if sections[1::2] != list(LANGUAGES):
        raise ValueError("Expected Deutsch and English sections")
    dates, pending = [], {}
    for lang, section in zip(sections[1::2], sections[2::2]):
        parts = re.split(r"^### (.+)$", section, flags=re.M)
        if parts[0].strip() or len(parts) < 3:
            raise ValueError(f"Missing dated heading in {lang}")
        releases = [render_entry(lang, title, body, i == 0)
                    for i, (title, body) in enumerate(zip(parts[1::2], parts[2::2]))]
        days = [d for d, _ in releases]
        if days != sorted(set(days), reverse=True) or (dates and days != dates):
            raise ValueError("Both languages need the same dates, newest first, once per date")
        dates = days
        path = ROOT / LANGUAGES[lang] / "index.html"
        html = path.read_text(encoding="utf-8")
        if html.count(START) != 1 or html.count(END) != 1:
            raise ValueError(f"Expected one changelog on {path}")
        prefix, rest = html.split(START)
        _, suffix = rest.split(END)
        entries = "\n".join(block for _, block in releases)
        result = prefix + START + "\n" + entries + "\n        " + END + suffix
        if result != html:
            pending[path] = result
    if args.check and pending:
        raise SystemExit("Run tools/render_changelog.py to refresh the changelog")
    for path, result in pending.items():
        path.write_text(result, encoding="utf-8", newline="\n")
    print(f"Changelog verified in both languages through {dates[0]} ({len(dates)} dates).")


if __name__ == "__main__":
    main()
