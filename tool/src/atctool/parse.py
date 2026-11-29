"""Read the problem name, time limit and sample cases from a problem page (the bookmarklet's JSON or a saved HTML file)."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from html.parser import HTMLParser


@dataclass
class Task:
    contest: str
    letter: str  # problem letter (lowercase): a, b, ..., ex
    name: str
    time_limit: float | None = None
    samples: list[tuple[str, str]] = field(default_factory=list)


_TITLE = re.compile(r"^\s*([A-Za-z]+[0-9]*)\s+-\s+(.+?)\s*$")
# The Japanese labels match AtCoder's Japanese page headings; keep them.
_SAMPLE = re.compile(r"^(入力例|出力例|Sample Input|Sample Output)\s*(\d+)")
_LIMIT = re.compile(r"(?:実行時間制限|Time Limit)\s*:\s*([\d.]+)\s*sec")
_CONTEST = re.compile(r"/contests/([^/\"'?#\s]+)")


def _normalize_sample(text: str) -> str:
    """Remove trailing blank lines and end with exactly one newline."""
    lines = text.replace("\r\n", "\n").split("\n")
    while lines and lines[-1].strip() == "":
        lines.pop()
    return "\n".join(lines) + "\n" if lines else ""


def _pair_samples(blocks: list[tuple[str, str]]) -> list[tuple[str, str]]:
    inputs: dict[int, str] = {}
    outputs: dict[int, str] = {}
    for title, body in blocks:
        m = _SAMPLE.match(title.strip())
        if not m:
            continue
        target = inputs if m.group(1) in ("入力例", "Sample Input") else outputs
        target.setdefault(int(m.group(2)), _normalize_sample(body))
    return [(inputs.get(n, ""), outputs.get(n, "")) for n in sorted(set(inputs) | set(outputs))]


def _make_task(contest: str, title: str, time_limit, blocks) -> Task:
    # on a single problem page the heading is followed by links such as "Editorial", so use only the first line
    title = (title.strip().splitlines() or [""])[0]
    m = _TITLE.match(title)
    if not m:
        raise ValueError(f"could not read the problem name: {title!r}")
    samples = _pair_samples(blocks)
    if not samples:
        raise ValueError(f"no sample cases found: {title}")
    limit = float(time_limit) if time_limit else None
    return Task(contest, m.group(1).lower(), m.group(2), limit, samples)


def parse_clipboard(text: str) -> tuple[list[Task], str]:
    """Read from the JSON copied by the bookmarklet. Returns (list of problems, URL)."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        raise ValueError("the clipboard does not contain bookmarklet data") from None
    if not isinstance(data, dict) or data.get("source") != "atcoder-local":
        raise ValueError("the clipboard does not contain bookmarklet data")
    contest = str(data.get("contest") or "")
    if not contest:
        raise ValueError("contest name not found")
    tasks = []
    for t in data.get("tasks", []):
        blocks = [(str(s.get("title", "")), str(s.get("body", ""))) for s in t.get("samples", [])]
        tasks.append(_make_task(contest, str(t.get("title", "")), t.get("time_limit"), blocks))
    if not tasks:
        raise ValueError("no problems found")
    return tasks, str(data.get("url", ""))


class _Parser(HTMLParser):
    """Read a page saved in the browser using the same rules as the bookmarklet."""

    def __init__(self):
        super().__init__()
        self.page_title = ""
        self.url = ""
        self.tasks: list[dict] = []
        self._in_title = False
        self._h2 = None  # text of the span.h2 being read
        self._last_h2 = ""
        self._last_limit = None
        self._span_depth = 0
        self._h2_depth = 0
        self._lang = None
        self._lang_depth = 0
        self._h3 = None
        self._h3_nested = 0
        self._last_h3 = ""
        self._pre = None

    def handle_comment(self, data):
        m = re.search(r"saved from url=\(\d+\)(\S+)", data)
        if m and not self.url:
            self.url = m.group(1)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        if tag == "meta" and a.get("property") == "og:url":
            self.url = a.get("content") or self.url
        if tag == "title":
            self._in_title = True
        if tag == "span":
            self._span_depth += 1
            if "h2" in classes:
                self._h2, self._h2_depth = "", self._span_depth
            if self.tasks and ("lang-ja" in classes or "lang-en" in classes):
                self._lang = "ja" if "lang-ja" in classes else "en"
                self._lang_depth = self._span_depth
            if self._h3 is not None:
                self._h3_nested += 1
        if tag == "div" and a.get("id") == "task-statement":
            self.tasks.append({"title": self._last_h2 or self.page_title, "time_limit": self._last_limit,
                               "ja": [], "en": [], "other": []})
            self._last_h2, self._last_limit = "", None
        if tag == "h3" and self.tasks:
            self._h3, self._h3_nested = "", 0
        if tag == "pre" and self.tasks and self._last_h3:
            self._pre = ""

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "span":
            if self._h2 is not None and self._span_depth == self._h2_depth:
                self._last_h2, self._h2 = self._h2.strip(), None
            if self._lang and self._span_depth == self._lang_depth:
                self._lang = None
            if self._h3 is not None and self._h3_nested:
                self._h3_nested -= 1
            self._span_depth -= 1
        if tag == "h3" and self._h3 is not None:
            self._last_h3, self._h3 = self._h3.strip(), None
        if tag == "pre" and self._pre is not None:
            key = self._lang or "other"
            self.tasks[-1][key].append((self._last_h3, self._pre))
            self._pre, self._last_h3 = None, ""

    def handle_data(self, data):
        if self._in_title:
            self.page_title += data
        if self._h2 is not None:
            self._h2 += data
        if self._h3 is not None and self._h3_nested == 0:
            self._h3 += data
        if self._pre is not None:
            self._pre += data
        m = _LIMIT.search(data)
        if m:
            self._last_limit = m.group(1)


def parse_html(html: str) -> tuple[list[Task], str]:
    """Read from the HTML of a problem page saved in the browser (single problem / print page)."""
    p = _Parser()
    p.feed(html)
    m = _CONTEST.search(p.url)
    if not m:
        raise ValueError("contest name not found (could not read the original URL of the saved page)")
    tasks = []
    for t in p.tasks:
        blocks = t["ja"] if _pair_samples(t["ja"]) else (t["en"] or t["other"])
        if not _pair_samples(blocks):
            continue
        tasks.append(_make_task(m.group(1), t["title"].strip(), t["time_limit"], blocks))
    if not tasks:
        raise ValueError("no problems found")
    return tasks, p.url
