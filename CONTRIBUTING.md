# 🤝 Contributing

This repository holds my personal CV: its content is mine, so pull requests that change the CV are out of scope.

The template and the tools around it are open to everyone:

- 🐛 a bug in a script, the `Makefile` or a workflow: open an [issue](https://github.com/DmytroPalahin/cv-latex/issues/new/choose), from its form
- 💡 an idea for the template or the checks (ATS, links, job-offer matching): open an issue to discuss it
- 📝 a typo or a broken link in the documentation
- 🔐 a security problem: report it privately, as [SECURITY.md](SECURITY.md) says, never in a public issue

To reuse the template for your own CV, **fork** the repository and adapt it under the [MIT License](LICENSE).

Everyone who takes part follows the [code of conduct](CODE_OF_CONDUCT.md). The rest of this document is the manual of the repository, and doubles as my own checklist; [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) says how the CV is built and checked, and why.

| To | Read |
| --- | --- |
| run the repository for the first time | [First run, step by step](#first-run-step-by-step) |
| change a CV | [Try and check a change](#try-and-check-a-change), [Editing rules (ATS)](#%EF%B8%8F-editing-rules-ats) |
| work on the tooling | [Python scripts and uv](#python-scripts-and-uv), [Pre-commit hooks](#pre-commit-hooks), [Automation](#-automation), [Dependencies](#-dependencies) |
| open an issue or a pull request | [Issues and pull requests](#-issues-and-pull-requests) |
| write a commit | [Commit messages](#-commit-messages) |
| make a release | [Changelog and releases](#-changelog-and-releases) |
| understand a refusal of GitHub | [Branch and tag rules](#-branch-and-tag-rules), [Security settings](#-security-settings) |
| get out of an error | [Troubleshooting](#-troubleshooting) |

**Contents:** [Naming conventions](#-naming-conventions) · [Local development](#-local-development) · [Editing rules (ATS)](#%EF%B8%8F-editing-rules-ats) · [Issues and pull requests](#-issues-and-pull-requests) · [Automation](#-automation) · [Branch and tag rules](#-branch-and-tag-rules) · [Security settings](#-security-settings) · [Dependencies](#-dependencies) · [Commit messages](#-commit-messages) · [Changelog and releases](#-changelog-and-releases) · [Troubleshooting](#-troubleshooting)

---

## 📐 Naming conventions

Published CVs are named `cv-dmytro-palahin-<lang>.tex` (and `.pdf`):

| Part | Meaning |
| :---: | --- |
| `<lang>` | `en` English · `fr` French |

They are the base CV, with a Data Engineer / MLOps focus. For each application, a copy adapted to the offer is made from it and kept locally.

Offer-specific CVs (`src/other/`), older versions (`src/old/`), other variants, the personal photo, private application texts and the previous LinkedIn banner (`linkedin-banner/old/`) stay local: they are listed in `.gitignore`.

The README is written twice: `README.md` in English, the page GitHub shows first, and `README.fr.md` in French, for recruiters; a link at the top of each switches the language. The French one translates the part a recruiter reads and links to the English one for the technical part. A change of the CVs, the stack or the certificates goes in both files: `make test` checks that both link the same CVs, previews and certificates, and that every link of the Markdown files opens.

---

## 🔧 Local development

### Prerequisites

- **pdfLaTeX** with `latexmk`: [TeX Live](https://www.tug.org/texlive/) / [MacTeX](https://www.tug.org/mactex/) 2021 or newer, or [MiKTeX](https://miktex.org/)
- Packages: `lmodern`, `microtype`, `enumitem`, `geometry`, `hyperref`, `bookmark`, `ly1`, `babel` (english, french); for the LinkedIn banner: `standalone`, `tikz`, `inter`, `etoolbox`
- Optional, for the `make` shortcuts: GNU Make (preinstalled on macOS) and [Poppler](https://poppler.freedesktop.org/) for `pdfinfo`, `pdftotext` and `pdftoppm` (`brew install poppler`)
- Optional, for `make links`: [lychee](https://lychee.cli.rs/) (`brew install lychee`), which reads the links of the Markdown files
- Optional, for the Python scripts (`make ats`, `links`, `match`, `test`): [uv](https://docs.astral.sh/uv/) (`brew install uv`). The first `uv run` creates the environment in `.venv`, with the Python version of `.python-version` (uv downloads it if it is missing) and the package versions of `uv.lock`: there is nothing to install by hand. The commands are listed under [Python scripts and uv](#python-scripts-and-uv)

### First run, step by step

For a first contact with the repository: every command, in the order to run it, with what a successful run prints. All of them run from the repository root.

#### Once

| Step | Command | What it does | What to expect |
| :---: | --- | --- | --- |
| 1 | `brew install poppler uv lychee` | installs the tools of the checks; TeX itself is in [Prerequisites](#prerequisites) | `pdfinfo -v`, `uv --version` and `lychee --version` then print a version |
| 2 | `make help` | lists every command and option | the list; nothing is built |
| 3 | `make setup` | creates `.venv` (Python and the packages of `uv.lock`), then installs the git hooks: before each commit, git checks the files and the message of the commit (see [Pre-commit hooks](#pre-commit-hooks)). It checks nothing yet | `Resolved … packages` and the packages it installs, then `pre-commit installed at .git/hooks/pre-commit` and the same line for `commit-msg` |
| 4 | `make hooks` | runs every hook on every file, the tests among them, after installing the hooks again: what git runs before each commit, at once | the two `pre-commit installed at …` lines, then one `Passed` line per hook (`Skipped` when no file concerns it) |

#### After every change of a `.tex`

| Step | Command | What it does | What to expect |
| :---: | --- | --- | --- |
| 5 | `make try` | test build in `/tmp/latex-build/try`: nothing in the repository changes | `ok: 1 page(s)`, then `text: same as …` or the lines that changed (`-` before, `+` after) |
| 6 | `make` | builds both PDFs next to their sources | `ok: src/en/cv-dmytro-palahin-en.pdf, 1 page(s)`, and the same line for `fr` |
| 7 | `make preview` | regenerates the two previews of the README | `resources/img/cv-dmytro-palahin-en.png`, and the same line for `fr` |
| 8 | `make build-check` | the checks of the Build job of CI on a fresh build: one page, text found, PDF up to date | `ok:` lines, then `All checks passed` |
| 9 | `make ats` | six programs read the PDFs, as an ATS does, and their words are compared | `ok:` lines, then `All ATS checks passed`. A `warning:` line is not a failure |
| 10 | `make links` | requests every link of the Markdown files and every web link of the PDFs (needs the network and lychee) | a last line such as `16 fine, 1 not verified, 0 failing`: what counts is `0 failing` |
| 11 | a branch, `git commit`, `git push`, a pull request ([the five commands](#-branch-and-tag-rules)) | publishes the change: the hooks of step 3 check the files and the message of the commit, CI repeats steps 8 and 9 on the pull request | one `Passed` or `Skipped` line per hook, then a green **CI** check on the pull request: merge it |

Steps 6 to 10 in one line: `make && make preview && make build-check && make ats && make links`.

#### After a change of a Python script (`scripts/`, `tests/`)

| Step | Command | What it does | What to expect |
| :---: | --- | --- | --- |
| 12 | `make test` | lint, formatting, types and unit tests; nothing is modified | `All checks passed!` (Ruff), `… files already formatted`, `All checks passed!` (ty), `… passed` with no `failed` |
| 13 | `uv run ruff check --fix scripts tests` | only if step 12 reports a lint problem: fixes what can be fixed safely | `Fixed 1 error`; what it cannot fix stays listed, to correct by hand |
| 14 | `uv run ruff format scripts tests` | only if step 12 reports a file to reformat | `1 file reformatted, … files left unchanged` |
| 15 | `make test && make ats` | once more before the commit: the scripts still pass, and still read the PDFs the same way | as in steps 12 and 9 |

#### When needed

| Command | What it does | What to expect |
| --- | --- | --- |
| `make match OFFER=scripts/example-offer.txt` | compares a job offer with the CV, here the example offer | three lists (`In the CV`, `In the Reserve only`, `Not in the CV`), the skills written another way than in the offer, then `24 of the 38 skills of the offer are on the page (63 %)` |
| `make banner` | builds the LinkedIn banner | the PNG and PDF files written in `linkedin-banner/` |
| `make social` | builds the social preview of the repository | `social-preview/social-preview-dark.png`, and the same line for `light` |
| `make watch` | repeats the test build on every save | it keeps running: stop it with Ctrl-C |
| `make clean` | deletes the build files in `/tmp/latex-build` and the caches of the Python tools | `rm -rf "/tmp/latex-build" .pytest_cache .ruff_cache .coverage htmlcov` |

A command that fails prints a line that starts with `FAIL:` or `error:`: [Troubleshooting](#-troubleshooting) gives the fix for each message.

### Build

```sh
make       # both CVs, next to their sources
make en    # one language (make fr)
```

The build stops with an error when a CV does not fit on one page. Without `make`, from the repository root:

```sh
latexmk -pdf -cd -auxdir=/tmp/latex-build -outdir=. src/en/cv-dmytro-palahin-en.tex
```

`-cd` makes `latexmk` change to the folder of the source first: `-outdir=.` then means that folder, and the PDF lands next to the `.tex`.

PDF to send, with a recruiter-friendly file name:

```sh
latexmk -pdf -cd -jobname=CV_Dmytro_Palahin_Data_Engineer -auxdir=/tmp/latex-build -outdir=. src/en/cv-dmytro-palahin-en.tex
```

### Try and check a change

```sh
make try           # test build in /tmp/latex-build/try: nothing in the repository changes
make build-check   # the checks of the Build job of CI: one page, extractable text, PDF up to date
make check         # everything CI checks: the hooks, the commit messages, the tests, then build-check and ats
make ats           # six text extractors read the PDFs next to the sources
make links         # the links of the Markdown files (lychee) and of the PDFs still open (needs the network)
```

- `make try` prints the page count and the lines of text that change compared with the current PDF, so a line that wraps or a section pushed to a second page shows at once
- `make build-check` is the gate before a commit of a CV: run `make` first, otherwise the PDF is reported as out of date. `make check` is the gate before a push: it runs `build-check` and `ats` after the hooks, the messages of the commits of the branch and the tests
- `make ats` reads each PDF with Poppler, pypdf, pdfminer.six, pdfplumber, PyMuPDF and PDFium. It fails when an extractor reads other words than the rest, when a word read from the PDF is not a word of the `.tex` source (glued, cut in two or hyphenated), when the sections are not in the order of the source, or when a font has no Unicode map. A keyword of `pdfkeywords` that is not in the text of the page, or a date that an extractor puts on a line of its own, gives a warning
- `make links` fails on a page that does not exist (HTTP 404 or 410, unknown host). A site that refuses automated requests (LinkedIn, Udemy) gives a warning, not a failure: open that link by hand from time to time
- `L=fr` limits a command to one language; `CVS=src/fr/other/<file>.tex` runs `build`, `try`, `build-check`, `ats`, `links`, `match` or `watch` on another `.tex`
- `make watch` repeats the test build on every save (stop it with Ctrl-C)
- `make clean` deletes `/tmp/latex-build`: the auxiliary files of `latexmk` and the test builds. It also deletes the caches of the Python tools (`.pytest_cache`, `.ruff_cache`) and the coverage report (`.coverage`, `htmlcov`): git ignores them all, and no file it tracks is removed
- Three more options work with these commands: `PAGES=2` for a CV of two pages (`make`, `try`, `build-check` and `ats` then expect two), `BUILD_DIR=/path` to keep the auxiliary files and the test builds somewhere else than `/tmp/latex-build` (an absolute path without spaces), `V=1` to show the output of `latexmk`
- `make help` lists every command and option

### Match a job offer

```sh
make match OFFER=path/to/offer.txt      # text or PDF file
pbpaste | make match OFFER=-            # the offer copied from the browser (macOS)
make match OFFER=scripts/example-offer.txt
```

The report sorts the skills of the offer in three groups: already on the page of the CV, waiting in the Reserve (commented lines of the `.tex`, with their line numbers: remove the `%` if the skill fits the offer and the CV stays on one page), and not in the CV at all. Under the first group, it names the skills the page writes another way than the offer (`qualité des données`, `Data Quality`): a keyword search for one does not find the other.

- Nothing leaves the machine: the script only reads the offer, the `.tex` source and `scripts/skills.txt`
- Only the skills listed in `scripts/skills.txt` are recognised (one per line: `Name | other spelling | French wording`): add a line for a term the report misses
- With both CVs (the default), the one written in the language of the offer is used; `L=en` or `L=fr` forces one
- Keep private offers out of the repository folders that are published (`application/` is in `.gitignore`)

### README previews

```sh
make preview    # both previews, from the PDFs next to the sources
```

Without `make`:

```sh
pdftoppm -png -r 600 -singlefile src/en/cv-dmytro-palahin-en.pdf resources/img/cv-dmytro-palahin-en
```

- `-singlefile` writes `cv-dmytro-palahin-en.png`, without the `-1` page suffix
- the target folder must exist: `pdftoppm` does not create it
- `-r 600` is what `make preview` uses: sharp when zoomed, files of about 2 MB; `-r 200` gives files of about 1 MB (`make preview PREVIEW_DPI=200`)

For French, run the same `latexmk` and `pdftoppm` commands with `src/fr` and the `fr` file names.

### LinkedIn banner

```sh
make banner                    # French and English, light and dark
make banner L=fr THEME=dark    # one variant
```

- One source, `linkedin-banner/linkedin-banner.tex` (pdfLaTeX + TikZ, Inter font): the texts and colours are at the top of the file, the skills in the two `\matrix` blocks, the build commands at the end
- Built on its own (from an editor, for example), the source gives the default variant: English, dark theme
- Output: `linkedin-banner/png/` (3168 × 792 px, twice the 1584 × 396 px LinkedIn expects, so that text stays sharp) and `linkedin-banner/pdf/` (vector)
- LinkedIn covers the bottom left corner with the profile photo: `GUIDES=1 sh linkedin-banner/build.sh fr light` draws that zone on a preview
- `STATUS=0 sh linkedin-banner/build.sh` builds the banner without the status label (`-plain` files), `EMAIL=0` without the email address (`-noemail` files)

### Social preview

```sh
make social                # dark and light
make social THEME=dark     # one theme
```

- One source, `social-preview/social-preview.tex`, in the style of the banner: the texts are at the top of the file, the skills in the two `\matrix` blocks, the build commands at the end
- Output: `social-preview/social-preview-dark.png` and `social-preview-light.png`, 2560 × 1280 px (twice the 1280 × 640 px GitHub recommends), under the 1 MB GitHub accepts
- The image is uploaded by hand: on GitHub, **Settings > General > Social preview > Edit > Upload an image**

### Python scripts and uv

The scripts of `scripts/` form a [uv](https://docs.astral.sh/uv/) project. Four things describe it:

| File | Role | In git |
| --- | --- | :---: |
| `pyproject.toml` | the packages the scripts need, the `dev` tools (Ruff, ty, pytest, pre-commit, zizmor, shellcheck) and their settings | yes |
| `uv.lock` | the exact version of every package, written by uv: never edited by hand | yes |
| `.python-version` | the Python version of the environment (3.14) | yes |
| `.venv/` | the environment itself: Python and the installed packages | no |

Every command runs from the repository root. `uv run` first brings `.venv` in line with `uv.lock` (it creates it the first time), then runs the command in it: there is no environment to activate.

#### `make` commands that run uv

These commands of `make` are shortcuts for a uv command: day to day, `make` is enough. Only `make hooks` and `make lint` may modify a file, when a hook repairs one; `make update` writes `.pre-commit-config.yaml` and `uv.lock`.

| `make` command | What it runs |
| --- | --- |
| `make ats` | `uv run scripts/check_ats.py --pages 1 <the two PDFs>` |
| `make links` | `lychee --config .lychee.toml './**/*.md'`, then `uv run scripts/check_links.py <the two PDFs>` |
| `make match OFFER=offer.txt` | `uv run scripts/match_offer.py offer.txt --cv <the en .tex> --cv <the fr .tex>` |
| `make test` | `uv run ruff check scripts tests`, then `uv run ruff format --check scripts tests`, then `uv run ty check`, then `uv run pytest -q` |
| `make hooks` | `uv run pre-commit install`, then `uv run pre-commit run --all-files` |
| `make setup` | `uv sync --locked`, then `uv run pre-commit install --install-hooks --hook-type pre-commit --hook-type commit-msg` |
| `make lint` | `SKIP=pytest uv run pre-commit run --all-files --show-diff-on-failure`: every hook but the tests |
| `make commits` | `uv run python scripts/commit_msg.py --range origin/main..HEAD` (`RANGE=` another range) |
| `make coverage` | `uv run pytest --cov`: the tests, then the lines of `scripts/` they do not reach |
| `make changelog` | `uv run python scripts/changelog.py check` |
| `make notes VERSION=vX.Y.Z` | `uv run python scripts/changelog.py notes vX.Y.Z`: the notes the release will get |
| `make release-check VERSION=vX.Y.Z` | the checks of the Release workflow before a tag: `pyproject.toml` and `CHANGELOG.md` committed, the version of `pyproject.toml`, the notes, `HEAD` on `main` |
| `make update` | `uv run pre-commit autoupdate`, then `uv lock --upgrade`: what Dependabot proposes, at once |

The other commands of `make` (`make`, `try`, `build-check`, `preview`, `banner`, `social`, `watch`, `clean`) do not use uv: they call `latexmk` and Poppler.

#### uv commands without a `make` shortcut

These are run directly, when the case in the second column comes up. Those marked **writes** modify files of the repository.

| Command | When | What to expect |
| --- | --- | --- |
| `uv sync` | first use, or after a pull that changed `uv.lock`. Optional: `uv run` does the same | `Resolved … packages`, then the packages installed, or `Checked … packages` when nothing was missing |
| `uv run ruff check --fix scripts tests` | `make test` reports a lint problem | **writes**: `Fixed 1 error`, or `All checks passed!` |
| `uv run ruff format scripts tests` | `make test` reports a file to reformat | **writes**: `1 file reformatted, … files left unchanged` |
| `uv run ty check` | the types alone | `All checks passed!` |
| `uv run pytest` | the unit tests alone, with one line per test file | `… passed` with no `failed` |
| `uv run pytest --cov` | which lines of the scripts the tests run | `… passed`, and a table: one line per script, with its `Cover` percentage and the `Missing` lines |
| `uv run pytest -k offer` | only the tests whose name contains `offer`, while working on one script | `… passed, … deselected` |
| `uv run scripts/check_ats.py path/to/cv.pdf` | one script on one file | the report of that file |
| `uv run pre-commit run --all-files` | every hook on every file, as CI does | one line per hook: `Passed`, `Failed` or `Skipped`; **writes** when a hook repairs a file |
| `uv run pre-commit uninstall` | git should no longer run the hooks (`make setup` installs them again) | `pre-commit uninstalled` |
| `uv run python --version` | which Python the environment uses | `Python 3.14.x` |
| `uv tree --depth 1` | the packages of the project and their versions | a tree: `pypdf v…`, `ruff v… (group: dev)`... |
| `uv lock --check` | does `uv.lock` still match `pyproject.toml`? | `Resolved … packages` and no error |
| `uv lock --upgrade` | newer versions of every package (`uv lock --upgrade-package pypdf`: of one) | **writes** `uv.lock`: one `Updated <package> v… -> v…` line per package |
| `uv add <package>` | a script needs a new package (`uv add --dev <package>`: a development tool; `uv remove <package>`: the opposite) | **writes** `pyproject.toml` and `uv.lock` |
| `uv python pin 3.13` | another Python version (not 3.15 yet: `onnxruntime`, needed by PyMuPDF, has no wheel for it) | **writes** `.python-version` |
| `rm -rf .venv && uv sync` | the environment is broken (import errors that make no sense): see [Rebuilding the environment](#rebuilding-the-environment) | `.venv` is created again from `uv.lock` |

#### Options of the scripts

`make ats`, `make links` and `make match` call the scripts with their usual arguments. Called directly, each script takes a few options of its own (`--help` lists them):

```sh
uv run scripts/check_ats.py --pages 2 path/to/cv.pdf                    # a CV of two pages (same as: make ats PAGES=2)
uv run scripts/check_links.py --timeout 40 --retries 5 path/to/cv.pdf   # a slow network (default: 20 s, 3 extra tries)
uv run scripts/match_offer.py offer.txt --cv path/to/cv.tex --skills path/to/skills.txt   # another list of skills
uv run scripts/match_offer.py --help                                    # the options of one script
```

- `ruff check` only reports: `make test` and CI never modify a file. `ruff check --fix` repairs what is safe (the `ruff-check` hook runs it that way)
- The Ruff and ty rules of `pyproject.toml` are those of my uv template, the same in every Python project of mine and in my editor: they are not adapted here. An exception for one line is written on that line, with its reason above (`# noqa: BLE001` on the catch-all `except` of `check_ats.py`)
- pytest turns every warning into an error (`filterwarnings`). A warning that comes from a package, not from the scripts, gets its own `ignore` line there, as PyMuPDF has
- `scripts/cvtext.py` holds what the scripts share: how a text is cut into words, and how a line of the `.tex` source reads on the page (`A{}WS` is AWS, `\B{text}` is text). A new LaTeX command that prints a character belongs in its `SYMBOLS` table
- A new script goes in `scripts/`, its tests in `tests/test_<name>.py`; `print` is allowed in `scripts/` by the per-file rules of `pyproject.toml`
- Types are written out, in the scripts and in the tests. Every function has typed arguments and a typed return (Ruff requires it in `scripts/`: the `ANN` rules). A variable gets its type where it is first assigned (`urls: list[str] = []`), except where Python has no place for one (a loop variable, `a, b = ...`, `with ... as`) and where the right side already names the type (`report = Report(pdf)`). ty checks each of them in `make test`

### Pre-commit hooks

```sh
make setup                           # once per clone: the environment, then the hooks (files and commit message)
make hooks                           # install the hooks again, then run them on every file
uv run pre-commit run --all-files    # every hook on every file, as CI does
git commit --no-verify               # one commit without the hooks
uv run pre-commit uninstall          # git no longer runs them
```

[`.pre-commit-config.yaml`](.pre-commit-config.yaml) lists what git runs before each commit, on the files of the commit, and on the message of the commit:

| Hook | What it checks | Repairs the file |
| --- | --- | :---: |
| `check-yaml`, `check-toml`, `check-json` | the syntax of the workflows, the issue forms, `dependabot.yml`, `pyproject.toml`, `.lychee.toml` and the rulesets | no |
| `check-merge-conflict`, `check-case-conflict` | a `<<<<<<<` left in a file; two names that differ only by case (one file on macOS) | no |
| `check-added-large-files` | a file over 3 MB, every file and not only those the commit adds (the README previews weigh about 2.3 MB) | no |
| `detect-private-key` | a private key (SSH, TLS) | no |
| `end-of-file-fixer`, `mixed-line-ending`, `trailing-whitespace` | one newline at the end of a file, `LF` line endings only, no space at the end of a line (in Markdown, two spaces are a line break and stay); never in a `.tex` | yes |
| `markdownlint-cli2` | the Markdown files git tracks, against the rules of [`.markdownlint-cli2.yaml`](.markdownlint-cli2.yaml): headings, lists, code blocks, the HTML a README may use | no |
| `check-github-workflows`, `check-dependabot` | the workflows and `dependabot.yml` against the schemas of GitHub: a misspelled or misplaced key, which `check-yaml` accepts | no |
| `ruff-check`, `ruff-format` | lint and formatting of `scripts/` and `tests/`, with the Ruff of `uv.lock` | yes |
| `ty` | the types of `scripts/` and `tests/`, when the commit has a script, a test, `pyproject.toml` or `uv.lock` | no |
| `pytest` | the unit tests, when the commit has a script, a test, a file of `src/`, a workflow, a ruleset, `.pre-commit-config.yaml`, the `Makefile`, `pyproject.toml`, `uv.lock` or a Markdown file | no |
| `actionlint` | the workflows, when the commit has one: their syntax, their expressions (`${{ … }}`), the names of the jobs they wait for, and the shell of their `run` steps, read by shellcheck | no |
| `zizmor` | the security of the workflows, of `dependabot.yml` and of `.pre-commit-config.yaml`: an action called by tag, a token left in `.git/config`, permissions wider than needed, an expression injected into a script | no |
| `changelog` | [`CHANGELOG.md`](CHANGELOG.md) follows Keep a Changelog: `## [Unreleased]` first, then `## [vX.Y.Z] - YYYY-MM-DD` from the newest to the oldest, each with entries under Added, Changed, Deprecated, Removed, Fixed or Security ([`scripts/changelog.py`](scripts/changelog.py)) | no |
| `commit-msg` | the message of the commit, once it is written: `[emoji ]<type>[(scope)][!]: <subject>`, see [Commit messages](#-commit-messages) ([`scripts/commit_msg.py`](scripts/commit_msg.py)) | no |
| `private-files` | the private files of `.gitignore` (the photo, `src/other/`, `application/`...), even after `git add -f` | no |

- A hook that repairs a file stops the commit with `Failed` and `files were modified by this hook`: look at the change with `git diff`, `git add` the file and commit again
- No hook modifies a `.tex`: the CVs change by hand only, and their build stays a step of its own (`make`, then `make build-check`)
- The general hooks come from the [pre-commit-hooks](https://github.com/pre-commit/pre-commit-hooks) project, at the `rev` written in the file: Dependabot proposes a new `rev` twice a month. Ruff, ty and pytest run with `uv run`, so the hooks, `make test` and CI use the same versions
- [actionlint](https://github.com/rhysd/actionlint) has a `rev` of its own: pre-commit builds it with Go at its first run, and downloads Go when the machine has none. [zizmor](https://docs.zizmor.sh/) and shellcheck are packages of `uv.lock`. actionlint starts through `uv run`, so the same shellcheck reads the `run` steps here and in CI
- A finding of zizmor that is accepted keeps a comment on the line it points to, with the reason next to it: `# zizmor: ignore[<rule>]`. None is in place today
- In CI, zizmor receives the token of the run and asks GitHub two more things: whether an action has a known vulnerability, and whether each commit hash belongs to the repository of its action. Here, without a token, it skips both
- CI runs every hook but pytest on every file (`make lint`, the Lint job); the tests run in the Test job (`make coverage`)

### Editor settings

[`.editorconfig`](.editorconfig) tells the editor how each kind of file is written, so that a file is already right when it is saved and the hooks have nothing to repair:

| Files | Indentation |
| --- | --- |
| `Makefile` | a tab |
| `.py`, `.toml`, `.tex`, the rulesets (`.json`) | four spaces |
| `.yml`, `.md`, `build.sh` | two spaces |

- Every text file is UTF-8 with `LF` line endings, ends with one newline and has no space at the end of a line (in Markdown, two spaces are a line break and stay)
- The file is that of my template, the same in every project of mine. Its `cv-latex` section, below the general ones, holds what differs here: four spaces in a `.tex` and in the rulesets
- It sets what the Tab key inserts and what the editor does when it saves; it does not re-indent the lines that exist. Lines aligned by hand, such as the text of an `\item` under its first line, stay as they are
- GitHub, the JetBrains editors, Neovim, Vim and Xcode read it on their own; VS Code needs the [EditorConfig extension](https://marketplace.visualstudio.com/items?itemName=EditorConfig.EditorConfig)

---

## ✍️ Editing rules (ATS)

The reasons behind these rules, their sources and the steps for one application are in [docs/ATS.md](docs/ATS.md).

- Keep the CV on **one page**: check after every change with `make try` (or `pdfinfo <file>.pdf | grep Pages`)
- In running text, use `\B{...}` and `\I{...}` instead of `\textbf` / `\textit`: they insert real spaces, so PDF parsers do not glue words together
- Write `A{}WS`, `EL{}T`, `T{}raining`...: the empty group breaks kerning, otherwise some extractors read "A WS"
- Use `\nbrealspace` for a space that must not break (`A{}WS\nbrealspace S3`)
- Push a date or a place to the right with `\gapfill`, not `\hfill` (`\cvevent`, `\cvplace` and `\project` do it): it fills the gap with real spaces, otherwise some extractors put the date on a line of its own
- Keep `pdftitle` / `pdfsubject` in line with `\cvtitle`; `pdfkeywords`: 10 to 15 real keywords already present in the text
- Never hide text on the page (white, tiny, off-page): the text an ATS extracts shows it to the recruiter, and some parsers say that they detect it and drop the CV
- ⚠️ Comments (`%`) do not appear in the PDF but **are readable on GitHub**: keep private notes out of the published `.tex`

---

## 🔀 Issues and pull requests

Every change starts with an [issue](https://github.com/DmytroPalahin/cv-latex/issues) and reaches `main`
through a pull request, whoever makes it:

```bash
gh issue create                                  # 1. the issue: what is wrong, what is proposed
git switch -c fix/a-link                         # 2. a branch from an up-to-date main: <type>/<what>
git commit -m "🐛 fix(links): repair a link"     # 3. small commits, one topic each
git push -u origin fix/a-link                    # 4. the branch on GitHub
gh pr create                                     # 5. the pull request, from its template: CI starts
gh pr merge --merge --delete-branch              # 6. once CI is green: merge, delete the branch
git switch main && git pull                      # 7. main, with the merge
```

- **New issue** on GitHub (`gh issue create --web`) offers a form for each kind of change: the content of
  a CV, the tooling and the repository. The same page links the private report of a security problem, and
  LinkedIn for a role or a question
- An issue says what is wrong (**Problem**), what should change (**Proposal**) and what can be checked
  once it is done (**Done when**), one box per item; the boxes are ticked when the pull request is merged.
  The form for the content of a CV does not ask for **Done when**: the owner adds it
- Without write access, fork the repository first (`gh repo fork --clone`) and stop at step 5: the owner
  merges. A pull request that changes the content of the CV is out of scope: open an issue instead
- The pull request names the issue it closes (`Closes #123`) and fills in its
  [template](.github/PULL_REQUEST_TEMPLATE.md): **What changes**, **Checks**, **What no check covers**,
  **Documentation**
- Run `make check` before the push. The pull request adds a line to [CHANGELOG.md](CHANGELOG.md), under
  `## [Unreleased]`
- CI builds both CVs for every pull request: the PDFs and their previews are artifacts of the run, to read
  before the merge
- [`CODEOWNERS`](.github/CODEOWNERS) asks the owner to review every pull request

---

## 🤖 Automation

The checks of the repository run in three places, each one a safety net for the one before:

| When | What runs | Configured in |
| --- | --- | --- |
| Before each commit, on the files of the commit | the [pre-commit hooks](#pre-commit-hooks), once `make setup` has installed them | [`.pre-commit-config.yaml`](.pre-commit-config.yaml) |
| On every pull request, and on every push to `main` | **Lint**: every hook on every file (`make lint`), then the messages of the commits of the branch (`make commits`); **Test**: the unit tests and their coverage, in the summary of the run (`make coverage`); **Build EN** and **Build FR**: one page, extractable text, committed PDF up to date, six text extractors (`make ats`); **CI**: one result for the whole run, [required to merge](#-branch-and-tag-rules) | [`ci.yml`](.github/workflows/ci.yml) |
| On a version tag (`vX.Y.Z`) | **Checks**: `ci.yml` on the tagged commit; once it passed, **Publish the release**: `make release-check`, the notes of `CHANGELOG.md` (`make notes`), an attestation of the provenance of the PDFs and their previews, then the release | [`release.yml`](.github/workflows/release.yml) |
| On a pull request that changes a Markdown file or a PDF, and every Monday | every link of the Markdown files (lychee, settings in [`.lychee.toml`](.lychee.toml)), every web link of the CVs | [`links.yml`](.github/workflows/links.yml) |
| On the 1st and the 15th of the month | Dependabot: pull requests for the GitHub Actions, the Python packages and the hooks | [`dependabot.yml`](.github/dependabot.yml) |

- The local commands repeat CI: `make build-check` and `make ats` the build jobs, `make lint`, `make commits` and `make test` the other jobs (`make check` runs them all), `make links` the link check
- Every action of the workflows is pinned to a commit hash, with its version in a comment (`uses: actions/checkout@<hash> # v7.0.1`): a tag can be moved to other code, a commit cannot. `make test` checks it, and GitHub refuses a run that calls an action by tag ([Security settings](#-security-settings)). `make test` also checks that CI looks for the same ATS keywords as `make check`
- In CI, a committed PDF older than its `.tex` gives a warning; `make check` makes it an error, so that it is caught before the push
- A run that fails sends an email; the **Actions** tab of GitHub shows the failing step and its output
- The workflows are checked like the code: actionlint and zizmor are two of the [hooks](#pre-commit-hooks). A mistake in `release.yml`, which only runs on a tag, shows before the tag; `tests/test_workflows.py` also reads what a release may do: wait for the checks of CI, check the tag, never be cancelled once started
- `ci.yml` and `links.yml` can also be started by hand from the **Actions** tab; `release.yml` only runs on a version tag

---

## 🔒 Branch and tag rules

Two [rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) of GitHub protect the repository. The files of [`.github/rulesets/`](.github/rulesets) are the reference; GitHub holds a copy of each.

| Ruleset | Applies to | What it enforces |
| --- | --- | --- |
| [`main.json`](.github/rulesets/main.json) | `main` | a change arrives through a pull request whose **CI** check passed, on a branch up to date with `main`; its commits are [signed](#signed-commits); no force push, no deletion |
| [`release-tags.json`](.github/rulesets/release-tags.json) | the tags `v*` | a release tag is never moved or deleted |

A change therefore takes the same path, whoever makes it:

```sh
git switch -c docs/fix-a-link          # 1. a branch, named <type>/<what>
git add README.md
git commit -m "📝 docs(readme): fix a link"
git push -u origin docs/fix-a-link     # 2. the branch on GitHub
gh pr create --fill                    # 3. the pull request: CI starts
gh pr merge --merge --delete-branch    # 4. once CI is green: merge, delete the branch
git switch main && git pull            # 5. main, with the merge
```

- `git push` to `main` is refused, for the owner too: a commit made on `main` by mistake moves to a branch with `git switch -c <branch>`
- **CI** is the last job of [`ci.yml`](.github/workflows/ci.yml): it passes when every other job of the run passed, and it is the only required check. The other jobs can be renamed or split freely; `make test` checks that the ruleset and the workflow still name the same job, and that the workflow runs on every pull request
- **CI** must be reported by GitHub Actions (`integration_id` 15368, in the file, is its application): a status of the same name sent by another tool does not count
- The branch of a pull request must hold the last commit of `main`: **CI** has then checked exactly what the merge gives. When `main` moved in the meantime (another pull request was merged), `gh pr update-branch` or the button **Update branch** merges `main` into the branch, and CI runs again (about two minutes)
- No approving review is required: the repository has one maintainer, and GitHub does not let the author of a pull request approve it. The checks take the place of the review
- The owner can merge a pull request before its checks pass (bypass "for pull requests only"): for an emergency, not as a habit
- A merge commit keeps the commits of the branch, "Squash and merge" makes one of them. "Rebase and merge" is switched off: GitHub cannot sign the commits it rewrites
- GitHub deletes the branch of a merged pull request (setting **Automatically delete head branches**)
- A release tag that points to the wrong commit is not moved: the fix gets the next `PATCH` version

To change a rule: edit the file, merge it, then send it to GitHub with `make rulesets` (it updates each ruleset of `.github/rulesets/`, or creates it in a new repository). `make rulesets-check` compares the copy of GitHub with the files: one `✓` line per ruleset when they agree. Both need `gh` and `jq`; by hand:

```sh
gh api repos/DmytroPalahin/cv-latex/rulesets --jq '.[] | "\(.id) \(.name)"'                       # the id of each ruleset
gh api -X PUT repos/DmytroPalahin/cv-latex/rulesets/<id> --input .github/rulesets/main.json     # update one
gh api -X POST repos/DmytroPalahin/cv-latex/rulesets --input .github/rulesets/main.json         # create it (a new repository)
```

To check that GitHub still holds the rules of a file (`jq`: `brew install jq`):

```sh
# the copy of GitHub against the file: no output when they agree
gh api repos/DmytroPalahin/cv-latex/rulesets/<id> --jq '{name, target, enforcement, conditions, bypass_actors, rules}' | jq -S . | diff - <(jq -S . .github/rulesets/main.json)
```

- GitHub writes every option of a rule in its copy, the ones a file leaves out too, with their default value. The files therefore list them all: a line of the comparison is then a real difference
- The merge methods and the deletion of merged branches are settings of the repository, kept on GitHub only:

```sh
gh api repos/DmytroPalahin/cv-latex --jq '{allow_merge_commit, allow_squash_merge, allow_rebase_merge, delete_branch_on_merge}'   # read them
gh api -X PATCH repos/DmytroPalahin/cv-latex -F allow_rebase_merge=false -F delete_branch_on_merge=true                          # set them (a new repository)
```

### Signed commits

`main` only takes signed commits, which GitHub shows as **Verified**. Anyone can write a name and an email in a commit; a signature proves that the commit comes from the holder of a key.

```sh
gpg --list-secret-keys --keyid-format=long     # 1. the key: its id follows the "/" of the line "sec"
git config --global user.signingkey <key id>   # 2. git signs with this key
git config --global commit.gpgsign true        # 3. every commit is signed, without -S
gpg --armor --export <key id>                  # 4. the public key, to add on GitHub: Settings > SSH and GPG keys > New GPG key
git log --format='%h %G? %s' -5                # 5. check: G is a valid signature, N is none
```

- Steps 1 to 4 are done once per machine. Without a key yet, GitHub explains how to [create one](https://docs.github.com/en/authentication/managing-commit-signature-verification/generating-a-new-gpg-key); an SSH key can sign as well (`gpg.format ssh`)
- The email of the key, the `user.email` of git and a verified email of the GitHub account must be the same: otherwise GitHub shows **Unverified**, and the pull request cannot be merged
- GitHub signs the commits it makes itself: the merge commit of a pull request, a "Squash and merge", the commits of Dependabot. Step 5 shows `E` for them, since the key of GitHub is not on the machine; on GitHub they are **Verified**
- The release tags are not signed: their ruleset protects them

---

## 🔐 Security settings

Seven settings of GitHub complete the rulesets. GitHub keeps them, and `make github-settings` holds their values: this table says what each one does.

| Setting | What it does | Where, in **Settings** |
| --- | --- | --- |
| Secret scanning | GitHub reads the repository, its history included, and opens an alert for each token or key it recognises | **Advanced Security > Secret Protection** |
| Push protection | a `git push` that carries such a secret is refused; the message gives the commit, the file and the line | **Advanced Security > Secret Protection > Push protection** |
| Dependabot security updates | a pull request as soon as a dependency has a known vulnerability, without waiting for the 1st or the 15th | **Advanced Security > Dependabot security updates** |
| Private vulnerability reporting | the form [SECURITY.md](SECURITY.md) sends a reporter to: the report stays private until it is fixed | **Advanced Security > Private vulnerability reporting** |
| Require actions to be pinned to a full-length commit SHA | GitHub refuses a run whose workflow calls an action by tag or by branch | **Actions > General > Actions permissions** |
| Workflow permissions: Read repository contents and packages permissions | the token of a run can only read the repository, unless a job asks for more: `contents: write`, `id-token: write` and `attestations: write`, in the job that publishes a release only | **Actions > General > Workflow permissions** |
| Allow GitHub Actions to create and approve pull requests: off | no workflow can open a pull request or approve one | **Actions > General > Workflow permissions** |

- All seven are free for a public repository. The security updates need **Dependabot alerts**, on as well
- The `detect-private-key` hook only knows private keys; secret scanning and push protection know the tokens of many services (GitHub, cloud providers, package registries)
- A refused push never reached GitHub: remove the secret from the file, `git commit --amend --all` when it is in the last commit, then push again. A secret named by an alert is already public: revoke it at its service first, then remove it
- The pull request of a security update is checked by CI and merged like the scheduled ones ([Dependencies](#-dependencies))
- The rule on pinned actions repeats on GitHub what `make test` checks before the push ([Automation](#-automation))
- Dependabot alerts do not cover an action pinned by commit hash: in CI, zizmor asks GitHub for the known vulnerabilities of the pinned actions ([Pre-commit hooks](#pre-commit-hooks))
- Each workflow also starts without any permission (`permissions: {}`, at the top of the file), and each job asks for what it needs: the setting of GitHub is the safety net for a workflow that would not
- The repository stores no secret: the workflows only use the token of their run, which expires when the job ends
- A pull request from a fork gets a read-only token, whatever its workflow asks for. The first pull request of a new contributor waits for an approval before its workflow runs: the default of GitHub (**Actions > General**)

`make github-settings` applies them all, with the description, the topics and the merge methods of the repository; it can run again at any time. To read them, and to apply them one by one:

```sh
gh api repos/DmytroPalahin/cv-latex --jq .security_and_analysis      # secret scanning, push protection, security updates
gh api repos/DmytroPalahin/cv-latex/actions/permissions              # sha_pinning_required
gh api repos/DmytroPalahin/cv-latex/actions/permissions/workflow     # the token of the workflows, pull requests by GitHub Actions
gh api -X PUT repos/DmytroPalahin/cv-latex/vulnerability-alerts      # Dependabot alerts
gh api -X PUT repos/DmytroPalahin/cv-latex/automated-security-fixes  # Dependabot security updates
gh api -X PUT repos/DmytroPalahin/cv-latex/private-vulnerability-reporting  # the private form of SECURITY.md; without -X PUT, reads it
gh api -X PATCH repos/DmytroPalahin/cv-latex -f "security_and_analysis[secret_scanning][status]=enabled" -f "security_and_analysis[secret_scanning_push_protection][status]=enabled"
gh api -X PUT repos/DmytroPalahin/cv-latex/actions/permissions -F enabled=true -f allowed_actions=all -F sha_pinning_required=true
gh api -X PUT repos/DmytroPalahin/cv-latex/actions/permissions/workflow -f default_workflow_permissions=read -F can_approve_pull_request_reviews=false
```

---

## 📦 Dependencies

The repository depends on four kinds of things, each pinned and updated in its own place:

| Kind | What | Pinned in | Updated with |
| --- | --- | --- | --- |
| TeX | pdfLaTeX, `latexmk` and the packages of [Prerequisites](#prerequisites) | the TeX distribution of the machine; in CI, the TeX Live of [`latex-action`](https://github.com/xu-cheng/latex-action) | `sudo tlmgr update --self --all` (TeX Live, MacTeX) |
| Tools | Poppler (`pdfinfo`, `pdftotext`, `pdftoppm`) and uv; in CI, also the GitHub CLI (`gh`), which publishes the release | Homebrew on the machine; in CI, `apt`, `setup-uv` and, for `gh`, the image of the runner | `brew upgrade poppler uv`; GitHub updates the image of the runner |
| Python packages | the PDF extractors of the scripts, and the `dev` tools: Ruff, ty, pytest, pre-commit, zizmor, shellcheck | `pyproject.toml` (lowest versions) and `uv.lock` (exact versions) | `uv lock --upgrade`, or Dependabot |
| GitHub Actions and hooks | the actions of the workflows, the general pre-commit hooks, markdownlint, the schemas of the workflows and of `dependabot.yml`, actionlint | the workflows (a commit hash, with the version in a comment), the `rev` of `.pre-commit-config.yaml` | Dependabot; `uv run pre-commit autoupdate` for the hooks |

- Add or remove a Python package with `uv add <package>` or `uv remove <package>` (`--dev` for a development tool): uv writes `pyproject.toml` and `uv.lock`. Never edit `uv.lock` by hand
- Commit `pyproject.toml`, `uv.lock` and `.python-version` together: a change of one without the others gives a different environment on another machine
- CI sets `UV_LOCKED=1`: uv uses exactly the versions of `uv.lock`, and fails when the file no longer matches `pyproject.toml` (`uv lock --check` tells the same locally)
- A missing LaTeX package stops the build with ``! LaTeX Error: File `enumitem.sty' not found``: install it with `sudo tlmgr install enumitem`, or from the MiKTeX console
- Dependabot opens one pull request per group on the 1st and the 15th of the month, and at once when `dependabot.yml` itself changes on `main`. It proposes a version once it is 7 days old (`cooldown`; 3 days without the option): a compromised release is usually withdrawn sooner. A dependency with a known vulnerability does not wait, for these dates or for that week ([Security settings](#-security-settings)). Its commits follow the [convention](#-commit-messages): `👷 build(deps): bump …`. CI checks it like any other change, `check_ats.py` included: a new version of an extractor that reads the PDFs differently fails there. Merge it once its checks are green
- To update now, without waiting for Dependabot: `uv lock --upgrade`, then `make test && make ats`, then commit `uv.lock` (`👷 build(deps): upgrade the Python packages`)

---

## 💬 Commit messages

A commit subject is one emoji for the type of the change, then the type with its scope in brackets, then a short summary in English, in the imperative:

```text
🐛 fix(cv): drop AI Engineer from the PDF keywords
```

| Emoji | Type | Use it for | Example |
| :---: | --- | --- | --- |
| ✨ | `feat` | new content in a CV or its Reserve, a new command or check | `✨ feat(reserve): add the sessions-indicator project` |
| 🐛 | `fix` | a wrong fact or a misleading line in a CV, a bug in a script | `🐛 fix(cv): drop AI Engineer from the PDF keywords` |
| ⚡ | `perf` | faster or lighter, same result | `⚡ perf(ats): read each PDF once` |
| ♻️ | `refactor` | restructured code or files, same result | `♻️ refactor(cv): rename the base CVs without the -d suffix` |
| ✅ | `test` | tests only | `✅ test(docs): check the links of the Markdown files` |
| 📝 | `docs` | README, CONTRIBUTING, CHANGELOG, comments | `📝 docs(readme): add the README in French` |
| 🎨 | `style` | layout of a source, no change of content | `🎨 style(cv): align the comments of the Reserve` |
| 👷 | `build`, `ci` | rebuilt PDFs and previews, `Makefile`, dependencies, workflows | `👷 build(cv): rebuild the PDFs and the README previews` |
| 🔧 | `chore` | configuration and housekeeping | `🔧 chore(git): refine the .gitattributes rules` |
| 🚀 | `chore(release)` | a release commit | `🚀 chore(release): v3.0.1` |
| ⏪ | `revert` | a revert | `⏪ revert(cv): restore the former link of the publication` |

| Scope | What it covers |
| --- | --- |
| `cv`, `reserve` | the two `.tex` and their PDFs; the commented Reserve blocks of the `.tex` |
| `preview`, `banner`, `social-preview` | the README previews, the LinkedIn banner, the social preview |
| `ats`, `links`, `match`, `scripts`, `docs` | the scripts and their tests (`docs`: the test of the Markdown links) |
| `readme`, `contributing`, `changelog` | the Markdown files |
| `make`, `hooks`, `deps` | the `Makefile`, `.pre-commit-config.yaml`, `pyproject.toml` with `uv.lock` |
| `git`, `editorconfig` | `.gitignore` and `.gitattributes`; `.editorconfig` |
| `links`, `dependabot`, `rulesets`, `github` | `links.yml` (`ci.yml` and `release.yml` go without a scope: `👷 ci: …`), `dependabot.yml`, the rulesets; the issue forms, the template of a pull request and `CODEOWNERS` |

- One topic per commit: several small commits rather than one large one. A change of the CV text, then its own `👷 build(cv)` commit for the rebuilt PDFs and previews
- The same change in the English and the French CV goes in one commit
- One emoji per commit, the same emoji for the same type every time. A breaking change, such as a renamed file that links point to, adds 💥 after the emoji: `♻️💥 refactor(cv): …`
- Published history is never rewritten to change a message

---

## 📓 Changelog and releases

[CHANGELOG.md](CHANGELOG.md) lists what changes for a reader of the CV or a user of the template: the content of the CVs, the commands and checks, the layout of the repository. Its format is [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

- With each change, add a line under `## [Unreleased]`, in the group that fits: `Added`, `Changed`, `Fixed` (or `Removed`)
- Write the line for someone who did not follow the work: what changed and why, in a sentence. The commits keep the details

### Versions

`MAJOR` for a new template or repository structure, `MINOR` for new content or sections, `PATCH` for wording and small fixes:

| Version | Kind | Why |
| --- | --- | --- |
| `v3.0.0` | MAJOR | the base CVs are renamed: links to the former files stop working |
| `v2.4.0` | MINOR | new checks and commands: `make ats`, `make links`, `make match`, the social preview |
| `v2.3.0` | MINOR | the LinkedIn banner |
| `v3.0.1` | PATCH | wording fixes in the CVs, a bug of `make match` |

### Make a release

```sh
# 1. the CVs are built and pass every check
make && make preview && make check && make links
# 2. on a branch: in CHANGELOG.md, rename "## [Unreleased]" to "## [vX.Y.Z] - YYYY-MM-DD",
#    write a new "## [Unreleased]" above it, and X.Y.Z as the version of pyproject.toml (then uv lock)
git switch -c release/vX.Y.Z
make notes VERSION=vX.Y.Z              # the notes the release will get
git add CHANGELOG.md pyproject.toml uv.lock
git commit -m "🚀 chore(release): vX.Y.Z"
git push -u origin release/vX.Y.Z
# 3. the pull request; once CI is green, merge it
gh pr create --fill
gh pr merge --merge --delete-branch
# 4. tag the merge commit on main and push the tag
git switch main && git pull
make release-check VERSION=vX.Y.Z      # the version, the notes, HEAD on main
git tag vX.Y.Z
git push origin vX.Y.Z
# -> GitHub Actions builds the PDFs and publishes the release
```

- The notes of the release are the section of `CHANGELOG.md` whose heading matches the tag exactly (`## [v3.0.1] - 2026-12-02` for `v3.0.1`), each entry on one line (`make notes VERSION=v3.0.1` prints them). Without that section, or when `pyproject.toml` holds another version, or when the tag is not on `main`, `make release-check` stops the run and nothing is published
- The job that publishes runs no third-party action and installs nothing: beside the checkout, the download of the CVs built by the checks and the attestation of GitHub, it runs `make` with the Python of the runner and `gh release create`, the GitHub CLI.
- Each PDF and preview of a release carries an attestation of its provenance: `gh attestation verify cv-dmytro-palahin-en.pdf --repo DmytroPalahin/cv-latex` checks that a downloaded file was built by `release.yml` from the tagged commit.
- `gh release create` stops when the tag is not on GitHub or when a file is missing; it uploads the four files to a draft, then publishes it, so a failed upload leaves no release. A release that exists is not overwritten
- The release holds `cv-dmytro-palahin-en.pdf`, `cv-dmytro-palahin-fr.pdf` and their previews, under the same names from one release to the next: the "Latest release" links of the README always point to the newest one
- The download buttons of the README serve the PDFs from `main`: they are up to date as soon as a new PDF is merged, release or not
- A release tag cannot be moved or deleted afterwards ([ruleset](#-branch-and-tag-rules)): check `git log -1` before `git tag`
- A change that touches no CV (documentation, tooling) can wait in `[Unreleased]` for the next release

---

## 🩹 Troubleshooting

A check that fails prints a line that starts with `FAIL:` or `error:`, and `make` ends with a line such as `make: *** [build-check] Error 1`.

### The CV and its checks

| Symptom | Cause and fix |
| --- | --- |
| `FAIL: 2 pages, expected 1` | the CV no longer fits on one page: shorten a line or move one to the Reserve, then `make try` again |
| `FAIL: … does not match its source, run 'make'` | the PDF is older than its `.tex`: run `make`, then `make build-check` again |
| `error: src/en/….tex did not compile (full log: …)` | a LaTeX error: the lines above give the file, the line number and the message; `make try V=1` shows the whole output of `latexmk` |
| ``! LaTeX Error: File `enumitem.sty' not found`` | a LaTeX package is missing: `sudo tlmgr install enumitem` (TeX Live, MacTeX), or the MiKTeX console |
| `error: 'latexmk' not found` | TeX is not installed, or not yet in the `PATH`: after installing MacTeX, open a new terminal (MacTeX adds `/Library/TeX/texbin`) |
| `error: 'uv' not found` (or `'pdfinfo'`) | a tool is missing: step 1 of the [first run](#first-run-step-by-step) |
| `FAIL: HTTP 404: the page does not exist`, in `make links` | the link printed on that line is dead: correct the address in both `.tex`, then `make` |
| `warning: HTTP 403: not verified` (or `999`), in `make links` | the site refuses automated requests (LinkedIn, Udemy): not a failure. Open the link by hand from time to time |
| `warning:` lines in `make ats` | not a failure: a keyword of `pdfkeywords` that the page does not contain, or a date that an extractor puts on a line of its own (use `\gapfill` before it) |

### Python, the hooks and the editor

| Symptom | Cause and fix |
| --- | --- |
| Ruff lists a problem, in `make test` | `uv run ruff check --fix scripts tests` fixes what is safe, `uv run ruff format scripts tests` the formatting ([steps 13 and 14](#after-a-change-of-a-python-script-scripts-tests)) |
| `Failed` and `files were modified by this hook`, on `git commit` | a hook repaired the file: look at the change (`git diff`), `git add` the file and commit again |
| `actionlint … Failed`, on `git commit` | a mistake in a workflow: each message gives the file, the line and the column, and ends with its rule in brackets (`[expression]`, `[job-needs]`, `[shellcheck]`). A code such as `SC2086` is a rule of shellcheck: `https://www.shellcheck.net/wiki/SC2086` explains it |
| `zizmor … Failed`, on `git commit` | a security finding in a workflow, `dependabot.yml` or `.pre-commit-config.yaml`: the message gives the rule in brackets, the line, and a link to the page of the rule. Fix it, or accept it with `# zizmor: ignore[<rule>]` and the reason, on the line it points to |
| `private file, listed in .gitignore`, on `git commit` | a private file is in the commit: `git restore --staged <file>` |
| The Tab key inserts the wrong indentation (two spaces in a `.tex`, four in a workflow) | the editor does not read [`.editorconfig`](.editorconfig): in VS Code, install the EditorConfig extension ([editor settings](#editor-settings)) |
| The editor sorts the imports in another order than `make test` (`I001` comes back after each save) | the editor runs Ruff with its own settings instead of `pyproject.toml` (in VS Code: `"ruff.configurationPreference": "editorOnly"`). Give both the same `src` list, `["scripts", "src", "tests"]`. The terminal, the hooks and CI are the reference |
| `The lockfile at uv.lock needs to be updated`, in CI | `pyproject.toml` changed without `uv.lock`: run `uv lock` and commit both files |
| `ModuleNotFoundError`, or import errors that make no sense | the environment is out of date or damaged: `uv sync`; if that is not enough, [rebuild it](#rebuilding-the-environment) |
| `Failed to uninstall package … due to missing RECORD file` | files of `.venv` were changed by something other than uv, often the sync of a cloud folder: [rebuild the environment](#rebuilding-the-environment) |

### GitHub

| Symptom | Cause and fix |
| --- | --- |
| The link check no longer runs on Mondays | GitHub pauses a scheduled workflow after 60 days without activity in the repository: switch it on again in the **Actions** tab, or with `gh workflow enable links.yml` |
| `git push` is refused: `GH013: Repository rule violations found for refs/heads/main` | `main` only changes through a pull request ([Branch and tag rules](#-branch-and-tag-rules)). `git switch -c <branch>` takes the commits along; push that branch and open the pull request |
| `git push` is refused, and the message names a secret with its `commit` and its `path` | push protection found a token or a key in the commits ([Security settings](#-security-settings)); nothing reached GitHub. Remove it from the file, then `git commit --amend --all` when it is in the last commit, and push again |
| A pull request waits on `CI`: "Expected — Waiting for status to be reported" | no job named `CI` reported: `ci.yml` did not run on the pull request (a `paths` filter under `pull_request`), or the job was renamed. `uv run pytest -k rulesets` names the problem |
| `make test` fails: `… is pinned to 'v8', not to a commit hash` | an action was added or updated by tag: write its commit hash and keep the version in a comment. `gh api repos/<owner>/<action>/commits/<tag> --jq .sha` gives the hash. On GitHub, a run with such an action is refused ([Security settings](#-security-settings)) |
| A pull request cannot be merged: "This branch is out-of-date with the base branch" | `main` received a commit after the branch was created: `gh pr update-branch` (or the button **Update branch**), then wait for `CI` again. With several pull requests of Dependabot open, merge one, update the next, and so on |
| A pull request cannot be merged: "Commits must have verified signatures" | a commit of the branch is not signed, or GitHub does not know its key ([Signed commits](#signed-commits)): sign the commits again (`git rebase --exec 'git commit --amend --no-edit -S' main`, then `git push --force-with-lease`), or use "Squash and merge", which GitHub signs |
| The **Release** job failed: the tag is on GitHub, without a release | the tag is not moved, and a fix of the workflow does not reach it: the run of a tag reads the workflow of its commit. After a network error, **Re-run failed jobs** is enough. Otherwise publish by hand, from the files of the run (kept 30 days): `gh run download <run-id> --dir dist`, write the notes in `notes.md`, then `gh release create vX.Y.Z dist/*/*.pdf dist/*/*.png --title "CV vX.Y.Z" --notes-file notes.md --verify-tag` |
| A download button of the README gives a 404 | the PDF was renamed or moved: update the links of both READMEs; `make test` checks them |
| A shared link of the repository still shows the former preview | the site keeps its own copy for days: Telegram refreshes it through `@WebpageBot`, LinkedIn through its [Post Inspector](https://www.linkedin.com/post-inspector/) |

### Rebuilding the environment

`.venv/` holds nothing of yours: uv creates it again from `uv.lock`, with the same versions. From the repository root:

```sh
rm -rf .venv   # 1. delete the environment
uv sync        # 2. create it again from uv.lock
```

The hooks keep working: `make setup` installed them for `.venv/bin/python`, which `uv sync` puts back. If the editor loses the interpreter, select `.venv/bin/python` again.

In a folder synced by a cloud service (iCloud Drive, Dropbox, OneDrive), the thousands of files of `.venv` are synced too, and that can damage it. Keep the environment outside and leave a link named `.venv` in the repository; uv, the hooks and every `make` command follow the link:

```sh
rm -rf .venv                     # 1. delete the environment in the repository
uv venv ~/.venvs/cv-latex        # 2. create a new one outside the synced folder
ln -s ~/.venvs/cv-latex .venv    # 3. leave a link to it in the repository
uv sync                          # 4. install the packages into it
```

With iCloud Drive, a folder whose name ends in `.nosync` is not synced: `uv venv .venv.nosync`, then `ln -s .venv.nosync .venv`, keeps the environment in the repository folder (`.gitignore` already lists both names).
