<!-- One or two sentences: what changes for a reader of the CV or for a contributor, and why. -->

Closes #

## What changes

<!-- One line per topic, as the commits are split. -->

## Checks

- [ ] `make check` passes locally

For a change of a CV (`src/en/`, `src/fr/`):

- [ ] The PDFs and the README previews were built again (`make`, `make preview`), in their own `👷 build(cv)` commit
- [ ] The change is in both CVs (`cv-dmytro-palahin-en.tex`, `cv-dmytro-palahin-fr.tex`),
      or *Translation needed* is ticked below
- [ ] Translation needed: the owner should finish the other language

## What no check covers

<!-- A setting of GitHub, a workflow that only runs on a tag or on a schedule, the look of the PDF. "Nothing" is an answer. -->

## Documentation

- [ ] `CHANGELOG.md` has a line for the change, under `## [Unreleased]`

<!-- The other documents that follow the change: the READMEs, CONTRIBUTING.md, docs/ARCHITECTURE.md. "None" is an answer. -->
