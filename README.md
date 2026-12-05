# sometotal.com
The site

## Adding artists and releases

The site is built by GitHub Pages' built-in Jekyll.

- Artists live in `_artists/<slug>.md` and get a page at `/artists/<slug>/`.
- Releases live in `_releases/str-00N.md` and get a page at `/releases/str-00N/`.
  Set `artist:` to the artist's file name (e.g. `discount-fireworks`).
- The homepage lists, counts and catalog range update themselves from these files.

Copy an existing file and edit the front matter to add a new one. Preview locally with
`jekyll serve`.

## Playlists

Playlists live in `_playlists/<band>/<slug>.md` and get a page at
`/playlists/<band>/<slug>/` (for example `_playlists/joe-sepi/system-and-station-in-town.md`).
The top of the file holds the title, band, year, cover art, an optional photo,
credits and the track list; anything below the second `---` is the
description. Audio isn't stored here: `audio:` says where the files are,
either a folder under `audio_base` (set in `_config.yml`, the R2 bucket) or a
full https:// address.

To start one from a folder of audio on your computer:

    node scripts/new-playlist.js ~/Music/basement-tapes --artist least-best-beast --year 2017

That writes `_playlists/least-best-beast/basement-tapes.md` with every track listed (titles and
lengths read from the files; lengths need ffmpeg installed). Add `--upload`
to also copy the audio to R2. Then fill in the description, photo and credits.

- `/playlists/` lists every playlist, but it's hidden: nothing on the site
  links to it and search engines are asked to skip it, so only people who
  know the address find it.
- `listed: true` also shows a playlist on its artist's page. Anything else
  (new ones start as `listed: false`) appears only on the hidden `/playlists/`
  page and is marked "Unlisted"; search engines are asked to skip it. Note this repo is public on GitHub, so the
  playlist files themselves can be found there.
- For a band without an artist page, use `band: "Band Name"` instead of `artist:`.
- Old bands and solo stuff that aren't "on the label" can still get an artist
  page (bio, photo, members, all their playlists in one place) without joining
  the roster: add `roster: false` to the artist file. They're left out of the
  homepage's Artists list and count, and their page says "From the archive".
- Each track can have a `note:` and a `year:`, shown under its title.
- Put images in `images/playlists/`. `cover:` is the square art next to the
  player; `photo:` (with `photo_caption:`) sits beside the description.
- The player is `player.js`; its styles are at the end of `style.css`.
