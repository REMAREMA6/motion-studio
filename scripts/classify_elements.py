#!/usr/bin/env python3
"""Count, for every element name in the Stage 1 index, how far the Stage 3 skills get us.
Usage: python3 classify_elements.py docs/VIDEO_ELEMENT_NAME_INDEX_AND_IDENTIFICATION_ART.md OUT_DIR
Buckets (one per name):
  BUILT    a skill built and tested here gives direct evidence for this element
  PARTIAL  a built skill gives some evidence but cannot decide it alone
  FOUND    no built skill, but a tool found by search claims it (not run here)
  NONE     no skill gives it; a person (or a video-watching model, then checked) must judge it
The rules are plain keyword rules written by hand; the CSV shows the bucket and the rule for every name so each can be disputed.
"""
import re, sys, csv, os, collections

def split(s):
    out = []
    for n in re.split(r',\s+(?![^()]*\))', s):
        n = n.strip().rstrip('.').strip().strip('*')
        if n and len(n) < 80: out.append(n)
    return out

def read_names(path):
    L = open(path, encoding='utf-8').read().split('\n'); names = []; cur = None
    for i, l in enumerate(L):
        m = re.match(r'### ([A-L])\. ', l)
        if m: cur = m.group(1); continue
        if l.startswith('## '): cur = None
        if not cur: continue
        s = None
        if cur in 'ABCDEF':
            m2 = re.match(r'^- (?:\*\*)?[^:]{2,70}:(?:\*\*)? (.+)', l) or re.match(r'^\*\*[^*]+:\*\*\s*(.+)', l)
            if m2: s = m2.group(1)
            elif cur == 'F' and l.startswith('- '): s = l[2:].split(': ', 1)[-1]
        elif re.match(r'^[a-zA-Z0-9"\']', l) and ', ' in l and not l.startswith(('Continues', 'Names', 'Status', 'These')): s = l
        if s: names += [(cur, n) for n in split(s)]
    seen = set(); out = []
    for sec, n in names:
        k = n.lower()
        if k not in seen: seen.add(k); out.append((sec, n))
    return out

# (bucket, rule name, regex on the lower-case name), first match wins
RULES = [
 ('NONE', 'looks like a match but is not (visual or layout term)', r'^(frame drop|drop shadow|drop-in|hit frame|impact frame|stinger transition|title-safe area|text occlusion|text behind subject)$'),
 ('BUILT', 'hard cut found by picture difference', r'^(hard cut|straight cut|cut|hard edit)$'),
 ('BUILT', 'freeze found by held-frame test', r'^(freeze|freeze frame|frame hold|hold|hold frame|still frame)$'),
 ('BUILT', 'fade to or from black found by brightness', r'^(fade-in|fade-out|fade in|fade out|fade to black|fade from black|fade to white|fade from white)$'),
 ('BUILT', 'shot length numbers', r'^(long take|one-er/oner|acceleration|deceleration|staccato cutting|pacing|average shot length|cutting rate|cut rate)$'),
 ('BUILT', 'silence found by level', r'^(silence|pause|dead air|digital silence)$'),
 ('BUILT', 'tempo and beats measured', r'^(beat|pulse|tempo|bpm|downbeat|beat grid|beat match|bpm detection)$'),
 ('BUILT', 'cuts against sound onsets and beats', r'^(cutting on the beat|beat sync|beat-synced edit|music sync|audio sync|sync point|hit sync)$'),
 ('BUILT', 'aspect and bars measured', r'(aspect ratio|letterbox|pillarbox|black bars|vertical video|widescreen|square video|9:16|16:9|1:1|4:3|2\.39)'),
 ('PARTIAL', 'fade or dip found, style needs a look', r'\b(dip to \w+|dip-to-\w+|fade|crossfade|luma fade)\b'),
 ('PARTIAL', 'slow or fast motion hint', r'^(slow motion|slow-motion|speed ramp|fast motion|time-lapse|hyperlapse|speed ramping|reverse motion|time remapping|velocity edit|speed ramp up|speed ramp down|time-lapse montage)$'),
 ('PARTIAL', 'text is read on screen; its motion style needs a look', r'\b(title|titles|lower[- ]third|subtitles?|captions?|typography|typewriter|credits|font|kinetic|text)\b'),
 ('PARTIAL', 'brightness and colour numbers', r'^(high-key|low-key|high key|low key|high contrast|low contrast|exposure|overexposure|underexposure|desaturation|saturation|monochrome|black and white|sepia|colour grade|color grade|warm/cool contrast|teal and orange|bleach bypass|tint|highlights|midtones|black point|white point|blown highlights|colour palette|color palette)$'),
 ('PARTIAL', 'level and onset measures; the role needs listening', r'\b(j-cut|l-cut|sound bridge|impacts?|whooshe?s?|risers?|hits?|stingers?|swells?|drops?|builds?|ducking|transients?|ambience|room tone|syncopation|rhythm\w*|groove|dynamic range|sidechain)\b'),
 ('FOUND', 'stem separation tool found (Demucs)', r'^(stem|vocal|lead vocal|backing vocals|a cappella|acapella|instrumental|drums|bass|percussion)$'),
 ('FOUND', 'transcription tool found (Whisper-based skills)', r'^(dialogue|voice-over|voiceover|narration|narrator|commentary|play-by-play|lyrics|speech|monologue|interview|voice over|podcast|spoken word)$'),
]
def bucket(name):
    n = name.lower()
    for b, rule, rx in RULES:
        if re.search(rx, n): return b, rule
    return 'NONE', 'no skill found or built'

if __name__ == '__main__':
    names = read_names(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    rows = [(sec, n) + bucket(n) for sec, n in names]
    with open(f'{out}/element-coverage.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['section', 'element', 'bucket', 'rule']); w.writerows(rows)
    c = collections.Counter(r[2] for r in rows); bysec = collections.defaultdict(collections.Counter)
    for r in rows: bysec[r[0]][r[2]] += 1
    lines = [f'# Element coverage by skills ({len(rows)} names)', '',
             '| Bucket | Names | Meaning |', '|---|---|---|',
             f"| BUILT | {c['BUILT']} | a skill built and tested here gives direct evidence |",
             f"| PARTIAL | {c['PARTIAL']} | a built skill gives some evidence, cannot decide alone |",
             f"| FOUND | {c['FOUND']} | only a tool found by search claims it (not run) |",
             f"| NONE | {c['NONE']} | no skill; a person or a watching model, then checked |", '',
             '| Section | BUILT | PARTIAL | FOUND | NONE |', '|---|---|---|---|---|']
    for s in sorted(bysec): lines.append(f"| {s} | {bysec[s]['BUILT']} | {bysec[s]['PARTIAL']} | {bysec[s]['FOUND']} | {bysec[s]['NONE']} |")
    open(f'{out}/element-coverage-summary.md', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
