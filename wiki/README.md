# Wiki articles

Encyclopedia articles about the subjects of the 2003 build of *Diddy Kong
Pilot*: its characters, teams, items, courses, cups, modes and bugs, one
article per file. Each file is **MediaWiki wikitext** (the `.md` extension is
only for convenience): paste it into an edit box on a MediaWiki-based wiki.

Every article has two parts:

* **In the game**: what the subject is and how it plays, for any game wiki.
* **Technical details**: values, addresses and how the game does it, from
  this repository's disassembly and from tests in an emulator.

They use plain wikitext only (wikitables, links, categories), no templates or
images, so they work on any wiki; add the target wiki's own infoboxes and
screenshots there. Links between the articles use the file titles, and the
reverse-course names are redirects to their course.

`tools/wiki.py` regenerates them (it reads `baserom.gba` and the extracted
assets, so run `make extract` first). The articles are original writing based
on this repository's research and are released under CC0 like the rest of
the repository.
