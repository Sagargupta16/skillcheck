#!/usr/bin/env python3
"""Draw the two animated pictures of the README, each as dark, light and phone files.

    python scripts/build_pictures.py

The rule codes, names, severities and their number per group are read from
src/lint/registry.ts, and every quoted message is checked against the source, so the
script stops when a rule changes. The terminal lines are what version 0.2.10 printed for
the two example skills (2026-12-31); only the absolute path of the skill is shortened.
"""

from __future__ import annotations

import html
import re
from itertools import pairwise
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "readme"

THEMES = {
    "dark": {
        "canvas": "#0b1012",
        "paper": "#12191d",
        "edge": "rgba(255,255,255,.13)",
        "bar": "rgba(255,255,255,.15)",
        "text": "#eef2f5",
        "dim": "#9ba8b2",
        "accent": "#60a5fa",
        "tint": "rgba(96,165,250,.14)",
        "done": "#4ade80",
        "bad": "#f87171",
    },
    "light": {
        "canvas": "#f4f6f8",
        "paper": "#ffffff",
        "edge": "rgba(11,16,18,.16)",
        "bar": "rgba(11,16,18,.13)",
        "text": "#10181d",
        "dim": "#56636d",
        "accent": "#2563eb",
        "tint": "rgba(37,99,235,.09)",
        "done": "#137a39",
        "bad": "#b91c1c",
    },
}

SANS = (
    "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
)
MONO = (
    "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
)

Box = tuple[float, float, float, float]


# ------------------------------------------------------------------------ one picture


def num(value: float) -> str:
    return f"{value:.4f}".rstrip("0").rstrip(".")


def wrap(text: str, width: int) -> list[str]:
    lines = [""]
    for word in text.split():
        if lines[-1] and len(lines[-1]) + 1 + len(word) > width:
            lines.append("")
        lines[-1] = f"{lines[-1]} {word}".strip()
    return lines


def say(x: float, y: float, text: str, kind: str = "", anchor: str = "") -> str:
    """One text. kind: m mono, b bold, d dim, a accent, x bad, o done, and the sizes."""
    label = f' class="{kind}"' if kind else ""
    place = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text{label} x="{num(x)}" y="{num(y)}"{place}>{html.escape(text)}</text>'


def pair(
    x: float, y: float, kind: str, first: str, second: str, kinds: tuple[str, str]
) -> str:
    """Two texts in one line, the second right behind the first in every font."""
    return (
        f'<text class="{kind}" x="{num(x)}" y="{num(y)}">'
        f'<tspan class="{kinds[0]}">{html.escape(first)}</tspan>'
        f'<tspan class="{kinds[1]}" dx="7">{html.escape(second)}</tspan></text>'
    )


class Picture:
    """Opens on its finished state, clears it, and builds it again on one clock."""

    def __init__(self, ident: str, theme: str, phone: bool, clock: float) -> None:
        self.ident = ident
        self.color = THEMES[theme]
        self.file = f"-{theme}{'-phone' if phone else ''}"
        self.width = 340 if phone else 880
        self.clock = clock
        self.clear = 0.9
        self.parts: list[str] = []

    def add(self, *parts: str) -> None:
        self.parts.extend(parts)

    def track(self, name: str, points: list[tuple], jump: bool = False) -> str:
        """One attribute over the whole loop. It holds a value or eases to the next one."""
        points = [*points, (self.clock, points[-1][1])]
        times = ";".join(num(at / self.clock) for at, _ in points)
        values = ";".join(
            " ".join(map(num, value)) if isinstance(value, tuple) else num(value)
            for _, value in points
        )
        mode = 'calcMode="discrete"'
        if not jump:
            eases = [
                "0 0 1 1" if a[1] == b[1] else ".3 .7 .2 1" for a, b in pairwise(points)
            ]
            mode = f'calcMode="spline" keySplines="{";".join(eases)}"'
        return (
            f'<animate attributeName="{name}" dur="{num(self.clock)}s" '
            f'repeatCount="indefinite" keyTimes="{times}" values="{values}" {mode}/>'
        )

    def slide(self, points: list[tuple]) -> str:
        return self.track("transform", points).replace(
            "<animate ", '<animateTransform type="translate" ', 1
        )

    def enter(self, at: float, content: str) -> str:
        """There at rest, gone at the clear, in again at its beat."""
        points = [
            (0, 1),
            (self.clear, 1),
            (self.clear + 0.3, 0),
            (at, 0),
            (at + 0.3, 1),
        ]
        return f'<g opacity="1">{self.track("opacity", points)}{content}</g>'

    def typed(
        self, name: str, box: Box, start: float, end: float, count: int, content: str
    ) -> str:
        """Uncovers a line character by character. It stays until the next clear."""
        x, y, width, height = box
        steps = [
            (start + (end - start) * i / count, width * i / count)
            for i in range(1, count + 1)
        ]
        back = self.clear + 0.35
        shown = [
            (0, 1),
            (self.clear, 1),
            (self.clear + 0.3, 0),
            (back, 0),
            (back + 0.02, 1),
        ]
        ident = f"{self.ident}-{name}"
        return (
            f'<clipPath id="{ident}"><rect x="{num(x)}" y="{num(y)}" '
            f'width="{num(width)}" height="{num(height)}">'
            f"{self.track('width', [(0, width), (back, 0), *steps], jump=True)}"
            f'</rect></clipPath><g clip-path="url(#{ident})"><g opacity="1">'
            f"{self.track('opacity', shown)}{content}</g></g>"
        )

    def frame(self, stops: list[tuple[float, Box]]) -> str:
        """The one blue frame: it fades in at the first stop and moves to the others."""
        rest, gone = stops[-1][1], self.clear + 0.3
        shown = stops[0][0]
        moves = self.track(
            "opacity",
            [(0, 1), (self.clear, 1), (gone, 0), (shown - 0.3, 0), (shown, 1)],
        )
        for i, name in enumerate(("x", "y", "width", "height")):
            points = [(0, rest[i]), (gone, rest[i]), (gone + 0.01, stops[0][1][i])]
            for (_, before), (at, box) in pairwise(stops):
                points += [(at - 0.6, before[i]), (at, box[i])]
            if len({value for _, value in points}) > 1:
                moves += self.track(name, points)
        return self.box(
            rest, 6, "tint", f'{self.color["accent"]}" stroke-width="1.5', moves
        )

    def box(
        self, box: Box, radius: float, fill: str, stroke: str = "", inside: str = ""
    ) -> str:
        x, y, width, height = map(num, box)
        return (
            f'<rect x="{x}" y="{y}" width="{width}" height="{height}" '
            f'rx="{num(radius)}" fill="{self.color[fill]}" '
            f'stroke="{stroke or self.color["edge"]}"'
            f"{f'>{inside}</rect>' if inside else '/>'}"
        )

    def line(
        self, path: str, color: str = "edge", width: float = 1, fill: str = "none"
    ) -> str:
        return (
            f'<path d="{path}" fill="{self.color.get(fill, fill)}" '
            f'stroke="{self.color[color]}" stroke-width="{width}" '
            'stroke-linecap="round" stroke-linejoin="round"/>'
        )

    def sheet(self, box: Box) -> str:
        """A page with its corner turned down."""
        x, y, width, height = box
        edge = (
            f"M{num(x)} {num(y)}h{num(width - 14)}l14 14v{num(height - 14)}"
            f"h-{num(width)}z"
        )
        fold = f"M{num(x + width - 14)} {num(y)}v14h14"
        return self.line(edge, fill="canvas") + self.line(fold)

    def bars(self, x: float, y: float, *widths: float) -> str:
        """Lines of text too small to read."""
        return "".join(
            f'<rect x="{num(x)}" y="{num(y + i * 9)}" width="{num(width)}" '
            f'height="3" rx="1.5" fill="{self.color["bar"]}"/>'
            for i, width in enumerate(widths)
        )

    def panel(self, box: Box, head: float, pad: float, title: str, where: str) -> str:
        """A paper card with a title on the left and its place on the right."""
        x, y, width, _ = box
        low = y + head / 2 + 5
        return (
            self.box(box, 10, "paper")
            + self.line(f"M{num(x)} {num(y + head + 0.5)}h{num(width)}")
            + say(x + pad, low, title, "t b")
            + say(x + width - pad, low, where, "s d", "end")
        )

    def write(
        self, name: str, height: float, title: str, about: str, sizes: dict
    ) -> None:
        """sizes: class name to font size in px. about: the whole story in words."""
        width, color, ident = self.width, self.color, self.ident
        size = "".join(f".{key}{{font-size:{value}px}}" for key, value in sizes.items())
        body = "\n".join(self.parts)
        text = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
            f'height="{num(height)}" viewBox="0 0 {width} {num(height)}" role="img" '
            f'aria-labelledby="{ident}-t {ident}-d">\n'
            f'<title id="{ident}-t">{html.escape(title)}</title>\n'
            f'<desc id="{ident}-d">{html.escape(about)}</desc>\n'
            f"<style>text{{font-family:{SANS};fill:{color['text']}}}"
            f".m{{font-family:{MONO}}}.d{{fill:{color['dim']}}}"
            f".a{{fill:{color['accent']}}}.x{{fill:{color['bad']}}}"
            f".o{{fill:{color['done']}}}.b{{font-weight:600}}{size}</style>\n"
            f"{self.box((0.5, 0.5, width - 1, height - 1), 14, 'canvas')}\n"
            f"{body}\n</svg>\n"
        )
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / f"{name}{self.file}.svg"
        path.write_bytes(text.encode("utf-8"))
        print(f"{path.name}: {len(text.encode('utf-8')) / 1024:.1f} KB")


# -------------------------------------------------------------------- facts from src/


def source(name: str) -> str:
    return (ROOT / "src" / name).read_text(encoding="utf-8")


RULES = {
    code: (alias, severity)
    for code, alias, severity in re.findall(
        r'code: "(SC\d+)",\s+alias: "([^"]+)",\s+severity: "(\w+)"',
        source("lint/registry.ts"),
    )
}
SIZE = {group: sum(code[2] == group for code in RULES) for group in "01234"}
assert sum(SIZE.values()) == len(RULES) == source("lint/registry.ts").count("code: ")

QUOTED = {
    "lint/rules.ts": [
        "contains invalid characters. Only letters, digits, and hyphens are allowed.",
        "' must match skill name '",
        "` does not exist in the skill directory",
        "` is never referenced from SKILL.md",
        "BODY_LINE_LIMIT = 500;",
        "BODY_TOKEN_LIMIT = 5000;",
    ],
    "extensions.ts": ['model: { type: "string", runtimes: ["claude-code"] }'],
    "evals/index.ts": ["aim for at least 2"],
    "cli.ts": [
        "skill(s) checked: ${errors} error(s), ${warnings} warning(s), ${infos} info",
        "console.log(`ok   ${label}  ${r.skillDir}`)",
        "process.exit(failed ? 1 : 0)",
    ],
}
for name, lines in QUOTED.items():
    for line in lines:
        assert line in source(name), f"src/{name} no longer says: {line}"
assert "  owner: " not in source("extensions.ts"), "owner is now a known field"
FIELDS = re.findall(r'^  "?[\w-]+"?: \{', source("extensions.ts"), re.MULTILINE)
for count in (f"{len(RULES)} rules with", f"{len(FIELDS)} extension fields"):
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert count in text, f"README.md does not say: {count}"


def total(errors: int, warnings: int, infos: int) -> str:
    return f"1 skill(s) checked: {errors} error(s), {warnings} warning(s), {infos} info"


def tally(x: float, y: float, text: str, kind: str, row: float) -> str:
    """The last line of a run. With a row height it takes two lines, for a phone."""
    if not row:
        return say(x, y, text, kind)
    first, second = text.split(": ")
    return say(x, y, f"{first}:", kind) + say(x, y + row, second, kind)


# ------------------------------------------------------------------------ run it once

COMMAND = "npx -y @sagargupta1610/skillcheck lint ./skills"
SKILL = ".../skills/commit-helper"
FOUND = [
    (
        "SC013",
        (
            "Skill name 'commit_helper' contains invalid characters. "
            "Only letters, digits, and hyphens are allowed."
        ),
    ),
    (
        "SC014",
        "Directory name 'commit-helper' must match skill name 'commit_helper'",
    ),
    (
        "SC101",
        "referenced file `references/style.md` does not exist in the skill directory",
    ),
]
# The file: its line number, the text and, where a finding points at it, the fix.
FILE = [
    (1, "---", ""),
    (2, "name: commit_helper", "name: commit-helper"),
    (3, "description: Use for commit messages.", ""),
    (4, "---", ""),
    (5, "# Commit helper", ""),
    (6, "", ""),
    (7, "1. Read the staged diff.", ""),
    (8, "2. Use [the guide](references/style.md)", "2. Use [the guide](style.md)"),
]


def run_it_once(theme: str, phone: bool) -> None:
    """Left: the run, its findings and the clean run. Right: the lines they point at."""
    if phone:
        x, y, width, fx, fwidth, pad = 10, 10, 320, 10, 320, 12
        head, big, mono, row, pitch = 36, 11, 11, 16, 20
        sizes = {"t": 14, "s": 11, "c": 11, "n": 11}
    else:
        x, y, width, fx, fwidth, pad = 20, 20, 452, 486, 374, 16
        head, big, mono, row, pitch = 40, 13, 12, 18, 23
        sizes = {"t": 15, "s": 12.5, "c": 13, "n": 12}
    pic = Picture("run", theme, phone, clock=14.8)
    ink, low = x + pad, y + head + (22 if phone else 28)
    inner = width - 2 * pad
    more = row if phone else 0

    def command(name: str, start: float, end: float) -> None:
        nonlocal low
        parts = wrap(COMMAND, int((inner / 0.6 / big) - 2 + 0.2))
        prompt = say(ink, low, "$", "m c a")
        pic.add(pic.enter(4.3, prompt) if name == "b" else prompt)
        for i, part in enumerate(parts):
            took = (end - start) * len(part) / sum(map(len, parts))
            left = ink + 1.2 * big
            pic.add(
                pic.typed(
                    f"{name}{i}",
                    (left - 1, low - big - 2, len(part) * 0.6 * big + 12, big + 7),
                    start,
                    start + took,
                    len(part),
                    say(left, low, part, "m c b"),
                )
            )
            start += took
            low += row + (2 if phone else 4)

    # The terminal: the first run with its three findings.
    slot = len(pic.parts)
    command("a", 1.4, 2.9)
    pic.add(pic.enter(3.1, say(ink, low + 2, f"commit_helper  {SKILL}", "m n")))
    low += row + 6
    boxes = []
    for i, (code, message) in enumerate(FOUND):
        alias, severity = RULES[code]
        text = wrap(message, int((inner / 0.6 / mono) - 1))
        tag = {"error": ("ERR", "m b x"), "warning": ("WARN", "m b")}[severity]
        boxes.append((ink - 6, low - mono - 2, inner + 12, row * (len(text) + 1) + 3))
        pic.add(
            pic.enter(
                3.35 + 0.25 * i,
                pair(ink, low, "m n", tag[0], f"[{code} {alias}]", (tag[1], "m b"))
                + "".join(
                    say(ink + 0.6 * mono, low + row * (j + 1), part, "m n d")
                    for j, part in enumerate(text)
                ),
            )
        )
        low += row * (len(text) + 1) + 5
    pic.add(pic.enter(4.1, tally(ink, low + 2, total(2, 1, 0), "m n", more)))
    low += row + more + (12 if phone else 15)

    # And the same command again, now clean.
    command("b", 10.1, 11)
    low += 2
    clean = (ink - 6, low - mono - 3, inner + 12, 2 * row + more + 6)
    pic.add(
        pic.enter(
            11.2, pair(ink, low, "m n", "ok", f"commit-helper  {SKILL}", ("b o", ""))
        ),
        pic.enter(11.35, tally(ink, low + row, total(0, 0, 0), "m n", more)),
    )
    end = low + row + more + 18

    # The file, with each wrong line and its fix.
    fy = end + 10 if phone else y
    low = fy + head + (22 if phone else 27)
    left, code_x = fx + pad, fx + pad + (26 if phone else 36)
    fixes, stops = iter((5.8, 8.6)), []
    rows, moved = [], []
    for number, old, new in FILE:
        parts = moved if stops else rows
        parts.append(say(left + 7, low, str(number), "m n d", "middle"))
        if old:
            parts.append(say(code_x, low, old, "m n" if new else "m n d"))
        if new:
            at = next(fixes)
            strike = (
                f'<text class="m n x" x="{num(code_x)}" y="{num(low)}" '
                'text-decoration="line-through"><tspan style="fill:none">'
                f"{html.escape(old)}</tspan></text>"
            )
            parts.append(pic.enter(at, strike + say(code_x - 12, low, "-", "m n b x")))
            stops.append((at, (fx + 6, low - mono - 4, fwidth - 12, mono + 11)))
            low += pitch
            fresh = moved if len(stops) == 1 else parts
            sign = say(code_x - 12, low, "+", "m n b o")
            # The sign and the text enter with their line, so they do not slide with it.
            (rows if len(stops) == 1 else fresh).append(
                pic.enter(at + 0.3, sign)
                + pic.typed(
                    f"f{number}",
                    (code_x - 1, low - mono - 2, len(new) * 0.6 * mono + 12, mono + 7),
                    at + 0.3,
                    at + 0.9,
                    len(new),
                    say(code_x, low, new, "m n b"),
                )
            )
        low += pitch
    first, second = stops
    stops = [
        (4.5, (*boxes[0][:3], boxes[1][1] + boxes[1][3] - boxes[0][1])),
        (first[0] - 0.1, first[1]),
        (7.4, boxes[2]),
        (second[0] - 0.1, second[1]),
        (11.8, clean),
    ]
    shift = [
        (0, (0, 0)),
        (1.1, (0, 0)),
        (1.4, (0, -pitch)),
        (first[0], (0, -pitch)),
        (first[0] + 0.3, (0, 0)),
    ]
    near = low - pitch + (18 if phone else 22)
    done = near + (74 if phone else 66)
    if not phone:
        end = done = max(end, done)
    here = [
        ("skills/commit-helper/", "the folder"),
        ("SKILL.md", ""),
        ("style.md", "no references/ in it"),
    ]
    shelf = (left - 4, near, fwidth - 2 * pad + 8, done - near - (12 if phone else 14))
    step = shelf[3] / len(here)
    files = pic.box(shelf, 8, "canvas") + "".join(
        say(left + 8 + 14 * bool(i), near + step * (i + 0.5) + 4.2, name, "m n")
        + say(left + shelf[2] - 14, near + step * (i + 0.5) + 4.2, note, "s d", "end")
        for i, (name, note) in enumerate(here)
    )
    pic.parts[slot:slot] = [
        pic.panel(
            (x, y, width, end - y), head, pad, "Nothing to install", "your terminal"
        ),
        pic.panel(
            (fx, fy, fwidth, done - fy), head, pad, "SKILL.md", "skills/commit-helper"
        ),
        files,
        pic.frame(stops),
    ]
    pic.add(*rows, f"<g>{pic.slide(shift)}{''.join(moved)}</g>")
    pic.write(
        "install",
        done + (10 if phone else 20),
        "Run it once, fix the lines it names, run it again",
        f"In a terminal, {COMMAND} reads the skill commit-helper and finds two errors and one "
        "warning. "
        + " ".join(f"{code} {RULES[code][0]}: {message}." for code, message in FOUND)
        + " The name is changed to commit-helper and the link to style.md. The second run "
        f"prints: {total(0, 0, 0)}.",
        sizes,
    )


# ---------------------------------------------------------------------- how it works

# A part of the skill, its rule group, the finding (or none) and what it means.
PARTS = [
    (
        "owner: docs-team",
        "Frontmatter",
        "0",
        "SC018",
        "not in the spec, no known client reads it",
    ),
    (
        "model: haiku",
        "Client fields",
        "3",
        "SC301",
        "not in the spec, but Claude Code reads it",
    ),
    ("", "Body size", "2", "", "under 500 lines and about 5000 tokens"),
    ("scripts/diff.sh", "Links and files", "1", "SC104", "SKILL.md never mentions it"),
    (
        "evals/evals.json",
        "Trigger tests",
        "4",
        "SC402",
        "only 1 negative trigger, aim for 2",
    ),
]
PLACES = [
    ("Terminal", "the list and exit code 1"),
    ("GitHub Action", "notes on the pull request"),
    ("pre-commit", "the commit stops"),
    ("Playground", "findings as you type"),
]


def how_it_works(theme: str, phone: bool) -> None:
    """One skill, part by part: its rule group, the finding, and the count that decides."""
    beat = 1.45
    ends = 1.7 + beat * len(PARTS)
    pic = Picture("how", theme, phone, clock=ends + 4.9)
    if phone:
        x, width, top, row = 12, 316, 56, 76
        sizes = {"t": 14, "s": 11, "n": 11.5, "r": 12.5, "k": 11}
        a = b = c = x + 12
    else:
        x, width, top, row = 24, 832, 62, 52
        sizes = {"t": 15, "s": 12.5, "n": 12.5, "r": 13.5, "k": 12.5}
        a, b, c = x + 26, x + 262, x + 412
    right = x + width - (12 if phone else 18)
    bands = [(x + 6, top + 6 + row * i, width - 12, row) for i in range(len(PARTS))]
    base = top + row * len(PARTS) + 12
    bar = (x, base + 12, width, 78 if phone else 48)

    if phone:
        pic.add(
            say(x, 26, "One skill, part by part", "t b"),
            say(x, 44, "every part has its own rules", "s d"),
        )
    else:
        heads = (
            (x, "1", "One skill"),
            (b, "2", "Its rules"),
            (c, "3", "What they find"),
        )
        pic.add(*(pair(at, 40, "t b", n, text, ("d", "")) for at, n, text in heads))
    pic.add(pic.box((x, top, width, base - top), 10, "paper"))
    pic.add(
        *(
            pic.line(f"M{num(x + 14 if phone else b - 14)} {num(band[1])}H{num(right)}")
            for band in bands[1:]
        )
    )
    if not phone:
        # SKILL.md is one page over the first three rows; the two files follow it.
        page = (x + 14, bands[0][1] + 6, 220, 3 * row - 12)
        pic.add(pic.sheet(page))
        for band in bands[3:]:
            pic.add(pic.sheet((x + 14, band[1] + 9, 220, row - 18)))
        pic.add(
            say(x + 14 + 220 - 20, page[1] + 17, "SKILL.md", "s d", "end"),
            pic.bars(a, bands[2][1] + 12, 172, 150, 184),
        )
    pic.add(pic.box(bar, 10, "paper"))
    line_y = bar[1] + (26 if phone else 29)
    result = (bar[0] + 6, bar[1] + 6, bar[2] - 12, bar[3] - 12)
    pic.add(
        pic.frame(
            [(1.7 + beat * i, band) for i, band in enumerate(bands)]
            + [(ends + 0.2, result)]
        )
    )

    counts = {"error": 0, "warning": 0, "info": 0}
    states = [(1.2, total(0, 0, 0))]
    for i, (part, group, digit, code, means) in enumerate(PARTS):
        at, y = 1.7 + beat * i, bands[i][1]
        rules = f"{SIZE[digit]} rules, SC{digit}xx"
        alias, severity = RULES.get(code, ("", ""))
        rule = f"{code} {alias}" if code else "nothing found"
        if phone:
            chip = (right - 62, y + 9, 62, 20)
            named = part or "the text of SKILL.md"
            pic.add(
                say(a, y + 23, named, "m n b" if part else "r b"),
                say(a, y + 38, f"{group}: {rules}", "k d"),
            )
            words = say(a, y + 54, rule, "m k" if code else "k") + say(
                a, y + 68, means, "k d"
            )
        else:
            chip = (right - 72, y + 14, 72, 24)
            if part:
                pic.add(say(a, y + row / 2 + 4.6, part, "m n b"))
            pic.add(say(b, y + 23, group, "r b"), say(b, y + 40, rules, "k d"))
            words = say(c, y + 23, rule, "m n b" if code else "k b") + say(
                c, y + 40, means, "k d"
            )
        middle, low = chip[0] + chip[2] / 2, chip[1] + chip[3] / 2 + 4.4
        look = {"error": "k b x", "warning": "k b", "info": "k d", "": "k b o"}[
            severity
        ]
        edge = pic.color["bad" if severity == "error" else "edge"]
        mark = say(middle, low, severity or "ok", look, "middle")
        pic.add(
            pic.enter(at + 0.1, words),
            pic.enter(at + 0.45, (pic.box(chip, chip[3] / 2, "canvas", edge)) + mark),
        )
        if severity:
            # The result drops into the count below.
            counts[severity] += 1
            states.append((at + 1.15, total(*counts.values())))
            place = {"error": 25, "warning": 38, "info": 48}[severity]
            way = (x + 20 + 7.2 * place - middle, line_y - low)
            if phone:
                way = (x + 14 + 6.6 * (place - 20) - middle, line_y + 16 - low)
            pic.add(
                '<g opacity="0">'
                + pic.track(
                    "opacity",
                    [
                        (0, 0),
                        (at + 0.6, 0),
                        (at + 0.7, 1),
                        (at + 0.9, 1),
                        (at + 1.1, 0),
                    ],
                )
                + pic.slide([(0, (0, 0)), (at + 0.65, (0, 0)), (at + 1.15, way)])
                + f"{mark}</g>"
            )

    # The count, as the tool prints it, and the exit code it leads to.
    for i, (at, text) in enumerate(states):
        until = states[i + 1][0] if i + 1 < len(states) else pic.clock
        last = until == pic.clock
        points = [(0, 1), (1.2, 0), (at, 1)] if last else [(0, 0), (at, 1), (until, 0)]
        pic.add(
            f'<g opacity="{int(last)}">{pic.track("opacity", points, jump=True)}'
            f"{tally(x + (14 if phone else 20), line_y, text, 'm n', 16 if phone else 0)}</g>"
        )
    if phone:
        verdict = pair(
            x + 14, line_y + 34, "k", "exit 1", "because of the error", ("m b x", "d")
        )
    else:
        verdict = say(right, line_y, "exit 1", "m n b x", "end") + say(
            right - 58, line_y, "only the error fails the run", "k d", "end"
        )
    pic.add(pic.enter(ends + 0.4, verdict))

    # Where the same rules run.
    y = bar[1] + bar[3] + (24 if phone else 28)
    pic.add(
        say(x, y, "Four places to run it", "t b")
        if phone
        else pair(x, y, "t b", "4", "Where it runs", ("d", ""))
    )
    y += 11 if phone else 13
    columns, gap = (2, 10) if phone else (4, 12)
    wide, high = (width - gap * (columns - 1)) / columns, 46 if phone else 52
    for i, (place, what) in enumerate(PLACES):
        left = x + (wide + gap) * (i % columns)
        low = y + (high + gap) * (i // columns)
        ink = left + (10 if phone else 14)
        pic.add(
            pic.box((left, low, wide, high), 8, "paper"),
            say(ink, low + high / 2 - 4, place, "r b"),
            pic.enter(
                ends + 0.8 + 0.25 * i, say(ink, low + high / 2 + 13, what, "k d")
            ),
        )
    bottom = y + (high + gap) * (len(PLACES) // columns) - gap
    pic.write(
        "how-it-works",
        bottom + (12 if phone else 24),
        "How skillcheck reads a skill",
        "One skill, part by part. "
        + " ".join(
            f"{group}, {SIZE[digit]} rules: "
            + (
                f"{part} gives {code} {RULES[code][0]}, {RULES[code][1]}, {means}."
                if code
                else f"nothing found, the text is {means}."
            )
            for part, group, digit, code, means in PARTS
        )
        + f" The count is: {states[-1][1]}. The error makes the exit code 1. Where it runs: "
        + "; ".join(f"{place}, {what}" for place, what in PLACES)
        + ".",
        sizes,
    )


for theme in THEMES:
    for phone in (False, True):
        run_it_once(theme, phone)
        how_it_works(theme, phone)
