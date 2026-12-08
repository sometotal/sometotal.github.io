# sometotal.com
The site

## Adding artists and releases

The site is built by GitHub Pages' built-in Jekyll.

- Artists live in `_artists/<slug>.md` and get a page at `/artists/<slug>/`.
- Releases live in `_releases/str-00N.md` and get a page at `/releases/str-00N/`.
  Set `artist:` to the artist's file name (e.g. `discount-fireworks`). For a
  joint release, list the other artists in `co_artists:` (e.g. `[joe-sepi]`); it
  then shows on each of their pages and both names show on the release.
- An artist who also has a PVX page sets `pvx:` to their slug in `_data/pvx.yml`:
  their PVX records show on their artist page, and the two pages link each other.
- The homepage lists, counts and catalog range update themselves from these files.

Copy an existing file and edit the front matter to add a new one. Preview locally with
`jekyll serve`.

## Distribution (PVX)

Some Total also distributes the Pensamplivox (PVX) catalog. These are PVX
records, not Some Total releases, so they live apart from `_releases/` and
don't count toward the label's releases or catalog numbers.

- Each record is `_distribution/pvx/<name>.md`, with a page at
  `/distribution/pvx/<name>/`. `order:` sets its place in the lists; `artist:`
  is a slug from `_data/pvx.yml`. Use `undated: true` when the year is unknown,
  and `date_note:` for something like "Digital release".
- `_data/pvx.yml` holds the label and its artists (name, home town, Bandcamp,
  bio from pvxrecords.com).
- Each PVX artist has a page at `/distribution/pvx/<slug>/` (a one-line
  `distribution/pvx/<slug>/index.html` with `layout: pvx-artist`), showing
  their bio and records. `/distribution/pvx/` lists the artists and every
  record; the homepage's
  Distribution section shows them all.
- Cover art is in `images/pvx/`, copied from the pvxrecords.com repo.

## Playlists

Playlists are a hidden corner of the site: nothing on the public pages links
to them and search engines are asked to skip them, so only people who know the
address find them.

- `/playlists/` lists every playlist in one grid; each card names its band,
  linking to that band's page.
- `/playlists/<band>/` is a band's page: all of its playlists. It comes from
  `playlists/<band>/index.html` (`title:` is the band's name; `artist:` links
  to its label page in `_artists/`, for label bands). Anything written below
  the front matter shows at the top of the page.
- `/playlists/<band>/<name>/` is one playlist, from `_playlists/<band>/<name>.md`.
  The top of that file holds the title, year, cover art, an optional photo,
  credits and the track list; anything below the second `---` is the
  description. Audio isn't stored here: `audio:` says where the files are,
  either a folder under `audio_base` (set in `_config.yml`, the R2 bucket) or
  a full https:// address.

`/artists/` is only for label artists (the roster). A label artist's page also
shows any of its playlists marked `listed: true`.

To start a playlist from a folder of audio on your computer:

    node scripts/new-playlist.js ~/Music/basement-tapes --band "Old Band Name" --year 2017

That writes `_playlists/old-band-name/basement-tapes.md` with every track
listed (titles and lengths read from the files; lengths need ffmpeg
installed), and the band's page if it doesn't exist yet. For a label band use
`--artist least-best-beast` instead of `--band`. Add `--upload` to also copy
the audio to R2. Then fill in the description, photo and credits.

- Each track can have a `note:` and a `year:`, shown under its title.
- Put images in `images/playlists/`. `cover:` is the square art next to the
  player; `photo:` (with `photo_caption:`) sits beside the description.
- The player is `player.js`; its styles are at the end of `style.css`.
