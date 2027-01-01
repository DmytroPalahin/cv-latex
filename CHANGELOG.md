# Changelog

All notable changes to this project are documented in this file.  
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/): `[vMAJOR.MINOR.PATCH] - YYYY-MM-DD`

---

## [Unreleased]

---

## [v3.6.2] - 2027-01-01

### Added

- `docs/ATS.md`: what a person looks at, once the software has found the CV, with the studies it rests on, their weaknesses and what they do not settle; a step for one offer to read the page again for the spelling

### Changed

- Both CVs: the line under the title says what the three years of apprenticeship were about (the data, the code and the tools of a data team) instead of a list of qualities. Still one page

### Fixed

- French CV: the first interest is "Investissement"; "Invest" is not a French word

---

## [v3.6.1] - 2026-12-31

### Fixed

- Both CVs: the results of three missions are shorter. The S3 benchmark gives the gain of the fastest method against the slowest one (up to 3.5x faster transfers) instead of two times without the size of the file, and no longer names a slowest library: the methods differed, not only the libraries. The SAS inventory and the VS Code extensions keep their result in fewer words. Still one page

---

## [v3.6.0] - 2026-12-31

### Changed

- Both CVs: three missions show their result, not only their volume: the times of the S3 benchmark (5 min 36 s with the best method, 20+ min with the slowest), the SAS inventory as the basis of the migration plan, and what the remaining time shown by the VS Code extension avoids. Still one page

### Fixed

- Comments of both CVs: hidden text is described as in `docs/ATS.md` (the extracted text shows it to the recruiter, and some parsers say that they detect it), and the Reserve of the high school (2016 - 2021) no longer lists a course of 2022, which has its own block. The PDFs do not change

---

## [v3.5.1] - 2026-12-30

### Fixed

- Both CVs: the two Huawei certificates carry the name of their issuer, Huawei ICT Academy, as on the documents they link to: they certify a course, not the Huawei Certification exam
- `docs/ATS.md`: the steps for one offer build the PDF (`make`) before `make ats` reads it; without that step, `make ats` checked the former PDF
- READMEs: the words of the CVs (30+ Data Scientists and Data Analysts, Data Warehouse, Société Générale Insurance in English), and when `make ats` runs in CI
- CONTRIBUTING: matches the `Makefile`, the workflows and the hooks again: what `make clean` deletes, which workflows start by hand, their permissions, the seven security settings that `make github-settings` applies, lychee in the first run
- `academic-profil/academic-program-2021-2026.md`: the lines that were still in French, or half translated, are in English

---

## [v3.5.0] - 2026-12-30

### Added

- Reserve, both CVs: the skills and the project that adapted CVs often add. Three lines of keywords (Snowflake, Databricks, Microsoft Fabric, Dataiku and `GCP (BigQuery)` for the skills list only; the embeddings of PhishGuard; React, Next.js, Node.js and Tailwind CSS), and a ready block for Atlas, a two-person web project of 2024, tested on one page. `make match` now finds these skills in the Reserve. The text of the PDFs does not change
- `docs/ATS.md`: how an applicant tracking system reads, stores and sorts a CV, how five of them search, the rules for the file and for the words with the check behind each, the steps for one application, what does not help, the known limits, and the sources with their weaknesses
- `make match`: names the skills the page writes another way than the offer (`qualité des données`, `Data Quality`), since a keyword search for one does not find the other
- `make match`: recognises containerization, industrialization, model serving and Azure DevOps, and the spellings `infra as code` and `Torch`, met in 20 real offers
- `make ats`: warns when an extractor puts a date on a line of its own, away from the job, degree or project it dates
- Reserve, both CVs: the academic results of the official transcripts, hidden by default, with a note on when and how to show them and the facts by year. Ready lines replace the Coursework line of the preparatory program with the rankings (1st of 41, then 1st of 35); ready lines for the engineering cycle (best grades by type of offer, or the 3-year average) go with a new short 2-line Coursework in the English CV, as in the French one. Each tested on one page. The text of the PDFs does not change
- Reserve, both CVs: the high school (2016 - 2021) becomes an information-only block, like the SPD Ukraine one, with a note on why the CV does not show it and the details of that period: diploma, summer and winter schools, courses, and the projects of that time already in the Reserve. The PDFs do not change

### Changed

- Both CVs: the words of real offers for an exact keyword search: Machine Learning in full in the skills, GenAI (and IA générative in French), Data Warehouse instead of Data Warehousing, the level of the engineering degree (Bac+5) in the French CV; no line of a mission starts with the word Skills any more, which a parser can take for a section. Feature Engineering leaves the page and stays in the Reserve, whose LLM / GenAI variant follows the new wording

### Fixed

- `make ats`: a correct CV no longer fails when bold or italic text follows an apostrophe (`l'\B{IA}`): the page reads one word, and so does the check now. A missing space before `\B{...}` is still reported
- Both CVs: the gap before the dates and places on the right is filled with real spaces (`\gapfill`), so pdfminer.six and PyMuPDF read each date on the line of its entry instead of on a line of its own; the page looks the same
- CONTRIBUTING: the rule against hidden text says what really happens: the extracted text shows it to the recruiter, and some parsers say that they detect it
- CONTRIBUTING: the first run starts with `make setup`, the command to run once per clone, as in the README; `make hooks` follows it, to run every hook on every file, and its output lists the hook of the commit message too

---

## [v3.4.1] - 2026-12-14

### Changed

- Python 3.14 (`.python-version`): since October 2026, 3.13 gets security fixes only. 3.15 does not install yet, as `onnxruntime`, needed by PyMuPDF, has no wheel for it; `requires-python` stays `>=3.12`

### Fixed

- `make links` leaves out the private file of `academic-profil/`, as it leaves out the private folders: a local run no longer fails on links that CI never reads
- CONTRIBUTING: step 8 of the commands is `make build-check`, and the examples of output no longer quote a count of tests or a version of a package, which each new test or update made wrong
- README: the tree of the project lists `scripts/changelog.py`, `scripts/commit_msg.py` and the files of settings at the root

---

## [v3.4.0] - 2026-12-13

### Added

- Reserve, both CVs: the link to my X profile, commented in the contact line of the header. Active, the line is 41 pt too long: it wraps, and the Interests section moves to a second page. It fits in photo mode, or on one line without the city. The six text extractors read it as `x.com/dmitry_plhn`, and the page answers `make links`
- Reserve, both CVs: German at A2/B1, commented at the end of the language line of the header. Active, the line still fits (432 pt of the 549 available in the English CV, 420 pt in the French one), nothing moves on the page, and the six text extractors read it on the line of the languages
- Pre-commit hooks of my newest projects: `mixed-line-ending`, markdownlint (rules in `.markdownlint-cli2.yaml`), the workflows and `dependabot.yml` against the schemas of GitHub, the form of `CHANGELOG.md` and the message of each commit; `make hooks` installs the hook of the message too
- `scripts/changelog.py` (`check`, and `notes vX.Y.Z` for a release) and `scripts/commit_msg.py` (one message, or a range of commits), with their tests
- `make` targets of my newest projects: `setup`, `lint`, `commits`, `coverage`, `changelog`, `notes`, `release-check`, `update`, and `github-settings`, `rulesets`, `rulesets-check` for the settings kept on GitHub; `make help` lists every target with its line of help
- `tests/test_makefile.py`: every target has a line of help and is `.PHONY`, and a document or a workflow names only targets that exist
- `release.yml`: a version tag calls `ci.yml` on the tagged commit, checks the tag with `make release-check`, reads the notes with `make notes`, attests the provenance of the PDFs and their previews, then publishes the release
- `links.yml` also reads every link of the Markdown files with lychee (settings in `.lychee.toml`), on a pull request that changes one and every Monday; `.github/actionlint.yaml` for the call of `ci.yml`
- Issue forms for the content of a CV and for the tooling, with the links of a private security report and of LinkedIn; a template of a pull request (What changes, Checks, What no check covers, Documentation) and `CODEOWNERS`
- `SECURITY.md` (what to report, privately; how to verify a release), `CODE_OF_CONDUCT.md` and `docs/ARCHITECTURE.md` (how the CV is built and checked, and why), linked from the READMEs and CONTRIBUTING; a table at the top of CONTRIBUTING says where to read for each task
- `tests/test_docs.py` also reads `SECURITY.md`, `CODE_OF_CONDUCT.md`, `docs/` and the template of a pull request

### Changed

- Python 3.13 (`.python-version`), as in my newest projects; `requires-python` stays `>=3.12`
- `pyproject.toml`: the README, the license, the author and the links of the repository
- `.gitattributes`: the tests, the social preview and the LinkedIn banner are left out of the language bar of GitHub, and the development files (`.github/`, the hooks, the tests, the settings of markdownlint and lychee, the social preview) out of the source archives of a release
- `make check` runs everything CI checks: the hooks, the commit messages, the tests, then the checks of the CVs, which are now `make build-check`
- `pyproject.toml` holds the version of the release (3.4.0): `make release-check` compares it with the tag
- `latex.yml` becomes `ci.yml`, the workflow of my newest projects: Lint (every hook, then the messages of the commits of the branch), Test (the tests and their coverage in the summary of the run), Build EN and Build FR, and CI, still the only required check; it runs on every push to `main`, and its token reads only. The release moves to `release.yml`
- `tests/test_workflows.py` and `tests/test_rulesets.py` from DmytroPalahin: the permissions and time limits of every job, the release that waits for CI and is never cancelled, the tag rules that cover the tags of a release
- GitHub settings, applied with `make github-settings`: the Wiki and Projects tabs, both empty, are off; the rulesets were sent again with `make rulesets`, unchanged
- Dependencies, by Dependabot: `astral-sh/setup-uv` 10.4.2, pypdf 7.3.0, ty 1.2.0

### Fixed

- CONTRIBUTING: the link to the page of GitHub on rulesets, which moved
- CONTRIBUTING: the steps of a release write a new `## [Unreleased]` above the version, as the check of the changelog requires

---

## [v3.3.0] - 2026-12-08

### Added

- `.editorconfig`, the file of my template: the editor writes every text file in UTF-8 with `LF` line endings, one final newline and no space at the end of a line, and indents each file type as the project does (a tab in the `Makefile`, two spaces in YAML, Markdown and shell scripts, four in Python and TOML). Its `cv-latex` section holds what differs here: four spaces in the `.tex` sources and in the rulesets. VS Code reads it through the EditorConfig extension

### Changed

- Python tooling follows the new version of my uv template, its rules unchanged: 37 Ruff rule groups instead of 33 (`ISC`, `TRY`, `G`, and `ANN`: every function signature of a script is typed), and three ty rules that are off by default (a name assigned only in some branches, a bare `list` or `dict` in an annotation, a `# ty: ignore` without the name of its rule)
- Scripts: the calls to Poppler no longer carry `# noqa: S603` and `S607`, which the template now ignores in every project; `font_facts` of `check_ats.py` has a typed argument
- Scripts and tests: the type of each variable is written where it is first assigned, and every test function has a typed signature; before, only the signatures of the scripts and some of their variables were typed. What the scripts do does not change

---

## [v3.2.0] - 2026-12-06

### Added

- Rulesets, kept in `.github/rulesets/`: `main` only changes through a pull request whose `CI` check passed on a branch up to date with `main`, with signed commits, no force push and no deletion; a release tag `v*` can no longer be moved or deleted
- CI: a `CI` job gives one result for the whole run, the only check required to merge; the workflow now runs on every pull request, documentation included
- `tests/test_rulesets.py`: the required check is a job of the workflow, the workflow runs on every pull request, and the rules of `main` and of the tags are the expected ones
- `tests/test_workflows.py`: every action of the workflows is pinned to a commit hash, and CI looks for the same ATS keywords as `make check`
- Pre-commit: the `check-json` hook, for the rulesets
- GitHub settings: secret scanning, push protection, Dependabot security updates, and the rule that refuses a run whose actions are not pinned to a commit hash. `CONTRIBUTING.md` lists them in a new section, Security settings
- Pre-commit and CI: two hooks read the workflows. actionlint checks their syntax, their expressions and, with shellcheck, the shell of their steps; zizmor checks their security rules, with `dependabot.yml`. In CI, zizmor also asks GitHub for the known vulnerabilities of the pinned actions

### Changed

- Python tooling aligned with my uv template: its Ruff rules, unchanged (33 rule groups instead of 16, no `fix = true`), the same as in my editor; pytest 9 with its native `[tool.pytest]` table, strict mode and import mode `importlib`. Every warning is an error, except the one PyMuPDF emits while it is imported
- `make test`, the pre-commit hooks and CI also check the types, with ty (`uv run ty check`); `pytest-cov` is installed, for `uv run pytest --cov`
- Scripts: the calls to Poppler and the catch-all `except` of `check_ats.py` carry a `# noqa` on their line, in place of per-file exceptions in `pyproject.toml`
- A change now goes through a branch and a pull request, releases included: `CONTRIBUTING.md` gives the commands
- Workflows: every action is pinned to a commit hash, with its version in a comment, instead of a tag that can be moved; the checkout no longer leaves the token of the run in `.git/config`
- Dependabot writes its commits in the convention of the repository: `👷 build(deps): bump …`
- Dependabot proposes a version once it is 7 days old, instead of 3: a compromised release is usually withdrawn sooner
- Workflows: the `contents: write` permission of the Release job says what it is for
- Workflows: the Release job publishes with `gh release create`, the GitHub CLI of the runner, in place of the `softprops/action-gh-release` action: no third-party action runs in the only job that can write. A missing file now fails the release instead of a warning, and a release that exists is no longer overwritten
- Rulesets: `main.json` lists every option of its pull request rule, the two that GitHub adds by default included; `CONTRIBUTING.md` gives the command that compares the copy of GitHub with a file
- `CONTRIBUTING.md`: how commits are signed, the permissions of the workflow token among the security settings, and what a pull request from a fork gets

### Fixed

- CI: a step now fails when a command fails inside a pipe. Before, a failed `pdfinfo` gave an empty page count and the one-page check passed
- A release is published only when every check of the run passed, the Scripts job included

---

## [v3.1.0] - 2026-12-02

### Added

- `README.fr.md`: the README in French, for recruiters (overview, stack, downloads, ATS, certificates, banner); its technical part links to the English README. A link at the top of each README switches the language
- Pre-commit hooks (`.pre-commit-config.yaml`), installed once per clone with `make hooks`: YAML and TOML syntax, conflict markers, large files, private keys, end of file and trailing spaces (never in a `.tex`), Ruff and pytest at the versions of `uv.lock`, and a guard that keeps the private files of `.gitignore` out of a commit, even after `git add -f`. CI runs them on every file
- `tests/test_docs.py`: every relative link of the Markdown files opens a file of the repository, every link to a heading finds it, the download links name existing PDFs, and both READMEs link the same CVs, previews and certificates
- Dependabot: the `rev` of the pre-commit hooks, twice a month

### Changed

- `CONTRIBUTING.md`: a contents line and five new sections: Automation (what runs where), Dependencies, Commit messages (emoji, type and scope), Changelog and releases (instead of Release workflow) and Troubleshooting. Troubleshooting takes over the table of failing commands and adds the cases of LaTeX, the editor, GitHub and the Python environment, kept outside a synced folder. Issues about the template and its tools are welcome; `README.md` and `README.fr.md` say so too

---

## [v3.0.1] - 2026-12-02

### Added

- **Reserve** in the `.tex` sources: Go (Golang) in the Skills Reserve, as a DevOps item that fits on one line

### Changed

- PDF metadata: `AI Engineer` is no longer in `pdfkeywords`, since the page does not contain it (the warning of `make ats`)
- `resources/img/`: previews regenerated from the current PDFs

### Fixed

- **Projects**: Ant Colony Optimization: the optimum is found on 500/500 *small* instances, the ones exact Held-Karp can solve
- **Experience**: Ruff and BasedPyright replace Flake8 and Pyright, and the 10x speed-up is that of the pair; the line read as if BasedPyright were compared with Flake8
- `make match`: the unit of a French data size (`500 Go`, `5 Mo`) is no longer read as a skill. The French CV no longer seemed to show the Go language on its page, and an offer that mentions `500 Go` no longer asked for it

---

## [v3.0.0] - 2026-12-01

### Added

- **Reserve** block in the `.tex` sources: the [sessions-indicator](https://github.com/DmytroPalahin/sessions-indicator) project (TradingView overlay in Pine Script v6), with description variants, checked figures and interview notes; its keywords in the Skills Reserve
- `scripts/skills.txt`: Pine Script, TradingView and technical analysis, so that `make match` finds them in a job offer

### Changed

- The base CVs are renamed without the `-d` suffix: `src/en/cv-dmytro-palahin-en.tex` and `src/fr/cv-dmytro-palahin-fr.tex`, with their PDFs. Each application gets its own copy adapted to the offer, so the base CV needs no variant letter. The README previews (`resources/img/cv-dmytro-palahin-en.png`, `-fr.png`), the `Makefile`, `latex.yml`, the files of the release, the usage lines of the scripts, `README.md`, `CONTRIBUTING.md` and `.gitignore` follow
- Links to the former files on `main` (`…/raw/main/src/en/cv-dmytro-palahin-en-d.pdf`) no longer work; the files of the earlier releases keep their names

---

## [v2.4.0] - 2026-11-28

### Added

- `scripts/check_ats.py` and `make ats`: each PDF is read with six text extractors (Poppler, pypdf, pdfminer.six, pdfplumber, PyMuPDF, PDFium); their words are compared with each other and with the `.tex` source, and the page count, the fonts, the metadata and the order of the sections are checked
- `scripts/check_links.py` and `make links`: every web link of the PDFs is requested; a page that no longer exists fails the check
- `scripts/match_offer.py` and `make match OFFER=offer.txt`: skills of a job offer that are on the page of the CV, in its Reserve or missing, from the list in `scripts/skills.txt`
- `social-preview/` and `make social`: social preview of the repository (2560 × 1280 px, dark and light), in the style of the LinkedIn banner
- `pyproject.toml`, `uv.lock`, `.python-version`, `tests/` and `make test`: the scripts are a uv project with pinned package and Python versions; lint and formatting (Ruff) and unit tests (pytest)
- `links.yml`: the links of the CVs are checked every Monday and whenever a PDF changes
- `.github/dependabot.yml`: updates of the GitHub Actions and of the Python packages, twice a month (on the 1st and the 15th)
- **Certifications**: SAS training (SAS macro language) at Société Générale Insurance, with a link to its certificate of attendance, `resources/docs/sas_macro_language_training.pdf` (SAS Institute, 2023), also listed in `README.md`

### Changed

- Layout: smaller gaps in the header (2 pt instead of 4 pt under the title, 1 pt instead of 3 pt above the languages), to keep the CV on one page with the new line
- `latex.yml`: the build also runs `check_ats.py` on each compiled PDF; a new job lints and tests the scripts; the workflow also starts when the scripts, their tests, `pyproject.toml`, `uv.lock` or the `Makefile` change
- `README.md`: section on the Python checks and tools, social preview, build commands, CI table, project structure
- `CONTRIBUTING.md`: how to run the checks, match a job offer, build the social preview and test the scripts; the uv commands of the project; `make clean`, the options `PAGES`, `BUILD_DIR` and `V`, and the options of the scripts; a first run step by step, with what each command prints; which `make` commands run uv, and which uv commands are run directly
- `.gitignore`: the social preview built from the editor stays local; `.python-version` is tracked

### Fixed

- **Certifications**: the two links to the Huawei certificates pointed to the former name and folder of the repository and returned a 404; they now open the PDFs in `resources/docs/`

---

## [v2.3.1] - 2026-11-25

### Changed

- LinkedIn banner: English with the dark theme is the default variant
- LinkedIn banner: the roles read `Data Engineer · AI Engineer · Analytics`; the skills are Python, SQL, AWS S3, Azure, Airflow, dbt, Git, Docker, Kubernetes, MLOps, LLMs, RAG and AI Agents
- LinkedIn banner: the email address is shown under the skills (`EMAIL=0` builds the banner without it); the line about the school and the apprenticeship is left out
- Build commands in the comments of the `.tex` sources, in `README.md` and in `CONTRIBUTING.md` run from the repository root (`latexmk -cd`); the banner source lists its commands at the end
- `README.md`: dark banner preview first
- `.gitignore`: the banner built from the editor and the banner previews with guides stay local

---

## [v2.3.0] - 2026-11-25

### Added

- `linkedin-banner/`: LinkedIn profile banner built with pdfLaTeX + TikZ from one source, in French and English, with a light and a dark theme, as PNG (3168 × 792 px) and vector PDF
- `Makefile`: `make banner` builds the banner (`L=fr`, `THEME=dark` for one variant)

### Changed

- `README.md`: banner section, `make banner` in the build section, project structure
- `CONTRIBUTING.md`: how to build and edit the banner
- `.gitignore`: the previous banner stays local

---

## [v2.2.0] - 2026-11-25

### Added

- **Projects**: **FX Rates ELT Pipeline (ECB, NBU)**, first in the list: an Apache Airflow 3 pipeline with an S3 raw layer, a Postgres warehouse, idempotent backfills, data-aware scheduling and data quality checks ([fx-rates-airflow](https://github.com/DmytroPalahin/fx-rates-airflow))
- **Reserve** blocks in the `.tex` sources: description variants, checked figures and interview notes for the FX pipeline and for PhishGuard
- **Reserve** blocks in the `.tex` sources: Skills lines for LLM / GenAI, analytics and test automation roles, with OpenAI API, LLM-as-a-Judge, prompt injection, jailbreaks, Claude Code, Cursor, A/B testing and Selenium

### Changed

- **Projects**: the phishing project becomes **PhishGuard: Explainable Phishing Email Detection**, in line with its rewrite: TF-IDF + LightGBM ensemble on 75.8k deduplicated emails, served with FastAPI, Docker and Kubernetes; new repository link
- **Projects**: Anomaly Detection moves to the Reserve to keep the CV on one page
- Layout: bottom margin reduced from 0.5 cm to 0.25 cm
- `README.md`: tech stack extended with the skills of the new Reserve block
- `resources/img/`: previews regenerated from the current PDFs

---

## [v2.1.0] - 2026-11-16

### Added

- `Makefile`: local shortcuts around `latexmk`. `make` builds both CVs, `make try` runs a test build outside the repository (page count and changed lines), `make check` repeats the CI checks (one page, extractable text, PDF up to date), plus `make preview`, `make watch` and `make clean`
- **Reserve** blocks in the `.tex` sources: Cellula (Java cellular automaton engine) and Battleship (C11, GTK 3) projects, Agile (Scrum), IoT coursework, title and description variants for the ACO-TSP project
- `academic-profil/`: NoSQL databases (Cassandra, MongoDB, Redis, Elasticsearch, CouchDB) and Internet of Things (IoT)
- `.gitattributes`: LF line endings, LaTeX-aware diff, PDF and PNG files marked as binary

### Changed

- **Projects**: the Traveling Salesman project becomes **Ant Colony Optimization for the Traveling Salesman Problem** (C11 library checked against exact Held-Karp, 117 tests, fuzzing, CI), links to the rewritten [aco-tsp](https://github.com/DmytroPalahin/aco-tsp) repository and moves up to second place
- **Coursework**: NoSQL databases named (MongoDB, Cassandra, Redis, Elasticsearch), shorter wording to stay on one page
- **Skills**: Azure and Azure OpenAI added to Cloud & Data; `Git/GitLab` becomes `Git (GitHub)`
- Phishing project: `76,677 emails` written as `76.7k emails`
- `README.md`: `make` commands in the build section, tech stack in line with the CV
- `CONTRIBUTING.md`: `make` commands for building, trying and checking a change, previews at 600 dpi
- `resources/img/`: previews regenerated from the current PDFs
- `latex.yml`: neutral heading in the release notes

---

## [v2.0.0] - 2026-11-12

### Added

- New **ATS-friendly template** for `en-d` and `fr-d`: single column, Latin Modern, no icons or tables, ToUnicode map, no ligatures or hyphenation, real space glyphs around bold / italic text (`\B`, `\I`)
- PDF metadata in the `.tex` sources: `pdftitle`, `pdfsubject`, `pdfkeywords`, `pdflang`
- Commented **Reserve** blocks in the `.tex` sources: missions, skills, courses and projects to re-enable depending on the job offer
- `README.md`: centered header, badges, download buttons, side-by-side EN / FR previews, highlights, tech stack, ATS notes, certificates
- `README.md`: download buttons serve the latest PDFs from `main`

### Changed

- The repository now publishes **only the base Data Engineer CV** (`en-d`, `fr-d`); the other variants are kept locally through `.gitignore`
- `academic/` renamed to `academic-profil/`
- `resources/img/`: previews regenerated for `en-d` and `fr-d`
- `CONTRIBUTING.md`: naming conventions, build and preview commands, editing rules for the new template
- `latex.yml`: builds only `en-d` and `fr-d`, and runs only when the CV sources or the workflow change (plus manual runs)
- `latex.yml`: checks that each CV fits on one page and that its text is extractable (ATS); warns when the committed PDF is out of date
- `latex.yml`: PNG previews in the artifacts and the release; release notes taken from `CHANGELOG.md`
- `latex.yml`: read-only permissions by default (`contents: write` only for the release job), job timeouts, no shell escape
- `latex.yml`: actions updated to their Node 24 majors: `checkout@v7`, `upload-artifact@v7`, `download-artifact@v8`, `latex-action@v4`, `action-gh-release@v3`

### Removed

- Other CV variants and their previews (kept locally)
- Personal photo `resources/img/photo.png` (no longer tracked)

---

## [v1.3.2] - 2026-08-27

### Added

- New CV variants (EN / FR)

---

## [v1.3.1] - 2026-08-24

### Fixed

- CI: set `working_directory` for `latex-action` to resolve relative image paths

---

## [v1.3.0] - 2026-08-24

### Added

- CI/CD: parallel matrix build for all 6 CV variants via GitHub Actions
- CI/CD: automatic GitHub Release creation on `git tag v*.*.*`
- CI/CD: `concurrency` group to cancel stale runs on new push
- `README.md`: download table, project structure, CI/CD usage docs, preview table for all variants

### Changed

- `latex.yml`: replaced single-file compile with `matrix` strategy (6 variants, `fail-fast: false`)
- `latex.yml`: artifacts now have 30-day retention
- `.gitignore`: removed `.github/` exclusion so workflows are tracked in git
- `.gitignore`: cleaned and scoped to LaTeX-relevant ignores only

---

## [v1.2.0] - 2026-03-11

### Added

- Initial CI/CD workflow (`latex.yml`) - basic compile + artifact upload
- Additional English CV variant

---

## [v1.0.0] - 2024-10-26

### Added

- Initial LaTeX CV - French and English versions
- `src/en/` and `src/fr/` directory structure
- `resources/img/` preview images
- MIT License
