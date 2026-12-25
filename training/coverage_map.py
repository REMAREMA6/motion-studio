#!/usr/bin/env python3
"""First-pass data route for every element name.

Input : docs/stage3/element-coverage.csv  (section, element, bucket, rule)
Output: COVERAGE_MAP.csv and COVERAGE_MAP.md

Routes (how we get training data or a measurement for a name):
  PUBLIC    a public dataset covers the family; exact label match still to confirm
  GENERATE  we render clips where the answer is known by construction
  SCRIPT    measured by a signal tool, not learned (levels, sizes, tempo, offsets)
  HAND      needs real footage labelled by AI and checked by us
  PARKED    story roles (item 3), on hold by the owner
  INFER     not directly visible or audible in a finished video; low-confidence at best
  EDIT_OP   an editing operation that leaves no trace in the finished video
Several routes can be joined with "+". The first one is the main route.

This is a rule-based first pass. It was read section by section, not checked name by name.
"""
import csv, sys, collections

SRC = sys.argv[1] if len(sys.argv) > 1 else "element-coverage.csv"
OUT = sys.argv[2] if len(sys.argv) > 2 else "."

def S(text):
    return {x.strip() for x in text.split("|") if x.strip()}

# ---- per-section sets: name -> (route, public sources, note) ----------------
R = {}
def put(names, route, src="", note=""):
    for n in S(names):
        R[n] = (route, src, note)

# A / G : shots, angles, camera movement
put("extreme wide/long shot|wide shot|full shot|medium shot|medium close-up|close-up|extreme close-up|insert shot|"
    "cut-in|cutaway|establishing shot|master shot|two-shot|over-the-shoulder|point-of-view (POV)|medium long shot|"
    "cowboy shot|medium wide shot|big close-up|choker shot|group shot|three-shot|clean single|dirty single|"
    "over-the-hip shot|reaction shot|reverse angle|hero shot|plan-sequence|one-er/oner",
    "PUBLIC", "AVE, VEU-Bench, MovieShots", "shot size/type")
put("bird's-eye view|worm's-eye view|high angle|low angle|Dutch angle|profile|frontal composition|aerial shot|"
    "helicopter shot|overhead shot|top-down shot|god's-eye view|canted frame|eye-level shot|shoulder-level shot|"
    "hip-level shot|knee-level shot|ground-level shot", "PUBLIC", "AVE, VEU-Bench", "shot angle")
put("pan|tilt|tracking/dolly|push-in|pull-out|crane/boom|handheld|Steadicam/gimbal movement|orbit|whip pan|zoom|"
    "static/locked-off shot|dolly out|dolly zoom|vertigo effect|truck|crab move|arc shot|jib shot|crane down|"
    "lateral tracking shot|follow shot|lead shot|trailing shot|pull-back|zoom out|tilt up|tilt down|camera roll|"
    "barrel roll|shaky cam|drone fly-through|FPV shot|slider move|parallax slide|360-degree rotation|bullet time|"
    "camera shake|swish pan|flash pan|reveal pan|whip tilt", "PUBLIC", "CameraBench, AVE, VEU-Bench, MovieShots",
    "camera movement")
put("crash zoom|snap zoom|slow zoom|creeping zoom|whip zoom|digital zoom|punch-in|crop-in|digital reframing|"
    "Ken Burns effect|pan-and-scan|simulated camera move|virtual camera|zoom punch|zoom pulse",
    "GENERATE+PUBLIC", "CameraBench (zoom)", "apply a known zoom or move to footage")
put("rack focus|shallow/deep depth of field|selective focus|split diopter|bokeh|focus breathing|deep focus|soft focus|"
    "pull focus|follow focus|focus stack|defocus|lens breathing|swirl bokeh|lens blur", "GENERATE+HAND", "", "apply known blur or focus shift")
put("lens distortion|compression|barrel distortion|pincushion distortion|fisheye lens|wide-angle lens|telephoto lens|"
    "long lens|anamorphic lens|macro lens|tilt-shift lens|prime lens|zoom lens|anamorphic flare|vignetting",
    "GENERATE+HAND", "CineTechBench (focal length, not checked)", "lens look")
put("focal length|aperture|f-stop|ISO|shutter speed|shutter angle|rolling shutter", "INFER", "", "camera setting, only inferable from the look")
put("sensor noise|exposure|overexposure|underexposure|blown highlights|crushed blacks|dynamic range|white balance",
    "GENERATE+SCRIPT", "", "apply known exposure or noise change; histogram check")
put("reframing|reveal|occlusion|foreground wipe|screen direction|headroom|lead room|negative space|depth staging",
    "HAND", "CineTechBench (composition, not checked)", "composition and staging")
put("multi-screen|picture-in-picture|triptych|windowbox", "GENERATE", "", "layout we can render")
put("letterbox|pillarbox|aspect ratio|16:9|9:16 vertical|1:1 square|4:5|2.39:1|4:3|black bars|scale-to-fill|"
    "blurred background fill|mirrored fill|mixed aspect ratios|mixed resolutions|resolution mismatch|mixed frame rates",
    "SCRIPT+GENERATE", "", "read frame size and bars with ffprobe")
put("safe area|title-safe area|action-safe area", "SCRIPT", "", "measure where text sits")

# B / H : cuts, transitions, speed, montage
put("hard cut|straight cut|cut on action|cutting on action|cut on movement|reaction cut|cutaway|cut-in|match cut|"
    "J-cut|L-cut|combined J+L|smash cut|cross-cutting|intercutting|parallel editing|parallel montage|jump cut|"
    "speaker change|cut on dialogue|match-on-action|eyeline match|shot/reverse-shot|contrast cut|insert",
    "PUBLIC", "MovieCuts (10 cut types, verified), VEU-Bench", "cut types")
put("fade-in|fade-out|dissolve|cross-dissolve|wipe|dip to colour|iris|dip to black|dip to white|fade to white|"
    "fade from black|fade to black|luma fade|iris in|iris out|clock wipe|barn door wipe|radial wipe|split wipe|"
    "star wipe|object wipe|whip-pan transition|swish transition|zoom transition|spin transition|slide transition|"
    "push transition|page peel|flip transition|cube transition|glitch transition|light leak transition|flash transition|"
    "match dissolve|lap dissolve|morph cut|stinger transition|film burn|flash frame|white flash",
    "PUBLIC+GENERATE", "AutoTransition (93 types), ClipShots, VEU-Bench", "ffmpeg xfade can render many of these with known answers")
put("freeze frame|slow motion|fast motion|speed ramp|time-lapse|hyperlapse|reverse motion|freeze|frame hold|"
    "speed up|speed ramp up|speed ramp down|slow-fast-slow|time remapping|variable speed|ramping|freeze-and-hold|"
    "still-frame insertion|ultra slow motion|high-speed capture|overcranking|undercranking|near-freeze|"
    "crawl-speed motion|time slice|time freeze|step printing|frame skipping|frame drop|boomerang|rewind effect|"
    "seamless loop|loop|extended hold|hold frame|pause|hold|acceleration|deceleration|optical-flow interpolation|"
    "pixel motion interpolation|echo/trails|time displacement|frame blending|optical flow|frame interpolation|"
    "strobing", "GENERATE+SCRIPT", "VEU-Bench (shot speed)", "retime known clips; speed is measurable")
put("cutting on the beat|beat-synced cut|rhythmic montage|rapid cutting|fast cutting|flash cut|stutter edit|strobe cut|"
    "hit frame|impact frame|supercut|rhythmic intensification", "PUBLIC+SCRIPT", "AutoMatch, TB-Match (availability not checked)",
    "cut times measured by script; beat times by onset detection")
put("Soviet montage|Kuleshov effect|intellectual montage|classical montage|associative montage|time-lapse montage|"
    "training montage|music-video montage|split-screen montage|photo montage|collision montage|"
    "metric/rhythmic/tonal/overtonal montage|discontinuous editing|deliberate axis break|180-degree rule|30-degree rule|"
    "invisible cut|hidden cut|seamless cut|smooth cut|form cut|shape cut|sound cut|concept cut|cheat cut|motion match|"
    "colour match|sound match|thematic match|pickup shot|graphic match|screen-direction match|action match|"
    "sound bridge|music bridge|dialogue bridge|other-source bridge|buffer shot|B-roll|A-roll|cold open|teaser|title card|"
    "end card|bumper|ellipsis|flashback|flash-forward|repetition|temporal compression/expansion",
    "HAND", "", "meaning-level editing; needs checked real footage")
put("assembly cut|rough cut|fine cut|picture lock|ripple edit|roll edit|slip edit|slide edit|three-point edit|"
    "four-point edit|overwrite edit|lift edit|extract edit|insert edit", "EDIT_OP", "",
    "timeline operations; the finished video shows only the result")

# C / I : motion graphics, text, compositing, VFX
put("kinetic typography|type-on|character/word/line animation|tracking animation|text morph|text displacement|"
    "text masking|title build|lower-third animation|per-letter animation|letter-by-letter reveal|typewriter effect|"
    "word pop|pop-up|scale-in|overshoot pop|bounce-in|elastic animation|spring animation|drop-in|slide-in|wipe-in|"
    "fade-in text|blur-in|tracking-in|tracking-out|text tilt|rotated text|random rotation|jitter text|shake text|"
    "text glow|outer glow|drop shadow|stroke text|outline text|hand-drawn font|marker font|brush font|"
    "handwriting animation|write-on|text highlight|underline draw|strike-through animation|text box|caption|subtitle|"
    "karaoke captions|lyric captions|word-highlight captions|animated captions|end title|credits roll|crawl|ticker|"
    "decode effect|glitch text|flicker text|neon text|3D text|extruded text|text on path|text behind subject|depth text|"
    "text occlusion|tracked text|text collage|stacked type|typographic poster|cut-out lettering|ransom-note typography",
    "GENERATE", "", "render text animations in Remotion with known parameters")
put("position/translation|scale|rotation|anchor/pivot|skew|perspective|2D/3D camera movement|mask reveal|matte reveal|"
    "track matte|luma matte|alpha matte|clipping|wipe-on|draw-on|stroke reveal|line reveal|shape reveal|shape morph|"
    "path animation|trim paths|stroke animation|shape repeater|booleans|procedural patterns|geometric transitions|"
    "opacity animation|scale animation|reveal wipe|shutter reveal|split reveal|curtain reveal|iris reveal|"
    "easing in|easing out|ease-in-out|linear motion|hold keyframe|bezier easing|anticipation pop|easing|overshoot|"
    "settle|anticipation|follow-through|overlap|squash and stretch|secondary action|arcs|staging|timing|spacing|"
    "wobble|slow drift|idle motion|bounce on beat|shake on beat|flash on beat|scale on beat|glow pulse",
    "GENERATE", "", "animate known shapes with known curves; compare measured motion to the curve")
put("keying|rotoscoping|matte painting|compositing|blending modes|chroma key|green screen|luma key|difference key|"
    "subject isolation|background removal|background replacement|double exposure|multiple exposure|precomp|"
    "nested composition|duplicate layers|screen blend|multiply blend|add blend|soft light blend|light wrap",
    "GENERATE+HAND", "", "composite known layers; real keyed footage needs checking")
put("glow|bloom|lens flare|chromatic aberration|vignette|grain|halation|blur|distortion|displacement|glitch|"
    "particle system|emitter|turbulence|trails|fluid/smoke/fire simulation|debris|sparks|cloth|rigid-body dynamics|"
    "motion blur|posterization|pixel sorting|parallax|depth map|projection mapping|camera projection|2.5D layers|"
    "volumetrics|reflections|refractions|shadows|environment lighting|light leak|film burn overlay|"
    "dust and scratches|film grain overlay|VHS effect|CRT effect|scanlines|TV static|analog glitch|datamosh|RGB split|"
    "channel shift|ghosting|mirror effect|tile effect|zoom blur|radial blur|directional blur|gaussian blur|motion trails|"
    "screen shake|flash|strobe|colour flash|invert|solarize|duotone|tritone|threshold|halftone|mosaic|ripple|shockwave|"
    "speed lines|sunburst|radial rays|confetti|sparkle|shine sweep|glint|lens streak|spotlight",
    "GENERATE+PUBLIC", "Open-VFX, Omni-VFX, EffectData (effects only; availability not checked)",
    "apply the effect to clean footage with known settings")

# D / J : composition, light, colour, finishing
put("rule of thirds|symmetry|asymmetry|leading lines|framing within frame|depth layers|balance|visual hierarchy|"
    "visual weight|visual motif|texture|silhouette framing", "HAND", "CineTechBench (composition, not checked)", "composition")
put("key/fill/backlight|three-point lighting|high-key|low-key|chiaroscuro|Rembrandt lighting|silhouette|"
    "practical lighting|motivated lighting|hard/soft light|rim/kicker light|bounce light|volumetric light",
    "HAND", "CineTechBench (lighting, not checked)", "lighting")
put("palette|colour contrast|complementary/analogous schemes|colour script|warm/cool contrast|selective colour|"
    "colour grading|split toning|desaturation|hue shift|colour isolation|diffusion|sharpening|film emulation|colour grade|"
    "LUT|colour correction|primary correction|secondary correction|saturation|S-curve|lift/gamma/gain|midtones|highlights|"
    "black point|white point|tint|teal and orange|bleach bypass|cross processing|sepia|monochrome|black and white|"
    "high contrast|faded look|matte look|sharpen|unsharp mask|clarity",
    "GENERATE+SCRIPT+PUBLIC", "VEU-Bench (shot colour), CineTechBench", "apply known grades; colour stats are measurable")
put("denoise|upscale|super-resolution|stabilisation|warp stabiliser|crop and reframe|auto reframe|compression artefacts|"
    "banding|interlacing artefacts", "GENERATE", "", "degrade or process clips by a known amount")
put("watermark|broadcast graphics|scoreboard graphic|channel logo", "GENERATE+HAND", "", "overlay known graphics")

# E / K : sound
put("dialogue|voice-over|narration|ADR|production/location sound|commentary|play-by-play|broadcast audio|"
    "lip sync", "PUBLIC+HAND", "AudioSet, LRS3 (lip sync)", "speech types")
put("Foley|hard effects|designed sound effects|impacts|whooshes|risers|hits|stingers|drones|textures|transitions|"
    "whoosh|hit|sub drop|braam|stinger|swell|reverse cymbal|reverse reverb|cymbal crash|snare roll|drum fill|build-up|"
    "tape stop|record scratch|vinyl crackle|glitch sound|stutter|white-noise sweep|click|pop|ding|shutter sound",
    "PUBLIC+GENERATE", "FSD50K, AudioSet, Freesound (licences vary)", "sound-design hits; synth versions we make have exact labels")
put("ambience|room tone|environmental sound|crowd|atmospheres|crowd roar|stadium ambience|chant|cheering|applause|whistle",
    "PUBLIC", "FSD50K, AudioSet", "sound events")
put("vocal|lead vocal|backing vocals|ad-lib|call and response|refrain|melisma|vibrato|a cappella|vocal chop|vocal sample|"
    "pitch-shifted vocal|slowed and reverb|sped-up version|nightcore|instrumental|piano|organ|strings|pads|bass|sub-bass|"
    "drums|kick|snare|hi-hat|claps|percussion|808|arpeggio",
    "PUBLIC", "FSD50K, AudioSet (instrument classes)", "instrument and voice classes")
put("beat|pulse|tempo|BPM|meter/time signature|subdivision|bar|phrase|downbeat|upbeat|syncopation|accent|swing|groove|"
    "ostinato|rhythmic pattern|counter-rhythm|polyrhythm|rhythmic displacement|tempo change|accelerando|ritardando|rubato|"
    "chord progression|key change|modulation|minor key|major key|fermata|stop-time|cold ending|button ending|loop point",
    "SCRIPT+PUBLIC", "Harmonix, SALAMI (need licence checks); mirdata", "tempo, beats and key are measured by audio tools")
put("intro|verse|chorus|bridge|pre-chorus|breakdown|drop|build|outro|turnaround|fill|pickup|cadence|transition phrase|"
    "musical arrangement|orchestration|instrumentation|layering|variation|motif", "PUBLIC+HAND", "Harmonix, SALAMI", "music structure")
put("sampling|mashup|medley|collage|stem|splice|remix|time-stretch|pitch-shift|stacking|reordering|sound motif|"
    "leitmotif|temp music|needle drop|underscore", "HAND", "", "needs checked real audio")
put("crossfade|hard edit|filtering|EQ|ducking|sidechain|panning|stereo width|reverb|delay|transient shaping|fade|tail|"
    "decay|transient|sustain|envelope|gain|level|limiter|de-esser|noise reduction|noise gate|low-pass filter|"
    "high-pass filter|band-pass filter|notch filter|shelf EQ|mid/side|mono|spatialisation|binaural|surround|"
    "reverb tail|plate reverb|hall reverb|room reverb|slapback|ping-pong delay|chorus effect|flanger|phaser|tremolo|"
    "bit-crush|vocoder|auto-tune|pitch correction|formant shift|crescendo|decrescendo|dynamic contrast|density curve|"
    "silence|drop-out|mute|noise floor|audio dropout|silence under picture", "GENERATE+SCRIPT", "",
    "apply the audio effect with known settings; levels and filters are measurable")
put("LUFS|peak level|edit point|edit|cue sheet|spotting|hit point|sound cue|audio hook", "SCRIPT", "", "measure or detect with signal tools")
put("prelap|postlap|audio match|audio counterpoint|audio-visual synchronisation|sync point|impact sync|"
    "rhythmic alignment|sound-picture lock|synchresis|added value|mickey-mousing|parallel scoring|anempathetic sound|"
    "audio-led edit|picture-led edit|beat-matched edit|phrase-matched edit|lyric-matched edit|visual rhythm|"
    "music-driven pacing", "SCRIPT+GENERATE+HAND", "Synchformer, VGGSound-Sparse, AutoMatch",
    "offsets measured by script and checked on clips shifted by a known amount")
put("diegetic|non-diegetic|source music|score|subjective sound|off-screen sound|synchronous and asynchronous sound|"
    "diegetic sound|non-diegetic sound|trans-diegetic sound|on-screen sound|sound perspective|"
    "point of audition/listening point|ducking dialogue", "HAND", "AVE (sound source: on-screen)", "meaning of the sound source")
put("short-form vertical video|looping short|trend audio|sound-led meme|template edit|meme format|reaction edit|fan edit|"
    "hype edit|highlight reel|mixtape edit|compilation|AMV|velocity edit|cinematic edit|speed edit|edit culture",
    "HAND", "", "style and culture; needs checked real footage")

# F, L : story roles and meaning
STORY_F = S("Hook|withheld information|foreshadowing|payoff|reversal|escalation|resolution|cliffhanger|loop ending|"
            "in medias res|parallel narrative|non-linear chronology|subjective viewpoint|unreliable perspective|Juxtaposition|"
            "analogy|contrast|visual metaphor|symbolic repetition|thematic echo|Orientation|attention routing|"
            "information release|suspense|surprise|emotional beat|reaction|consequence|causal continuity|comparison|"
            "accumulation|association|rhythmic intensification|emotional progression")
STORY_L = S("setup|inciting moment|rising action|climax|denouement|epilogue|prologue|tension and release|catharsis|"
            "irony|dramatic irony|parody|satire|pastiche|quotation|callback|parallelism|bookend structure|frame story|"
            "nostalgia|homage|memorial|celebration")

def route(section, name):
    if section in ("F", "L") and (name in STORY_F or name in STORY_L):
        return ("PARKED", "QVHighlights, TVSum (possible later)", "story role / meaning (item 3, on hold)")
    if name in R:
        return R[name]
    # defaults by section when a name was not listed above
    default = {
        "A": ("HAND", "", "unlisted; read by hand"),
        "B": ("HAND", "", "unlisted; read by hand"),
        "G": ("PUBLIC", "AVE, VEU-Bench, CameraBench", "unlisted shot or camera term"),
        "H": ("HAND", "", "unlisted; read by hand"),
        "C": ("GENERATE", "", "unlisted effect"),
        "I": ("GENERATE", "", "unlisted effect"),
        "J": ("GENERATE", "", "unlisted finishing term"),
        "E": ("HAND", "", "unlisted sound term"),
        "K": ("HAND", "", "unlisted sound term"),
    }.get(section, ("HAND", "", "unlisted"))
    return default

def main():
    rows = list(csv.DictReader(open(SRC, encoding="utf-8")))
    out = []
    for r in rows:
        rt, src, note = route(r["section"], r["element"])
        out.append({"section": r["section"], "element": r["element"], "issue9_bucket": r["bucket"],
                    "route": rt, "public_source": src, "note": note,
                    "listed": "yes" if (r["element"] in R or rt == "PARKED") else "default"})
    with open(f"{OUT}/COVERAGE_MAP.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader(); w.writerows(out)
    main_route = collections.Counter(o["route"].split("+")[0] for o in out)
    has_pub = sum(1 for o in out if "PUBLIC" in o["route"])
    has_gen = sum(1 for o in out if "GENERATE" in o["route"])
    has_script = sum(1 for o in out if "SCRIPT" in o["route"])
    default_n = sum(1 for o in out if o["listed"] == "default")
    sec = collections.defaultdict(collections.Counter)
    for o in out:
        sec[o["section"]][o["route"].split("+")[0]] += 1
    L = ["# Coverage map: data route for every name", "",
         f"Names in the file: {len(out)} (the issues say 1,005; the file has {len(out)}).",
         "First pass by rules, read section by section. Not checked name by name.", "",
         "## Main route (first route listed for each name)", "", "| Main route | Names |", "|---|---|"]
    for k, v in main_route.most_common():
        L.append(f"| {k} | {v} |")
    L += ["", "Names that use a route at all (a name can use several):", "",
          f"- a public dataset helps: {has_pub}", f"- we generate known-answer clips: {has_gen}",
          f"- a script measures it: {has_script}", f"- names that fell to a section default, not a listed rule: {default_n}", "",
          "## By section (main route)", ""]
    routes = ["PUBLIC", "GENERATE", "SCRIPT", "HAND", "PARKED", "INFER", "EDIT_OP"]
    L.append("| Section | " + " | ".join(routes) + " |")
    L.append("|---|" + "---|" * len(routes))
    for s in sorted(sec):
        L.append(f"| {s} | " + " | ".join(str(sec[s].get(x, 0)) for x in routes) + " |")
    L += ["", "## What the routes mean", ""]
    for line in __doc__.split("Routes", 1)[1].split("\n")[1:9]:
        L.append("- " + line.strip())
    open(f"{OUT}/COVERAGE_MAP.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))

if __name__ == "__main__":
    main()
