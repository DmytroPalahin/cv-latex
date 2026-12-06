"""The workflows of .github/workflows/ keep promises that no run of CI checks.

An action called by tag runs whatever commit the tag points to that day: every action
is pinned to a commit, with its version in a comment for the reader and for Dependabot.

`make check` repeats the checks of CI: both look for the same words in the text of a PDF.
"""

from pathlib import Path
import re
import shlex

ROOT: Path = Path(__file__).resolve().parent.parent
WORKFLOWS: list[Path] = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
USES: re.Pattern[str] = re.compile(
    r"\s*(?:- )?uses: (?P<action>\S+)@(?P<ref>\S+?)(?: # (?P<version>\S+))?"
)


def actions_of(workflow: Path) -> list[re.Match[str]]:
    """Each `uses:` line of a workflow: the action, what it is pinned to, its comment."""
    lines: list[str] = workflow.read_text(encoding="utf-8").splitlines()
    called: list[str] = [line for line in lines if re.match(r"\s*(- )?uses:", line)]
    found: list[re.Match[str]] = [
        match for line in called if (match := USES.fullmatch(line))
    ]
    assert len(found) == len(called), f"{workflow.name}: a `uses:` line was not read"
    return found


def test_every_action_is_pinned_to_a_commit() -> None:
    assert WORKFLOWS, "no workflow found in .github/workflows/"
    for workflow in WORKFLOWS:
        actions: list[re.Match[str]] = actions_of(workflow)
        assert actions, f"{workflow.name} calls no action"
        for used in actions:
            where: str = f"{workflow.name}: {used['action']}"
            assert re.fullmatch(r"[0-9a-f]{40}", used["ref"]), (
                f"{where} is pinned to '{used['ref']}', not to a commit hash"
            )
            assert re.fullmatch(r"v?\d+(\.\d+)*", used["version"] or ""), (
                f"{where} has no version in a comment after its hash"
            )


def test_ci_and_make_check_look_for_the_same_keywords() -> None:
    makefile: str = (ROOT / "Makefile").read_text(encoding="utf-8")
    workflow: str = (ROOT / ".github" / "workflows" / "latex.yml").read_text(
        encoding="utf-8"
    )
    of_make: re.Match[str] | None = re.search(
        r"^KEYWORDS\s*\?=\s*(.+)$", makefile, flags=re.MULTILINE
    )
    of_ci: re.Match[str] | None = re.search(
        r"^\s*for kw in (.+); do$", workflow, flags=re.MULTILINE
    )
    assert of_make, "the Makefile has no KEYWORDS line"
    assert of_ci, "latex.yml has no `for kw in …; do` line"
    assert shlex.split(of_make.group(1)) == shlex.split(of_ci.group(1))
