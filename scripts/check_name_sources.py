#!/usr/bin/env python3
"""Download reference pages, save their text, and match every third-pass name against them."""
import re, subprocess, sys, html, pathlib, requests

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "research-materials" / "name-sources"
OUT.mkdir(parents=True, exist_ok=True)
RAW = "https://raw.githubusercontent.com/"
SOURCES = {
 "snowfrost-vocabulary-index": RAW + "snowfrost/skill-movie/main/cinema-language-atlas/references/cinematic-vocabulary-index.json",
 "snowfrost-shot-language": RAW + "snowfrost/skill-movie/main/cinema-language-atlas/references/shot-language.md",
 "snowfrost-sound-editing-rhythm": RAW + "snowfrost/skill-movie/main/cinema-language-atlas/references/sound-editing-rhythm.md",
 "motion-prompt-camera": RAW + "showheyohtaki/motion-prompt/main/packs/camera/README.md",
 "motion-prompt-camera2": RAW + "showheyohtaki/motion-prompt/main/packs/camera2/README.md",
 "motion-prompt-motion": RAW + "showheyohtaki/motion-prompt/main/packs/motion/README.md",
 "motion-prompt-motion2": RAW + "showheyohtaki/motion-prompt/main/packs/motion2/README.md",
 "emilkowalski-animation-vocabulary": RAW + "emilkowalski/skills/main/skills/animation-vocabulary/SKILL.md",
 "h3-motion-graphics-type-catalog": RAW + "mxfo998-web/h3-talking-head-motion-graphics-director/main/references/motion-graphics-type-catalog.md",
 "100x-cg-glossary": RAW + "cemergin/100x-computer-graphics-guide/main/appendices/appendix-glossary.md",
 "nodetool-filmmaking-knowledge": RAW + "nodetool-ai/nodetool/main/docs/plans/filmmaking-knowledge-skills.md",
  "schoolofmotion-dictionary": "https://schoolofmotion.com/blog/motion-design-dictionary",
 "riot-motion-design-glossary": "https://riot.nyc/glossary/motion-design/",
 "avid-master-glossary-pdf": "https://resources.avid.com/SupportFiles/attach/MasterGlossary.pdf",
 "adobe-premiere-elements-glossary": "https://helpx.adobe.com/premiere-elements/desktop/using/glossary.html",
 "tutsplus-editing-terms": "https://photography.tutsplus.com/articles/video-film-editing-terms-beginners-glossary--cms-108567",
 "wikipedia-glossary-motion-picture": "https://en.wikipedia.org/wiki/Glossary_of_motion_picture_terms",
 "kodak-glossary-motion-picture": "https://www.kodak.com/en/motion/page/glossary-of-motion-picture-terms",
 "westga-glossary-film-terms": "https://www.westga.edu/academics/university-college/writing/glossary_of_film_terms.php",
 "bordwell-thompson-film-terms-pdf": "https://core.humanities.uci.edu/archive/Student/WritersHandbook/Bordwell-Thompson-film-terms.pdf",
 "filmsite-film-terms": "https://www.filmsite.org/filmterms.html",
 "ecu-glossary-film-terms": "https://core.ecu.edu/kaind/7766/notes/film/glossary.htm",
 "dictionary-com-film-terms": "https://www.dictionary.com/articles/movie-and-film-terms-glossary",
 "wikipedia-film-editing": "https://en.wikipedia.org/wiki/Film_editing",
 "wikipedia-cinematography": "https://en.wikipedia.org/wiki/Cinematography",
 "wikipedia-montage": "https://en.wikipedia.org/wiki/Montage_(filmmaking)",
 "wikipedia-motion-graphics": "https://en.wikipedia.org/wiki/Motion_graphics",
 "wikipedia-kinetic-typography": "https://en.wikipedia.org/wiki/Kinetic_typography",
 "wikipedia-color-grading": "https://en.wikipedia.org/wiki/Color_grading",
 "wikipedia-audio-mixing": "https://en.wikipedia.org/wiki/Audio_mixing_(recorded_music)",
}
# further URLs, one per line, in scripts/name_source_urls.txt
_urls = ROOT / "scripts" / "name_source_urls.txt"
if _urls.exists():
    for _u in _urls.read_text().split():
        _k = "x-" + re.sub(r"[^a-z0-9]+", "-", _u.split("//", 1)[-1].lower()).strip("-")[:60]
        SOURCES[_k] = _u
HDR = {"User-Agent": "Mozilla/5.0 (research retrieval for motion-studio)"}

def norm(s):
    s = s.lower().replace("-", " ").replace("/", " ").replace("'", "")
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", s).split())

status, corpus = {}, {}
for name, url in SOURCES.items():
    try:
        r = requests.get(url, headers=HDR, timeout=60)
        if r.status_code != 200:
            status[name] = f"FAILED HTTP {r.status_code}"; continue
        if url.endswith(".pdf"):
            p = OUT / (name + ".pdf"); p.write_bytes(r.content)
            text = subprocess.run(["pdftotext", str(p), "-"], capture_output=True, text=True).stdout
            p.unlink()
        else:
            text = r.text
            if "html" in r.headers.get("content-type", ""):
                text = re.sub(r"(?is)<(script|style).*?</\1>", " ", text)
                text = html.unescape(re.sub(r"<[^>]+>", " ", text))
        (OUT / (name + ".txt")).write_text(text, encoding="utf-8")
        corpus[name] = " " + norm(text) + " "
        status[name] = f"ok, {len(text)} characters"
    except Exception as e:
        status[name] = f"FAILED {type(e).__name__}"

# film-school texts already stored in this repository
for f in sorted((ROOT / "research-materials" / "extracted-text").glob("*.txt")):
    if f.stat().st_size > 1000:
        corpus["repo-" + f.stem[:40]] = " " + norm(f.read_text(encoding="utf-8", errors="ignore")) + " "
        status["repo-" + f.stem[:40]] = "ok, local file"

terms = []
add = (ROOT / "docs" / "NAME_INDEX_THIRD_PASS_ADDITIONS.md").read_text(encoding="utf-8")
for block in re.split(r"\n## ", add)[1:]:
    body = block.split("\n\n", 1)[1] if "\n\n" in block else ""
    terms += [t.strip() for t in body.split(",") if t.strip()]

found, missing = {}, []
for t in terms:
    n = norm(t)
    hits = [k for k, v in corpus.items() if any(f" {p} " in v for p in (n, n + "s", n + "es"))]
    (found.__setitem__(t, hits) if hits else missing.append(t))

rep = ["# Name index third pass: source check run by GitHub Actions", "",
       f"Names checked: {len(terms)}. Found in at least one source: {len(found)}. Not found: {len(missing)}.", "",
       "Matching is an exact phrase (plurals and hyphens ignored). Single common words can match by accident, so treat one-word matches as weak.", "",
       "## Sources", ""]
rep += [f"- {k}: {v} ({SOURCES.get(k, 'repository file')})" for k, v in status.items()]
rep += ["", "## Found (name: sources)", ""] + [f"- {t}: {', '.join(h)}" for t, h in found.items()]
rep += ["", "## Not found (unverified)", "", ", ".join(missing), ""]
(ROOT / "docs" / "NAME_INDEX_THIRD_PASS_SOURCE_CHECK_ACTIONS.md").write_text("\n".join(rep), encoding="utf-8")
print(len(terms), len(found), len(missing))
