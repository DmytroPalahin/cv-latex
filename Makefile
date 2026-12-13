# Developer commands: building and checking the CVs, the checks of CI, the settings of
# GitHub. Run `make help` to list them; `make` alone builds both CVs.
#
# make only wraps latexmk, Poppler and the Python scripts of scripts/, and runs the checks of
# .github/workflows/, so that a change is verified the same way locally and in CI.
# Works with the GNU Make 3.81 shipped with macOS.
#
#   make try L=fr                      one language instead of both
#   make try CVS=src/fr/other/x.tex    any other .tex of the repository

SHELL := /bin/bash

# Published CVs, by language. CVS is what build, try, check and watch work on.
L         ?= en fr
PUBLISHED  = $(foreach l,$(L),src/$(l)/cv-dmytro-palahin-$(l).tex)
CVS       ?= $(PUBLISHED)
# The PDFs next to these sources: what links and ats work on.
PDFS       = $(CVS:.tex=.pdf)

# Auxiliary files and test builds are kept outside the repository.
BUILD_DIR ?= /tmp/latex-build
TRY_DIR    = $(BUILD_DIR)/try

# Expected number of pages, and text that an ATS must find in the PDF.
PAGES     ?= 1
KEYWORDS  ?= "Dmytro Palahin" "Data Engineer" "Python" "SQL" "github.com/DmytroPalahin"

LATEXMK       ?= latexmk
LATEXMK_FLAGS ?= -pdf -interaction=nonstopmode -halt-on-error -file-line-error
V             ?=
PREVIEW_DIR   ?= resources/img
PREVIEW_DPI   ?= 600

# LinkedIn banner (linkedin-banner/) and social preview (social-preview/): themes to build.
THEME         ?= dark light

# Python scripts (scripts/): uv runs them in the environment of pyproject.toml, with the
# versions of uv.lock (created in .venv on the first run). OFFER is the job offer of `make match`.
UV            ?= uv
# the Python of the environment; the Release workflow gives the one of its runner
PYTHON        ?= $(UV) run python
OFFER         ?=
# commits: the revisions to read, by default the commits the branch adds to main
RANGE         ?= origin/main..HEAD
# coverage: more options for pytest-cov, as CI gives for the summary of a run
COVERAGE_ARGS ?=
# notes, release-check: the version, as its tag writes it (vX.Y.Z)
VERSION       ?=

# the repository on GitHub: github-settings, rulesets and rulesets-check talk to it
REPO          ?= DmytroPalahin/cv-latex
# the topics of the repository on GitHub, set by `make github-settings`
TOPICS        := ats-friendly awesome curriculum-vitae cv data-engineering github-action \
	github-actions latex latex-cv mlops pdf resume

ifneq ($(filter /%,$(BUILD_DIR)),$(BUILD_DIR))
$(error BUILD_DIR must be one absolute path without spaces, got '$(BUILD_DIR)')
endif

.DEFAULT_GOAL := all
.PHONY: all build en fr try build-check ats links match preview banner social help setup hooks lint \
	commits test coverage check changelog notes release-check update watch clean github-settings \
	rulesets rulesets-check

# Shell functions shared by the recipes. Every recipe below is one shell script
# that starts with $(SH); no comment may appear inside this block.
#   need TOOL HINT            stop with a clear message when TOOL is missing
#   compile TEX OUTDIR AUXDIR run latexmk from the directory of TEX; its output is
#                             kept in a file and shown only on error (V=1: always)
#   pages PDF                 number of pages
#   text PDF                  extracted text, whitespace squeezed (as in CI)
#   layout PDF                text as laid out on the page, one line per line
define SH
set -eu; \
need() { \
  command -v "$$1" >/dev/null 2>&1 || { echo "error: '$$1' not found: $$2" >&2; exit 1; }; \
}; \
compile() { \
  need "$(LATEXMK)" "install TeX Live or MacTeX"; \
  mkdir -p "$$3"; \
  log="$$3/$$(basename "$$1" .tex).log"; out="$$3/$$(basename "$$1" .tex).latexmk.txt"; \
  if [ -n "$(V)" ]; then out=/dev/stdout; fi; \
  if ! ( cd "$$(dirname "$$1")" && \
         $(LATEXMK) $(LATEXMK_FLAGS) -auxdir="$$3" -outdir="$$2" "$$(basename "$$1")" ) >"$$out" 2>&1; then \
    if [ -f "$$log" ] && grep -q -E '^[^ ]+\.tex:[0-9]+: |^! ' "$$log"; then \
      grep -E -A2 '^[^ ]+\.tex:[0-9]+: |^! ' "$$log" | head -n 20 >&2; \
    elif [ -f "$$out" ]; then \
      tail -n 15 "$$out" >&2; \
    fi; \
    echo "error: $$1 did not compile (full log: $$log)" >&2; \
    exit 1; \
  fi; \
}; \
pages() { pdfinfo "$$1" | awk '/^Pages:/ {print $$2}'; }; \
text() { pdftotext "$$1" - | tr -s '[:space:]' ' '; }; \
layout() { \
  pdftotext -layout "$$1" - | awk '{ if (gsub(/\f/, "")) print "-------- end of page --------"; print }'; \
}; \
poppler="install Poppler (brew install poppler)"; \
uv="install uv (brew install uv, or see https://docs.astral.sh/uv/)"
endef

all: build ## Build both CVs next to their sources (same as make build)

build: ## Build the PDFs next to their sources, the files that are committed (L=fr: one language)
	@$(SH); need pdfinfo "$$poppler"; bad=0; \
	for tex in $(CVS); do \
	  pdf="$${tex%.tex}.pdf"; \
	  echo "==> $$tex"; \
	  compile "$$tex" . "$(BUILD_DIR)"; \
	  n=$$(pages "$$pdf"); \
	  if [ "$$n" = "$(PAGES)" ]; then \
	    echo "    ok: $$pdf, $$n page(s)"; \
	  else \
	    echo "    FAIL: $$pdf has $$n pages, expected $(PAGES)" >&2; bad=1; \
	  fi; \
	done; \
	exit $$bad

en: ## Build the English CV only
	@$(MAKE) --no-print-directory build L=en

fr: ## Build the French CV only
	@$(MAKE) --no-print-directory build L=fr

# Nothing in the repository is modified.
try: ## Test build outside the repository: page count, and the lines of text that change
	@$(SH); need pdfinfo "$$poppler"; need pdftotext "$$poppler"; bad=0; \
	for tex in $(CVS); do \
	  name=$$(basename "$$tex" .tex); old="$${tex%.tex}.pdf"; new="$(TRY_DIR)/$$name.pdf"; \
	  echo "==> $$tex"; \
	  compile "$$tex" "$(TRY_DIR)" "$(TRY_DIR)"; \
	  n=$$(pages "$$new"); \
	  if [ "$$n" = "$(PAGES)" ]; then \
	    echo "    ok: $$n page(s)"; \
	  else \
	    echo "    FAIL: $$n pages, expected $(PAGES)" >&2; bad=1; \
	  fi; \
	  if [ -f "$$old" ]; then \
	    layout "$$old" >"$(TRY_DIR)/$$name.before.txt"; \
	    layout "$$new" >"$(TRY_DIR)/$$name.after.txt"; \
	    if diff -u -L "$$old" -L "this build" \
	         "$(TRY_DIR)/$$name.before.txt" "$(TRY_DIR)/$$name.after.txt"; then \
	      echo "    text: same as $$old"; \
	    else \
	      echo "    text: differs from $$old (see above)"; \
	    fi; \
	  else \
	    echo "    text: no $$old to compare with"; \
	  fi; \
	  echo "    pdf:  $$new"; \
	done; \
	exit $$bad

build-check: ## The checks of the Build job of CI on a fresh build: one page, ATS keywords, PDF up to date
	@$(SH); need pdfinfo "$$poppler"; need pdftotext "$$poppler"; bad=0; \
	for tex in $(CVS); do \
	  name=$$(basename "$$tex" .tex); old="$${tex%.tex}.pdf"; new="$(TRY_DIR)/$$name.pdf"; \
	  echo "==> $$tex"; \
	  compile "$$tex" "$(TRY_DIR)" "$(TRY_DIR)"; \
	  n=$$(pages "$$new"); \
	  if [ "$$n" = "$(PAGES)" ]; then \
	    echo "    ok: $$n page(s)"; \
	  else \
	    echo "    FAIL: $$n pages, expected $(PAGES)" >&2; bad=1; \
	  fi; \
	  pdftotext "$$new" "$(TRY_DIR)/$$name.txt"; \
	  for kw in $(KEYWORDS); do \
	    if grep -qF "$$kw" "$(TRY_DIR)/$$name.txt"; then \
	      echo "    ok: text contains '$$kw'"; \
	    else \
	      echo "    FAIL: '$$kw' not found in the text extracted from the PDF" >&2; bad=1; \
	    fi; \
	  done; \
	  if [ ! -f "$$old" ]; then \
	    echo "    FAIL: $$old is missing, run 'make'" >&2; bad=1; \
	  elif [ "$$(text "$$old")" = "$$(text "$$new")" ]; then \
	    echo "    ok: $$old matches its source"; \
	  else \
	    echo "    FAIL: $$old does not match its source, run 'make'" >&2; bad=1; \
	  fi; \
	done; \
	if [ "$$bad" = 0 ]; then echo "All checks passed"; fi; \
	exit $$bad

# What an ATS does first: read the text of the PDF. Six extractors read the PDFs next to
# the sources; their words are compared with each other and with the .tex source.
ats: ## Read the PDFs with six text extractors, as an ATS does, and compare their words
	@$(SH); need pdftotext "$$poppler"; need "$(UV)" "$$uv"; \
	$(UV) run --quiet scripts/check_ats.py --pages $(PAGES) $(PDFS)

# Both need the network; lychee reads .lychee.toml, as the Links workflow does.
links: ## Check the links of every Markdown file (lychee) and every web link of the PDFs
	@$(SH); need lychee "install lychee (brew install lychee, or see https://lychee.cli.rs/)"; \
	need pdfinfo "$$poppler"; need "$(UV)" "$$uv"; \
	lychee --config .lychee.toml --no-progress './**/*.md'; \
	$(UV) run --quiet scripts/check_links.py $(PDFS)

match: ## Compare a job offer with the CV: on the page, in the Reserve, missing (OFFER=offer.txt)
	@$(SH); need "$(UV)" "$$uv"; \
	if [ -z "$(OFFER)" ]; then \
	  echo "usage: make match OFFER=path/to/offer.txt   (try: OFFER=scripts/example-offer.txt)" >&2; \
	  exit 1; \
	fi; \
	$(UV) run --quiet scripts/match_offer.py "$(OFFER)" $(foreach tex,$(CVS),--cv $(tex))

preview: ## Regenerate the README previews in resources/img/, from the PDFs next to the sources
	@$(SH); need pdftoppm "$$poppler"; \
	mkdir -p "$(PREVIEW_DIR)"; \
	for tex in $(PUBLISHED); do \
	  name=$$(basename "$$tex" .tex); \
	  pdftoppm -png -r $(PREVIEW_DPI) -singlefile "$${tex%.tex}.pdf" "$(PREVIEW_DIR)/$$name"; \
	  echo "    $(PREVIEW_DIR)/$$name.png"; \
	done

banner: ## Build the LinkedIn banner: one PNG and one PDF per language (L) and theme (THEME)
	@BUILD_DIR="$(BUILD_DIR)/linkedin-banner" LATEXMK="$(LATEXMK)" \
	  sh linkedin-banner/build.sh "$(L)" "$(THEME)"

social: ## Build the social preview of the repository: one PNG per theme (THEME)
	@BUILD_DIR="$(BUILD_DIR)/social-preview" LATEXMK="$(LATEXMK)" \
	  sh social-preview/build.sh "$(THEME)"

# Settings in pyproject.toml. Nothing is modified: a problem is reported, as in CI.
test: ## Lint, format check, type check and unit tests of the Python scripts
	@$(SH); need "$(UV)" "$$uv"; \
	$(UV) run --quiet ruff check scripts tests; \
	$(UV) run --quiet ruff format --check scripts tests; \
	$(UV) run --quiet ty check; \
	$(UV) run --quiet pytest -q

setup: ## Install the Python environment and the Git hooks (files and commit message)
	@$(SH); need "$(UV)" "$$uv"; \
	$(UV) sync --locked; \
	$(UV) run --quiet pre-commit install --install-hooks --hook-type pre-commit --hook-type commit-msg

# Git hooks of .pre-commit-config.yaml: installed once per clone, then run on every file.
hooks: ## Install the Git hooks, then run them on every file of the repository
	@$(SH); need "$(UV)" "$$uv"; \
	$(UV) run --quiet pre-commit install; \
	$(UV) run --quiet pre-commit run --all-files

lint: ## Run every pre-commit hook on every file, except the tests (make test)
	SKIP=pytest $(UV) run pre-commit run --all-files --show-diff-on-failure

commits: ## Check the messages of the commits the branch adds to main, e.g. make commits RANGE=v3.3.0..HEAD
	$(PYTHON) scripts/commit_msg.py --range "$(RANGE)"

coverage: ## Run the unit tests and list the lines of scripts/ they do not reach
	$(UV) run pytest --cov $(COVERAGE_ARGS)

check: lint commits test build-check ats ## Everything CI checks: the hooks, the commit messages, the tests, a fresh build of the CVs and their text

changelog: ## Check the form of CHANGELOG.md (Keep a Changelog)
	$(PYTHON) scripts/changelog.py check

notes: ## Print the notes of a release from CHANGELOG.md, e.g. make notes VERSION=v3.3.0
	@test -n "$(VERSION)" || { echo "usage: make notes VERSION=vX.Y.Z" >&2; exit 2; }
	@$(PYTHON) scripts/changelog.py notes "$(VERSION)"

# The two files are read in the folder, and a tag names HEAD: they have to be committed as they
# stand, or the answer is about a commit nobody made.
release-check: ## Check that HEAD can be tagged, e.g. make release-check VERSION=v3.4.0
	@test -n "$(VERSION)" || { echo "usage: make release-check VERSION=vX.Y.Z" >&2; exit 2; }
	@git diff --quiet HEAD -- pyproject.toml CHANGELOG.md \
		|| { echo "✗ pyproject.toml or CHANGELOG.md has changes that are not committed: a tag names a commit" >&2; exit 1; }
	@test "v$$($(PYTHON) -c 'import tomllib; print(tomllib.load(open("pyproject.toml", "rb"))["project"]["version"])')" = "$(VERSION)" \
		|| { echo "✗ pyproject.toml is not at version $(VERSION)" >&2; exit 1; }
	@$(PYTHON) scripts/changelog.py notes "$(VERSION)" >/dev/null
	@git merge-base --is-ancestor HEAD origin/main \
		|| { echo "✗ HEAD is not a commit of origin/main: a release is tagged on main" >&2; exit 1; }
	@echo "✓ HEAD can be tagged $(VERSION): pyproject.toml, CHANGELOG.md and main agree"

update: ## Update the rev of the pre-commit hooks and the versions of uv.lock, as Dependabot does
	$(UV) run pre-commit autoupdate
	$(UV) lock --upgrade

watch: ## Test build of the first CV of the list on every save (stop with Ctrl-C)
	@$(SH); need "$(LATEXMK)" "install TeX Live or MacTeX"; \
	set -- $(CVS); tex="$$1"; \
	echo "==> watching $$tex, pdf: $(TRY_DIR)/$$(basename "$$tex" .tex).pdf"; \
	cd "$$(dirname "$$tex")" && \
	exec $(LATEXMK) $(LATEXMK_FLAGS) -pvc -auxdir="$(TRY_DIR)" -outdir="$(TRY_DIR)" "$$(basename "$$tex")"

clean: ## Delete the build files in BUILD_DIR and the caches of the Python tools
	@if [ "$(BUILD_DIR)" = / ]; then echo "error: refusing to delete /" >&2; exit 1; fi
	rm -rf "$(BUILD_DIR)" .pytest_cache .ruff_cache .coverage htmlcov

github-settings: ## Apply the settings kept on GitHub only: description, topics, merge methods, security (needs gh)
	@# what the repository is; the link is the English CV of main
	gh repo edit $(REPO) \
		--description "LaTeX CV (EN / FR) for Data Engineer & MLOps roles, built and checked by GitHub Actions" \
		--homepage "https://github.com/DmytroPalahin/cv-latex/raw/main/src/en/cv-dmytro-palahin-en.pdf" \
		--enable-wiki=false --enable-projects=false
	@# the topics are these ones and no other
	gh api --method PUT repos/$(REPO)/topics --silent \
		$(foreach topic,$(TOPICS),-f "names[]=$(topic)")
	@# a merge commit or a squash: GitHub cannot sign the commits of "Rebase and merge"
	gh api --method PATCH repos/$(REPO) --silent \
		-F allow_merge_commit=true -F allow_squash_merge=true -F allow_rebase_merge=false \
		-F delete_branch_on_merge=true
	@# secrets: an alert for each one in the history, and a push that carries one is refused
	gh api --method PATCH repos/$(REPO) --silent \
		-f "security_and_analysis[secret_scanning][status]=enabled" \
		-f "security_and_analysis[secret_scanning_push_protection][status]=enabled"
	@# Dependabot alerts, then its security updates, which need them
	gh api --method PUT repos/$(REPO)/vulnerability-alerts
	gh api --method PUT repos/$(REPO)/automated-security-fixes
	@# the form SECURITY.md sends a reporter to
	gh api --method PUT repos/$(REPO)/private-vulnerability-reporting
	@# a run that calls an action by tag is refused; the token of a run only reads
	gh api --method PUT repos/$(REPO)/actions/permissions \
		-F enabled=true -f allowed_actions=all -F sha_pinning_required=true
	gh api --method PUT repos/$(REPO)/actions/permissions/workflow \
		-f default_workflow_permissions=read -F can_approve_pull_request_reviews=false

rulesets: ## Send the rulesets of .github/rulesets to GitHub: update each one, or create it (needs gh and jq)
	@set -eu; \
	for file in .github/rulesets/*.json; do \
		name=$$(jq -r .name "$$file"); \
		id=$$(gh api repos/$(REPO)/rulesets --jq ".[] | select(.name == \"$$name\") | .id"); \
		if [ -n "$$id" ]; then \
			gh api --method PUT "repos/$(REPO)/rulesets/$$id" --input "$$file" --silent; \
			echo "updated: $$name ($$id)"; \
		else \
			gh api --method POST repos/$(REPO)/rulesets --input "$$file" --silent; \
			echo "created: $$name"; \
		fi; \
	done

rulesets-check: ## Compare the rulesets GitHub holds with the files of .github/rulesets (needs gh and jq)
	@set -eu; bad=0; \
	for file in .github/rulesets/*.json; do \
		name=$$(jq -r .name "$$file"); \
		id=$$(gh api repos/$(REPO)/rulesets --jq ".[] | select(.name == \"$$name\") | .id"); \
		if [ -z "$$id" ]; then echo "missing on GitHub: $$name ($$file)" >&2; bad=1; continue; fi; \
		if gh api "repos/$(REPO)/rulesets/$$id" \
				--jq '{name, target, enforcement, conditions, bypass_actors, rules}' | jq -S . | \
				diff - <(jq -S . "$$file"); then \
			echo "✓ $$name: GitHub holds the rules of $$file"; \
		else \
			echo "✗ $$name: GitHub (<) and $$file (>) differ" >&2; bad=1; \
		fi; \
	done; \
	exit $$bad

help: ## Show this help
	@printf "\033[1mcv-latex\033[0m: make <target>   (make alone builds both CVs)\n\n"
	@grep -E '^[a-zA-Z0-9_-]+:.*?## ' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}'
	@echo
	@echo "Options:  L=fr                one language instead of both"
	@echo "          CVS=path/to/cv.tex  another .tex (build, try, build-check, ats, links, match, watch)"
	@echo "          OFFER=offer.txt     the job offer of make match: text or PDF file, or - for stdin"
	@echo "          PAGES=2             expected number of pages"
	@echo "          PREVIEW_DPI=200     resolution of the previews (default 600)"
	@echo "          THEME=light         one theme of the banner and the social preview instead of both"
	@echo "          BUILD_DIR=/path     where auxiliary files and test builds go"
	@echo "          RANGE=v3.3.0..HEAD  the commits of make commits"
	@echo "          VERSION=v3.4.0      the version of make notes and make release-check"
	@echo "          V=1                 show the output of latexmk"
