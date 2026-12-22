# Plan: getting real sources for the Stage 1 name index (issue 4)

Date: 2026-12-22. Status: running.

Problem: 614 names added in the third pass were written from general knowledge. A first check against 11 GitHub files found 76. The Toon Boom, School of Motion and RIOT glossaries could not be reached from the analysis session.

## Step 1: GitHub Actions download and match
`scripts/check_name_sources.py`, run by `.github/workflows/check-name-sources.yml` (push to `name-index-third-pass`, or manual). It downloads every listed page, saves the text in `research-materials/name-sources/`, matches all names in `NAME_INDEX_THIRD_PASS_ADDITIONS.md` against the full text, and writes `docs/NAME_INDEX_THIRD_PASS_SOURCE_CHECK_ACTIONS.md`. Any page that fails to download is listed as FAILED, never skipped silently.

## Step 4: stronger sources added to the same job
Avid master glossary (PDF), Adobe Premiere Elements glossary, the Tuts+ editing terms glossary, and Wikipedia pages on film editing, cinematography, montage, motion graphics, kinetic typography, colour grading and audio mixing. Still to add: Blackmagic DaVinci Resolve manual, the film-school PDFs already in `research-materials/`, and any further glossary the owner names.

## Rules
- A name found in a source gets the source listed. A name not found stays UNVERIFIED, not removed.
- One-word matches are weak and flagged as such.
- Nothing from the Love Me test video is added to the name list.
