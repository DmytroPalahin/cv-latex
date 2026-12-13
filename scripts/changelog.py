"""CHANGELOG.md: the form of the file, and the notes of a release.

    python scripts/changelog.py check            check the form of the file
    python scripts/changelog.py notes v1.2.0     print the notes of a version

The file follows Keep a Changelog: `## [Unreleased]` first, then one section per
version, the newest first, each `## [vX.Y.Z] - YYYY-MM-DD` with its changes under
Added, Changed, Removed or Fixed. A tag publishes the section of its name as the
notes of a release. A heading that misses the form would be read as text of the
section above it: `problems` reads the whole file, and a test calls it.

The file wraps its lines, and GitHub shows a release with a line break wherever its
notes have one: the notes carry each paragraph and each entry on one line.

The module needs the standard library only: the job that publishes a release runs
it with the Python of the runner, and installs nothing.

From git-cheat-sheet and DmytroPalahin; the sections are named as the tags of this
repository write them, with their v. The link references of git-cheat-sheet are left
out: two old sections, v1.0.0 and v1.2.0, have no tag on GitHub to compare with.
"""

from __future__ import annotations

from dataclasses import dataclass
import datetime as dt
from itertools import pairwise
from pathlib import Path
import re
import sys

ROOT: Path = Path(__file__).resolve().parent.parent
CHANGELOG: Path = ROOT / "CHANGELOG.md"
UNRELEASED = "Unreleased"
# a heading of the second level: a section, or a line that misses the form of one
HEADING: re.Pattern[str] = re.compile(pattern=r"^## .*$", flags=re.MULTILINE)
SECTION: re.Pattern[str] = re.compile(
    pattern=r"^## \[(?P<name>[^\]]+)\](?: - (?P<date>\S+))?$", flags=re.MULTILINE
)
# a version as its tag writes it
VERSION: re.Pattern[str] = re.compile(pattern=r"v(\d+)\.(\d+)\.(\d+)")
DATE: re.Pattern[str] = re.compile(pattern=r"\d{4}-\d{2}-\d{2}")
GROUP: re.Pattern[str] = re.compile(pattern=r"^### (.+)$", flags=re.MULTILINE)
ENTRY: re.Pattern[str] = re.compile(pattern=r"^- \S", flags=re.MULTILINE)
# a line that starts a block of its own: a heading, an entry of a list, a row of a table
BLOCK: re.Pattern[str] = re.compile(pattern=r"\s*(?:#{1,6} |[-*+] |\d+[.)] |\|)")
# the line that opens or closes a block of code
FENCE = "```"
GROUPS: tuple[str, ...] = (
    "Added",
    "Changed",
    "Deprecated",
    "Removed",
    "Fixed",
    "Security",
)


@dataclass(frozen=True)
class Section:
    # "Unreleased", or a version as its tag writes it: v1.2.0
    name: str
    date: str | None
    body: str


def sections(text: str) -> list[Section]:
    """The sections of the file, in its order: a heading, and its lines up to the next."""
    found: list[re.Match[str]] = list(SECTION.finditer(string=text))
    # where each heading starts, then the end of the file: a section lies between two
    bounds: list[int] = [*(match.start() for match in found), len(text)]
    return [
        Section(
            name=match["name"],
            date=match["date"],
            body=text[match.end() : end].strip(),
        )
        for match, (_, end) in zip(found, pairwise(bounds), strict=True)
    ]


def number(version: str) -> tuple[int, ...] | None:
    """The three numbers of a version, or None when it is not written vX.Y.Z."""
    match: re.Match[str] | None = VERSION.fullmatch(string=version)
    return tuple(int(part) for part in match.groups()) if match else None


def is_a_date(text: str) -> bool:
    if not DATE.fullmatch(string=text):
        return False
    try:
        dt.date.fromisoformat(text)
    except ValueError:
        return False
    return True


def problems(text: str) -> list[str]:
    """What is wrong with the form of the file, one line per problem."""
    found: list[Section] = sections(text=text)
    issues: list[str] = [
        f"'{heading}' is not the heading of a section: ## [vX.Y.Z] - YYYY-MM-DD"
        for heading in HEADING.findall(string=text)
        if not SECTION.fullmatch(string=heading)
    ]
    names: list[str] = [section.name for section in found]
    if names[:1] != [UNRELEASED] or names.count(UNRELEASED) != 1:
        issues.append(f"the file must start with one '## [{UNRELEASED}]' section")
    releases: list[Section] = [
        section for section in found if section.name != UNRELEASED
    ]
    for section in releases:
        if number(version=section.name) is None:
            issues.append(f"[{section.name}] is not a version: vX.Y.Z")
        if section.date is None or not is_a_date(text=section.date):
            issues.append(
                f"[{section.name}] has no date: ## [{section.name}] - YYYY-MM-DD"
            )
        if not ENTRY.search(string=section.body):
            issues.append(
                f"[{section.name}] has no entry: a release lists what it changes"
            )
    for section in found:
        issues.extend(
            f"[{section.name}] has a group '### {group}':"
            f" the groups are {', '.join(GROUPS)}"
            for group in GROUP.findall(string=section.body)
            if group not in GROUPS
        )
    numbers: list[tuple[int, ...]] = [
        numbered
        for section in releases
        if (numbered := number(version=section.name)) is not None
    ]
    if any(newer <= older for newer, older in pairwise(numbers)):
        issues.append("the versions go from the newest to the oldest, each one once")
    return issues


def unwrapped(body: str) -> str:
    """A text with each paragraph and each entry of a list on one line.

    A line goes after the one before it when it continues its sentence: both hold
    text, and neither is a heading, a row of a table or a line of a block of code.
    """
    lines: list[str] = []
    in_code: bool = False
    for line in body.splitlines():
        fence: bool = line.lstrip().startswith(FENCE)
        continues: bool = (
            bool(lines)
            and not in_code
            and not fence
            and line.strip() != ""
            and not BLOCK.match(string=line)
            and lines[-1].strip() != ""
            and not lines[-1].lstrip().startswith(("#", "|", FENCE))
        )
        if continues:
            lines[-1] = f"{lines[-1]} {line.strip()}"
        else:
            lines.append(line)
        if fence:
            in_code = not in_code
    return "\n".join(lines)


def notes(text: str, version: str) -> str:
    """The section of a version, unwrapped: the notes of its release."""
    if number(version=version) is None:
        raise ValueError(f"'{version}' is not a version: vX.Y.Z")
    for section in sections(text=text):
        if section.name == version:
            if not ENTRY.search(string=section.body):
                raise ValueError(f"the section [{version}] of CHANGELOG.md is empty")
            return unwrapped(body=section.body) + "\n"
    raise ValueError(f"CHANGELOG.md has no section '## [{version}] - YYYY-MM-DD'")


def main(argv: list[str] | None = None) -> int:
    args: list[str] = sys.argv[1:] if argv is None else argv
    match args:
        case ["check"]:
            issues: list[str] = problems(text=CHANGELOG.read_text(encoding="utf-8"))
            if issues:
                print(
                    "\n".join(f"✗ CHANGELOG.md: {issue}" for issue in issues),
                    file=sys.stderr,
                )
                return 1
            print("✓ CHANGELOG.md follows Keep a Changelog")
            return 0
        case ["notes", version]:
            try:
                sys.stdout.write(
                    notes(text=CHANGELOG.read_text(encoding="utf-8"), version=version)
                )
            except ValueError as error:
                print(f"error: {error}", file=sys.stderr)
                return 1
            return 0
        case _:
            print(
                "usage: python scripts/changelog.py check\n"
                "       python scripts/changelog.py notes vX.Y.Z",
                file=sys.stderr,
            )
            return 2


if __name__ == "__main__":
    raise SystemExit(main())
