# Security Policy

## Scope

This repository holds a CV, but some of it runs on other people's machines and pipelines:

- the **template** of the CV and its **tooling** (`scripts/`, `Makefile`, the hooks), which people fork
  for their own CV;
- the **GitHub Actions workflows**, which build and publish the PDFs;
- the **published PDFs**, which recruiters download.

A weakness in a workflow or a script, a published file that was not built from this repository, or a
setting that lets a secret or a private file be pushed are all worth reporting.

## Supported versions

Only the latest release and the `main` branch are maintained.

## Reporting a vulnerability

Please do **not** open a public issue. Use GitHub's private reporting instead:
[Report a vulnerability](https://github.com/DmytroPalahin/cv-latex/security/advisories/new).

You will get an answer within a week. Once the fix is released, you will be credited in the advisory and in
the changelog, unless you prefer otherwise.

## Verifying a release

The PDFs of a release and their previews are built by the *Release* workflow from the tagged commit, and
each one carries a signed build-provenance attestation. For a downloaded file:

```bash
gh attestation verify cv-dmytro-palahin-en.pdf --repo DmytroPalahin/cv-latex
```

## How the repository is protected

- `main` only changes through a pull request whose checks passed, with signed commits; a release tag is
  never moved or deleted. Nobody pushes to `main` directly; the owner alone can merge a pull request
  before its checks pass.
- Every GitHub Action is pinned to a commit hash, the token of a workflow run is read-only unless a job
  asks for more, and a release is published only after the checks passed on the tagged commit.
- Secret scanning and push protection are on, a hook refuses the private files listed in `.gitignore`
  before a commit, and Dependabot proposes the security updates.

[CONTRIBUTING.md](CONTRIBUTING.md#-branch-and-tag-rules) describes the rules and the
[settings](CONTRIBUTING.md#-security-settings).
