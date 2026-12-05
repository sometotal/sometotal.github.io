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
