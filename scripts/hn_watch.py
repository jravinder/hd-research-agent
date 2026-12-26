"""Read Algolia stories and notify the repository once per HN ID."""
import json
import os
import re
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

LABEL = "hn-watch"
MARKER = re.compile(r"^<!-- hn-watch:(\d+) -->")
HD = re.compile(r"\bhuntington(?:['’]?s\b|\s+(?:disease|chorea)\b)", re.I)


def github(path, payload=None):
    url = f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/{path}"
    headers = {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
               "Content-Type": "application/json"}
    with urlopen(Request(url, json.dumps(payload).encode() if payload else None,
                         headers), timeout=20) as response:
        return json.load(response)


def stories(since):
    page = 0
    while True:
        params = urlencode(dict(query="Huntington", tags="story", page=page,
                                numericFilters=f"created_at_i>={since},points>=50"))
        with urlopen("https://hn.algolia.com/api/v1/search_by_date?" + params, timeout=20) as response:
            data = json.load(response)
        yield from data["hits"]
        page += 1
        if page >= data["nbPages"]:
            return


def pages(path):
    separator = "&" if "?" in path else "?"
    page = 1
    while True:
        records = github(f"{path}{separator}per_page=100&page={page}")
        yield from records
        if len(records) < 100:
            return
        page += 1


def watch(hits, issues, since):
    seen = {match[1] for issue in issues if (match := MARKER.match(issue.get("body") or ""))}
    for hit in hits:
        story = str(hit["objectID"])
        title = " ".join((hit.get("title") or "").split())
        if (not story.isdecimal() or story in seen or (hit.get("points") or 0) < 50
                or hit["created_at_i"] < since
                or not HD.search(" ".join([title, hit.get("story_text") or "", hit.get("url") or ""]))):
            continue
        seen.add(story)
        yield dict(title=f"HN · {title[:200]}", labels=[LABEL],
                   body=f"<!-- hn-watch:{story} -->\nhttps://news.ycombinator.com/item?id={story}\n\n{hit['points']} points")


def main():
    since = int(time.time()) - 2 * 86400
    issues = pages("issues?state=all&labels=" + LABEL)
    pending = list(watch(stories(since), issues, since))
    if pending and not any(label["name"] == LABEL for label in pages("labels")):
        github("labels", dict(name=LABEL, color="f59e0b"))
    for issue in pending:
        github("issues", issue)


if __name__ == "__main__":
    main()
