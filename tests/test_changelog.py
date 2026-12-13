"""CHANGELOG.md gives the notes of a release: its form is checked like code."""

from pathlib import Path
import re
import sys

import pytest

import changelog
from changelog import (
    CHANGELOG,
    Section,
    main,
    notes,
    problems,
    sections,
    unwrapped,
)

GOOD = """\
# Changelog

What changed.

## [Unreleased]

### Added

- A change that waits for its release.

## [v1.1.0] - 2026-12-12

### Changed

- The buttons are alike.

### Fixed

- A link.

## [v1.0.0] - 2026-12-11

### Added

- The page.
"""
NOT_A_HEADING = (
    "'## v1.1.0 - 2026-12-12' is not the heading of a section: ## [vX.Y.Z] - YYYY-MM-DD"
)
UNKNOWN_GROUP = (
    "[v1.1.0] has a group '### Repaired': the groups are Added, Changed,"
    " Deprecated, Removed, Fixed, Security"
)


def test_the_sections_are_read_in_their_order() -> None:
    assert sections(text=GOOD) == [
        Section(
            name="Unreleased",
            date=None,
            body="### Added\n\n- A change that waits for its release.",
        ),
        Section(
            name="v1.1.0",
            date="2026-12-12",
            body="### Changed\n\n- The buttons are alike.\n\n### Fixed\n\n- A link.",
        ),
        Section(name="v1.0.0", date="2026-12-11", body="### Added\n\n- The page."),
    ]


def test_the_notes_of_a_version_are_its_section() -> None:
    # up to the next version, without the heading and with one line break at the end
    assert notes(text=GOOD, version="v1.1.0") == (
        "### Changed\n\n- The buttons are alike.\n\n### Fixed\n\n- A link.\n"
    )
    assert notes(text=GOOD, version="v1.0.0") == "### Added\n\n- The page.\n"


def test_a_wrapped_sentence_is_one_line_of_the_notes() -> None:
    """GitHub breaks a line of a release wherever its notes have a line break."""
    wrapped: str = GOOD.replace(
        "- The page.",
        "The page, rebuilt:\nsee the issues.\n\n- The page,\n  in four languages,\n  and two themes.\n- Its pictures.",
    )
    assert notes(text=wrapped, version="v1.0.0") == (
        "### Added\n\n"
        "The page, rebuilt: see the issues.\n\n"
        "- The page, in four languages, and two themes.\n"
        "- Its pictures.\n"
    )


def test_what_is_not_a_sentence_keeps_its_lines() -> None:
    body: str = (
        "### Added\n"
        "- A table:\n"
        "\n"
        "| File | Theme |\n"
        "| --- | --- |\n"
        "| a.png | dark |\n"
        "then a command,\n"
        "to run:\n"
        "```bash\n"
        "make notes \\\n"
        "  VERSION=v1.0.0\n"
        "```\n"
        "and a list:\n"
        "  - one\n"
        "    and a half\n"
        "1. two"
    )
    assert unwrapped(body=body) == (
        "### Added\n"
        "- A table:\n"
        "\n"
        "| File | Theme |\n"
        "| --- | --- |\n"
        "| a.png | dark |\n"
        "then a command, to run:\n"
        "```bash\n"
        "make notes \\\n"
        "  VERSION=v1.0.0\n"
        "```\n"
        "and a list:\n"
        "  - one and a half\n"
        "1. two"
    )
    assert unwrapped(body="") == ""


@pytest.mark.parametrize(
    argnames=("text", "version", "reason"),
    argvalues=[
        (GOOD, "v2.0.0", "CHANGELOG.md has no section '## [v2.0.0] - YYYY-MM-DD'"),
        # what waits for a release is not the notes of one
        (GOOD, "Unreleased", "'Unreleased' is not a version: vX.Y.Z"),
        # a tag is written with its v: the heading of the section too
        (GOOD, "1.1.0", "'1.1.0' is not a version: vX.Y.Z"),
        (
            GOOD.replace("- The page.", "Soon."),
            "v1.0.0",
            "the section [v1.0.0] of CHANGELOG.md is empty",
        ),
    ],
)
def test_a_version_without_notes_is_refused(
    text: str, version: str, reason: str
) -> None:
    with pytest.raises(
        expected_exception=ValueError, match=f"^{re.escape(pattern=reason)}$"
    ):
        notes(text=text, version=version)


def test_a_changelog_in_form_has_no_problem() -> None:
    assert problems(text=GOOD) == []


@pytest.mark.parametrize(
    argnames=("old", "new", "problem"),
    argvalues=[
        ("## [v1.1.0] - 2026-12-12", "## v1.1.0 - 2026-12-12", NOT_A_HEADING),
        (
            "## [Unreleased]",
            "## [Next]",
            "the file must start with one '## [Unreleased]' section",
        ),
        (
            "## [v1.0.0] - 2026-12-11",
            "## [Unreleased]",
            "the file must start with one '## [Unreleased]' section",
        ),
        ("## [v1.1.0] -", "## [1.1.0] -", "[1.1.0] is not a version: vX.Y.Z"),
        (
            "## [v1.1.0] - 2026-12-12",
            "## [v1.1.0]",
            "[v1.1.0] has no date: ## [v1.1.0] - YYYY-MM-DD",
        ),
        (
            "## [v1.1.0] - 2026-12-12",
            "## [v1.1.0] - 2026-13-40",
            "[v1.1.0] has no date: ## [v1.1.0] - YYYY-MM-DD",
        ),
        (
            "## [v1.1.0] - 2026-12-12",
            "## [v1.1.0] - 20261212",
            "[v1.1.0] has no date: ## [v1.1.0] - YYYY-MM-DD",
        ),
        (
            "- The page.",
            "Soon.",
            "[v1.0.0] has no entry: a release lists what it changes",
        ),
        ("### Fixed", "### Repaired", UNKNOWN_GROUP),
        (
            "## [v1.0.0] - 2026-12-11",
            "## [v1.2.0] - 2026-12-11",
            "the versions go from the newest to the oldest, each one once",
        ),
        (
            "## [v1.0.0] - 2026-12-11",
            "## [v1.1.0] - 2026-12-11",
            "the versions go from the newest to the oldest, each one once",
        ),
    ],
)
def test_a_fault_of_form_is_reported(old: str, new: str, problem: str) -> None:
    assert GOOD.count(old) == 1
    assert problem in problems(text=GOOD.replace(old, new))


def test_a_file_without_section_is_reported() -> None:
    assert problems(text="# Changelog\n") == [
        "the file must start with one '## [Unreleased]' section"
    ]


def test_the_changelog_of_the_repository_is_in_form() -> None:
    text: str = CHANGELOG.read_text(encoding="utf-8")
    assert problems(text=text) == []
    # every version of the file can be published
    for section in sections(text=text)[1:]:
        assert notes(text=text, version=section.name)


def test_the_command_prints_the_notes_of_a_version(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    file: Path = tmp_path / "CHANGELOG.md"
    file.write_text(data=GOOD, encoding="utf-8")
    monkeypatch.setattr(target=changelog, name="CHANGELOG", value=file)
    assert main(argv=["notes", "v1.0.0"]) == 0
    assert capsys.readouterr().out == "### Added\n\n- The page.\n"
    # the workflow gives the version as the argument of the command
    monkeypatch.setattr(
        target=sys, name="argv", value=["changelog.py", "notes", "v1.1.0"]
    )
    assert main() == 0
    assert capsys.readouterr().out.startswith("### Changed\n")


def test_the_command_checks_the_form_of_the_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The pre-commit hook: 0 and one line when the file is in form, 1 and the faults."""
    file: Path = tmp_path / "CHANGELOG.md"
    file.write_text(data=GOOD, encoding="utf-8")
    monkeypatch.setattr(target=changelog, name="CHANGELOG", value=file)
    assert main(argv=["check"]) == 0
    assert capsys.readouterr().out == "✓ CHANGELOG.md follows Keep a Changelog\n"
    file.write_text(data=GOOD.replace("### Fixed", "### Repaired"), encoding="utf-8")
    assert main(argv=["check"]) == 1
    assert capsys.readouterr().err == f"✗ CHANGELOG.md: {UNKNOWN_GROUP}\n"


def test_the_command_exits_with_1_or_2_when_it_prints_no_notes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    file: Path = tmp_path / "CHANGELOG.md"
    file.write_text(data=GOOD, encoding="utf-8")
    monkeypatch.setattr(target=changelog, name="CHANGELOG", value=file)
    assert main(argv=["notes", "v9.9.9"]) == 1
    out, err = capsys.readouterr()
    # nothing on the standard output: a release never gets a line of error as notes
    assert out == ""
    assert err == ("error: CHANGELOG.md has no section '## [v9.9.9] - YYYY-MM-DD'\n")
    assert main(argv=[]) == 2
    assert main(argv=["v1.0.0"]) == 2
    assert main(argv=["--help"]) == 2
    assert capsys.readouterr().err.count("usage: python scripts/changelog.py") == 3
