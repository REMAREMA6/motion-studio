"""Checks which free-footage sources are reachable from GitHub Actions. Writes training/footage/PROBE.md."""
import json, subprocess, urllib.parse, urllib.request

def head(url):
    r = subprocess.run(["curl", "-sIL", "-m", "30", "-o", "/dev/null", "-w", "%{http_code} %{size_download} %{content_type} %{url_effective}", url],
                       capture_output=True, text=True)
    # size from headers
    h = subprocess.run(["curl", "-sIL", "-m", "30", url], capture_output=True, text=True).stdout
    size = [l.split(":", 1)[1].strip() for l in h.splitlines() if l.lower().startswith("content-length")]
    return r.stdout.split(" ")[0], (size[-1] if size else "?"), r.stdout

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "motion-studio-footage-probe/1.0 (research; contact via GitHub REMAREMA6)"})
    with urllib.request.urlopen(req, timeout=30) as f:
        return json.load(f)

out = ["# Footage source probe (run from GitHub Actions)", ""]
out.append("## Blender open movies (CC-BY 4.0, official downloads)")
for name, url in [
    ("Big Buck Bunny 720p", "https://download.blender.org/peach/bigbuckbunny_movies/big_buck_bunny_720p_h264.mov"),
    ("Sintel 720p", "https://download.blender.org/durian/movies/Sintel.2010.720p.mkv"),
    ("Tears of Steel 720p", "https://download.blender.org/demo/movies/ToS/tears_of_steel_720p.mov"),
    ("Elephants Dream 1280", "https://download.blender.org/ED/ED_1280.avi"),
]:
    code, size, _ = head(url)
    mb = f"{int(size)/1e6:.0f} MB" if size.isdigit() else size
    out.append(f"- {name}: HTTP {code}, {mb}  {url}")

out += ["", "## Internet Archive: NASA collection (public domain, check per item)"]
try:
    q = urllib.parse.urlencode({"q": "collection:nasa AND mediatype:movies", "fl[]": ["identifier", "licenseurl", "downloads"], "rows": 15, "sort[]": "downloads desc", "output": "json"}, doseq=True)
    d = get("https://archive.org/advancedsearch.php?" + q)
    for x in d["response"]["docs"]:
        out.append(f"- {x['identifier']}  licenseurl={x.get('licenseurl', '(none)')}  downloads={x.get('downloads')}")
except Exception as e:
    out.append(f"- FAILED: {e}")

out += ["", "## Wikimedia Commons (video files with licence)"]
try:
    q = urllib.parse.urlencode({"action": "query", "format": "json", "generator": "search", "gsrsearch": "filetype:video nature", "gsrnamespace": 6, "gsrlimit": 10,
                                "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiextmetadatafilter": "LicenseShortName|Artist"})
    d = get("https://commons.wikimedia.org/w/api.php?" + q)
    for p in d["query"]["pages"].values():
        ii = p["imageinfo"][0]; md = ii.get("extmetadata", {})
        out.append(f"- {p['title']}: {ii['mime']}, {ii['size']/1e6:.1f} MB, licence={md.get('LicenseShortName', {}).get('value', '?')}")
except Exception as e:
    out.append(f"- FAILED: {e}")

open("training/footage/PROBE.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
