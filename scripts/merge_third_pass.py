#!/usr/bin/env python3
"""Add the 614 third-pass names into the Stage 1 index and write the status companion."""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "docs"
IDX = D / "VIDEO_ELEMENT_NAME_INDEX_AND_IDENTIFICATION_ART.md"
FAM = {"G": ("A", "camera", "01-camera-framing-lens.md"), "H": ("B", "editing", "02-editing-transitions-time.md"),
       "I": ("C", "motion graphics", "03-motion-graphics-vfx.md"), "J": ("D", "image", "04-composition-light-colour-image.md"),
       "K": ("E", "sound", "05-sound-music-mix.md"), "L": ("F", "narrative", "06-narrative-culture-format.md")}
groups = {}
for blk in re.split(r"\n## ", (D / "NAME_INDEX_THIRD_PASS_ADDITIONS.md").read_text(encoding="utf-8"))[1:]:
    h, body = blk.split("\n", 1)
    groups[h.strip()] = [x.strip() for x in body.strip().split(",") if x.strip()]
rep = (D / "NAME_INDEX_THIRD_PASS_SOURCE_CHECK_ACTIONS.md").read_text(encoding="utf-8")
miss = {x.strip() for x in rep.split("## Not found (unverified)")[1].split("\n## ")[0].strip().split(",") if x.strip()}
total = sum(len(v) for v in groups.values())
nf = len(miss); nfound = total - nf

START, END = "<!-- THIRD-PASS-START -->", "<!-- THIRD-PASS-END -->"
sec = [START, "", "---", "", f"## Third-pass additions (2026-12-22): {total} new names", "",
 f"These names are now part of the Stage 1 index. With them it holds about 1,005 distinct names (about 390 in sections A to F plus these {total}). Names already listed above were removed before adding.", "",
 f"**Source status:** each name was checked against about 75 downloaded glossary and reference pages and the film-school texts stored in this repository. {nfound} were found as an exact phrase in at least one page and {nf} were not. Single common words can match by accident, so {nfound} is an upper bound, and \"not found\" means not on these pages. The split for every name is in [VIDEO_ELEMENT_NAME_INDEX_THIRD_PASS_STATUS.md](./VIDEO_ELEMENT_NAME_INDEX_THIRD_PASS_STATUS.md). Every name, found or not, has a definition and recognition entry in Stage 2 (`docs/stage2/`).", ""]
for h, terms in groups.items():
    a, name, f = FAM[h[0]]
    t = re.sub(r"\s*\(\d+\)$", "", h)
    sec += [f"### {t} ({len(terms)})", "", f"Continues section {a} ({name}).", "", ", ".join(terms), ""]
sec += ["**Status: PARTIAL.** Not every possible audiovisual element has a name here, and new elements can still be added.", "", END, ""]
s = IDX.read_text(encoding="utf-8")
if START in s:
    s = s.split(START)[0].rstrip("\n") + "\n\n" + "\n".join(sec)
else:
    s = s.rstrip("\n") + "\n\n" + "\n".join(sec)
IDX.write_text(s, encoding="utf-8")

c = ["# Name index third pass: source status and Stage 2 pointers", "",
 "Companion to [VIDEO_ELEMENT_NAME_INDEX_AND_IDENTIFICATION_ART.md](./VIDEO_ELEMENT_NAME_INDEX_AND_IDENTIFICATION_ART.md). Date: 2026-12-22.", "", "Status: PARTIAL.", "",
 f"- Names checked: {total}. Found as an exact phrase in at least one downloaded page: {nfound}. Not found on those pages: {nf}.",
 "- The found count is an upper bound: single common words (for example level, pop, hit, click) can match by accident.",
 "- \"Not found\" means not on the pages checked. Several pages refused the runner (HTTP 403 or 429) and were not worked around.",
 "- Which page matched each found name: `NAME_INDEX_THIRD_PASS_SOURCE_CHECK_ACTIONS.md`.",
 "- Every name below, found or not, has a plain definition and recognition entry in the Stage 2 file named for its group.", ""]
for h, terms in groups.items():
    a, name, f = FAM[h[0]]
    t = re.sub(r"\s*\(\d+\)$", "", h)
    fo = [x for x in terms if x not in miss]; mi = [x for x in terms if x in miss]
    c += [f"## {t} ({len(terms)})", "", f"Stage 2 entries: `stage2/{f}`.", "",
          f"**Found in at least one source ({len(fo)}):** " + ", ".join(fo), "",
          f"**Not found on the pages checked ({len(mi)}); defined in Stage 2:** " + ", ".join(mi), ""]
(D / "VIDEO_ELEMENT_NAME_INDEX_THIRD_PASS_STATUS.md").write_text("\n".join(c), encoding="utf-8")
print(total, nfound, nf)
