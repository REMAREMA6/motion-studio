# Clean footage set v1

52 single-shot clips, 302 s, 640x360, 24 fps, in one shard on Sanity (project gjyaqzhk):
https://cdn.sanity.io/files/gjyaqzhk/production/860b31daf85a707ca12285487d0b2a8bdc2b8211.tar
(`manifest_clean.json` lists every clip with source, licence and author; the tar holds a copy as manifest.json.)

How it was made: collect.py on GitHub Actions cut 157 candidate clips from free sources, then the strict per-frame check
(verify.py) and a look at every kept clip's first, middle and last frame removed the rest.

Kept per source: NASA Ultra High Definition and other NASA films (Public Domain Mark) 28, Tears of Steel (CC-BY 4.0) 5,
Prelinger Archives films (public domain) 15, Wikimedia Commons (CC0 or public domain) 4.

Removed on purpose:
- all clips of one Wikimedia file that is real police body-camera footage of an arrest
- clips with burned-in credits, map labels or title pages
- clips with a cut or slow dissolve inside (most of the old black-and-white films)

Known gaps: only ~5 minutes, not 30. Many clips are ISS interiors and Earth views; little street, sport or crowd footage.
Tears of Steel is CC-BY 4.0: credit "(CC) Blender Foundation | mango.blender.org" if the clips are ever shown.
The two earlier shards from this run (footage_shard_001/002, 157 clips) are NOT clean and should not be used.
