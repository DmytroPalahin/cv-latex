# 🧱 Architecture

How the CV is built and checked, and why it is built this way. [CONTRIBUTING.md](../CONTRIBUTING.md) is the
manual: the commands, the rules of the repository, the settings of GitHub.

## 🎯 Goals and non-goals

### Goals

- **One page, read by a person and by a machine.** A recruiter reads the PDF; an applicant tracking
  system (ATS) reads the text it extracts from it. Both must find the same words in the same order.
- **Two languages, one layout.** The English and the French CV share the template and the sections; a
  change of one is made in the other in the same commit.
- **A CV that can be fitted to an offer.** Lines ready for another job offer wait in the Reserve, as
  comments of the `.tex`, next to the place they would take on the page.
- **Proof of what is published.** A downloaded PDF can be traced to the commit that built it.
- **The same standard as a product repository.** Typed and tested scripts, pinned dependencies, a
  protected `main`, checks before a commit and before a merge.

### Non-goals

- **No generator.** The `.tex` is the source: no data file or script writes it. A CV is one page, and
  its wording is decided line by line.
- **No contributions to the content.** The CV is mine; the template, the scripts and the checks are
  open, and a fork reuses them.
- **No photo, no graphics on the page.** A picture or a column breaks the reading order of an ATS.

## 📁 Repository layout

```text
src/en/ src/fr/         the published CVs: the .tex and its PDF, committed
resources/img/          the previews of the README, rendered from the PDFs
resources/docs/         the certificates linked from the README
scripts/
  cvtext.py             the words of a text, and a .tex as the text printed on the page
  check_ats.py          six PDF text extractors read each CV and are compared
  check_links.py        every web link of the PDFs still opens
  match_offer.py        a job offer against the page, the Reserve, and what is missing
  skills.txt            the skills match_offer.py recognises
  changelog.py          the sections of CHANGELOG.md, and the notes of a release
  commit_msg.py         the check of a commit message
tests/                  one file per script, and the files that no script owns: workflows, rulesets,
                        Makefile, links of the Markdown files
linkedin-banner/        the TikZ source of the LinkedIn banner, and its PNG and PDF, by language and theme
social-preview/         the TikZ source of the social preview, and its PNG, by theme
academic-profil/        the academic programme 2021-2026, in English and French
docs/ARCHITECTURE.md    this file
docs/ATS.md             how an ATS reads a CV, with the sources, and what to do for each application
CHANGELOG.md            what changed, by version
.github/                workflows, Dependabot, rulesets, issue forms, template of a pull request
```

## 🔄 Build pipeline

```text
src/<lang>/cv-dmytro-palahin-<lang>.tex
  │ latexmk (pdfLaTeX)                    make, make try
  ▼
src/<lang>/cv-dmytro-palahin-<lang>.pdf ──► one page, keywords, same text as the committed PDF   make build-check
  │                                     ──► six extractors, fonts, metadata, words of the source   make ats
  │                                     ──► every web link opens                                    make links
  │ pdftoppm                              make preview
  ▼
resources/img/cv-dmytro-palahin-<lang>.png    the previews of the README
```

- `make try` builds into a folder outside the repository: a change is read before it replaces the
  committed PDF. `make` writes the PDFs of `src/`.
- The PDFs are committed. The README links the PDF of `main`, and a release keeps a copy of each
  version: a recruiter always gets a file, without building anything.
- The LinkedIn banner and the social preview are TikZ sources of their own, built by their
  `build.sh` (`make banner`, `make social`).

## 🔎 What an ATS reads

The template is written for text extraction, and `scripts/check_ats.py` checks the result:

- one column, no table and no icon: the order of the text is the order of reading;
- a ToUnicode map, no ligature and no hyphenation: no word is split or changed;
- real spaces around bold and italic text (`\B{...}`, `\I{...}`): no word is glued to its neighbour;
- real spaces in the gap before a date on the right (`\gapfill`): the date stays on the line of its job;
- the title, author, subject, keywords and language in the metadata of the PDF.

Six extractors (Poppler, pypdf, pdfminer.six, pdfplumber, PyMuPDF, PDFium) must read the same words;
each word must be a word of the `.tex`, and the sections must come in the order of the source. An ATS
uses one of these libraries, or one like them: a word that one of them misreads is a word some
recruiter does not find. [ATS.md](ATS.md) says what happens after the extraction, and on which sources these
rules rest.

## 🌍 Languages

| Language | CV | README |
| --- | --- | --- |
| English | `src/en/cv-dmytro-palahin-en.tex` | `README.md` |
| Français | `src/fr/cv-dmytro-palahin-fr.tex` | `README.fr.md` |

Both READMEs link the same files, and each one links the other (`tests/test_docs.py`).

## 🚦 Quality gates

| Gate | What it stops |
| --- | --- |
| `make build-check` | a CV of more than one page, a missing keyword, a committed PDF that the `.tex` no longer builds |
| `make ats` | a word that an extractor misreads, glues or splits; a font without its Unicode map; missing metadata |
| `scripts/changelog.py check`, a hook | a heading of `CHANGELOG.md` that a release could not read, a version out of its order |
| Ruff, ty | style, likely bugs, types; the rules are in `pyproject.toml` |
| pytest | the scripts; the links between the documents; the workflows, the rulesets, the hooks and the `Makefile`, read as files |
| markdownlint, check-jsonschema, actionlint, zizmor | the Markdown, the workflows, `dependabot.yml` and their security |
| `private-files` | a file listed in `.gitignore` as private, added by force |
| commit-msg, `make commits` | a commit message that does not follow the convention |

The tests read what no run checks: that every action is pinned to a commit, that the check the ruleset
of `main` requires is a job of the workflow, that a tag `v*` cannot be moved, that the tests start
before a commit that changes a file they read.

## 🚀 CI/CD

| Workflow | Runs | Jobs |
| --- | --- | --- |
| [`ci.yml`](../.github/workflows/ci.yml) | on every pull request and on `main`; called by `release.yml` | **Lint** (the hooks, the commit messages), **Test** (pytest with coverage), **Build EN** and **Build FR** (the CV compiled by TeX Live, its checks, the PDF and its preview as an artifact), **CI** (one result for the run) |
| [`release.yml`](../.github/workflows/release.yml) | on a version tag `vX.Y.Z` | **Checks** (the jobs of `ci.yml`, on the tagged commit), then **Publish the release** (the tag checked, the notes of the version, the PDFs and their previews attested and published with `gh`) |
| [`links.yml`](../.github/workflows/links.yml) | on a pull request that changes a Markdown file or a PDF, and every Monday | lychee on every link of the Markdown files, `check_links.py` on every web link of the PDFs |

Merging into `main` publishes the CV: the README links the committed PDFs. A tag `vX.Y.Z` on `main` then
names that state: `release.yml` runs the checks on the tagged commit and, once they all passed, publishes a
release with the section of `CHANGELOG.md` as its notes; see
[Changelog and releases](../CONTRIBUTING.md#-changelog-and-releases). The ruleset of `main` requires the
**CI** job, signed commits and a pull request, and a second ruleset keeps a tag `v*` on its commit; see
[Branch and tag rules](../CONTRIBUTING.md#-branch-and-tag-rules).

## 🧭 Design decisions

- **LaTeX, not a word processor.** The source is text: a change is a diff, a review reads it, and the
  same source builds the same PDF on my machine and in CI.
- **The Reserve in comments.** Lines for another offer stay in the `.tex`, where they would go, and never
  reach the PDF. `make match` reads them to say which skills of an offer are one uncommented line away.
  The comments are public on GitHub: nothing private is written in them.
- **Committed PDFs.** A CI build could replace them, but the link of the README would then depend on a
  workflow. `make build-check` and the Build jobs say when a committed PDF is behind its source.
- **Six extractors instead of one.** A single extractor can be lenient where an ATS is not; words that
  six libraries agree on are words the CV really holds.
- **Standard library for the release.** The job that can write reads the notes and checks the tag with
  the Python of the runner, and publishes with `gh`: the only token that can write runs no code from
  elsewhere.
- **Attested files.** A CV is sent to people who cannot read the repository: `gh attestation verify`
  tells them the PDF was built from a commit of this repository by its workflow.
