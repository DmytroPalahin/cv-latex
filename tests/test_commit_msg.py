import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

import commit_msg
from commit_msg import MAX_HEADER, check_range, main, validate


@pytest.mark.parametrize(
    argnames="message",
    argvalues=[
        "✨ feat(content): add a project",
        "✨ feat(reserve): add the link to my X profile, commented in the header",
        "👷 build(cv): rebuild the PDFs and previews",
        "♻ refactor(scripts): write the type of each variable where it is assigned",
        "🚀 chore(release): v3.3.0",
        "fix: correct the tag rename example",
        "📝 docs(ru): translate the guide",
        "✨💥 feat(readme)!: rename the README of a language",
        "♻️ refactor(tools): split the renderer",
        "👷 ci(deps): bump actions/checkout from 6 to 7",
        ":sparkles: feat: shortcode emoji",
        "chore(release): 1.0.0\n\nBody text.",
        "Merge branch 'main' into feat/x",
        "Merge pull request #26 from DmytroPalahin/docs/manual",
        "Merge 67c0e36 into 2c1de86",
        "\n\nfix: a subject after empty lines",
        "feat: " + "x" * (MAX_HEADER - len("feat: ")),
        'Revert "feat: something"',
        "fixup! fix: something",
        (
            "fix: subject\n\n# Please enter the commit message\n"
            "# ------------------------ >8 ------------------------\ndiff --git a b"
        ),
    ],
)
def test_valid_messages(message: str) -> None:
    assert validate(message=message) is None


@pytest.mark.parametrize(
    argnames=("message", "reason"),
    argvalues=[
        ("small fix", "Conventional Commits"),
        ("upd pdfs", "Conventional Commits"),
        ("feature: add something", "Conventional Commits"),
        ("feat:missing space", "Conventional Commits"),
        ("WIP feat: something", "Conventional Commits"),
        ("feat: " + "x" * 120, "characters"),
        ("feat: " + "x" * (MAX_HEADER + 1 - len("feat: ")), "100 at most"),
        ("Привет мир feat: a word is not an emoji", "Conventional Commits"),
        ("Merge the two tables of the guide", "Conventional Commits"),
        ("\n# only a comment\n", "empty"),
        ("feat: subject\nbody right after", "second line"),
        ("", "empty"),
    ],
)
def test_invalid_messages(message: str, reason: str) -> None:
    error: str | None = validate(message=message)
    assert error is not None
    assert reason in error


def test_the_hook_exits_with_0_1_or_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    message: Path = tmp_path / "COMMIT_EDITMSG"
    message.write_text(
        data="🐛 fix(en): correct the tag rename example\n", encoding="utf-8"
    )
    assert main(argv=[str(object=message)]) == 0
    assert capsys.readouterr().err == ""
    message.write_text(data="small fix\n", encoding="utf-8")
    assert main(argv=[str(object=message)]) == 1
    assert capsys.readouterr().err.startswith("✗ 'small fix' does not follow")
    assert main(argv=[]) == 2
    assert capsys.readouterr().err.startswith("usage:")


@pytest.fixture
def history(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A repository with three commits: a first one, a valid one, a refused one."""
    for name in [name for name in os.environ if name.startswith("GIT_")]:
        monkeypatch.delenv(name=name)  # a hook exports the repository of the commit
    monkeypatch.setenv(name="HOME", value=str(object=tmp_path))
    monkeypatch.setenv(name="GIT_CONFIG_NOSYSTEM", value="1")
    git: str | None = shutil.which(cmd="git")
    assert git
    repo: Path = tmp_path / "repo"
    commit: list[str] = [
        git,
        "-c",
        "user.name=Test",
        "-c",
        "user.email=test@example.com",
    ]
    commit += ["-c", "commit.gpgsign=false", "commit", "-q", "--allow-empty"]
    # git by its full path, with arguments written in this test
    subprocess.run(args=[git, "init", "-q", str(object=repo)], check=True)
    for subject in [
        "🎉 chore: first commit",
        "🐛 fix(en): a valid subject",
        "small fix",
    ]:
        subprocess.run(
            args=[*commit, "-m", f"{subject}\n\nA body.\n"], cwd=repo, check=True
        )
    return repo


def test_the_commits_of_a_range_are_checked(
    history: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert check_range(revisions="HEAD~2..HEAD~1", cwd=history) == 0
    assert capsys.readouterr().out.startswith("✓ 1 commit message(s)")
    assert check_range(revisions="HEAD~2..HEAD", cwd=history) == 1
    refused: list[str] = capsys.readouterr().err.splitlines()
    assert len(refused) == 3  # one commit, and the three lines of its message
    assert "'small fix' does not follow Conventional Commits" in refused[0]


def test_a_range_that_git_does_not_know_is_an_error_of_usage(
    history: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert check_range(revisions="no-such-branch..HEAD", cwd=history) == 2
    assert capsys.readouterr().err.startswith("error: ")
    assert check_range(revisions="--all", cwd=history) == 2


def test_a_machine_without_git_is_an_error_of_usage(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv(name="PATH", value=str(object=tmp_path))
    assert check_range(revisions="HEAD~1..HEAD", cwd=tmp_path) == 2
    assert capsys.readouterr().err == "error: git is not installed\n"


def test_the_hook_reads_the_arguments_of_its_command(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """git starts the hook with the file of the message as its only argument."""
    message: Path = tmp_path / "COMMIT_EDITMSG"
    message.write_text(data="📝 docs(readme): list the hooks\n", encoding="utf-8")
    monkeypatch.setattr(
        target=sys, name="argv", value=["commit_msg.py", str(object=message)]
    )
    assert main() == 0


def test_a_range_is_given_to_the_check_of_the_commits(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """`make commits` and CI start the tool this way, on the commits of a branch."""
    asked: list[str] = []

    def check(revisions: str) -> int:
        asked.append(revisions)
        return 1

    monkeypatch.setattr(target=commit_msg, name="check_range", value=check)
    assert main(argv=["--range", "origin/main..HEAD"]) == 1
    assert asked == ["origin/main..HEAD"]
