#!/usr/bin/env node
// Drafts a playlist page from a folder of audio files.
//
//   node scripts/new-playlist.js ~/Music/basement-tapes --artist least-best-beast
//
// Writes _playlists/<band>/<slug>.md with every track listed (title and length read
// from the files), starting as unlisted. Open it afterwards to add the
// description, year, photo and credits, and to tidy track titles.
//
// Options:
//   --slug basement-tapes      page address, /playlists/<band>/<slug>/ (default: folder name)
//   --title "Basement Tapes"   (default: from the folder name)
//   --artist least-best-beast  the band's short name, used for its folder and page
//   --band "Old Band Name"     or give the band's full name (short name made from it)
//   --year 2017
//   --audio <folder or URL>    where the audio lives (default: <band>/<slug>/ under
//                              audio_base in _config.yml)
//   --upload                   also upload the audio to the R2 bucket with
//                              Cloudflare's cf CLI (`npm install -g cf`, then
//                              `cf auth login` once)
//   --bucket sometotal-audio   R2 bucket name for --upload
//   --force                    overwrite an existing playlist file
//
// Track lengths need ffprobe (comes with ffmpeg: `brew install ffmpeg`).
// Without it the lengths are left blank and the player fills them in.
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const AUDIO = /\.(mp3|m4a|aac|wav|ogg|oga|opus|flac|webm)$/i;
const TYPES = { mp3: 'audio/mpeg', m4a: 'audio/mp4', aac: 'audio/aac', wav: 'audio/wav', ogg: 'audio/ogg',
  oga: 'audio/ogg', opus: 'audio/ogg', flac: 'audio/flac', webm: 'audio/webm' };
const COVER = /^(cover|folder|front)\.(jpe?g|png|webp)$/i;
const ROOT = path.join(__dirname, '..');

function parseArgs(argv) {
  const out = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (!a.startsWith('--')) { out._.push(a); continue; }
    const key = a.slice(2);
    if (['upload', 'force'].includes(key)) out[key] = true;
    else out[key] = argv[++i];
  }
  return out;
}

const slugify = (s) => s.toLowerCase().normalize('NFKD').replace(/[̀-ͯ]/g, '')
  .replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const titleCase = (s) => s.replace(/[-_]+/g, ' ').trim()
  .replace(/\b(lp|ep)\b/gi, (m) => m.toUpperCase()).replace(/\b\w/g, (c) => c.toUpperCase());
const byName = (a, b) => a.localeCompare(b, undefined, { numeric: true });
const q = (s) => JSON.stringify(String(s)); // a double-quoted YAML string

// "A01 Small Claims - Mix 261122.mp3" -> title "Small Claims", note "Mix 261122".
// (A title tag inside the file, when there is one, is used in place of the name.)
// A trailing date code like "260930" or "240912z" also moves into the note.
function fromFileName(file) {
  let title = file.replace(/\.[^.]+$/, '').replace(/^[A-Z]?\d+[\s._-]+/, '').replace(/_+/g, ' ').replace(/\s+/g, ' ').trim();
  const notes = [];
  const dash = title.lastIndexOf(' - ');
  if (dash > 0) { notes.push(title.slice(dash + 3)); title = title.slice(0, dash); }
  const code = title.match(/\s+(\d{6}z?|\d{4}-\d{4}z?|\d{4}-\d{2}-\d{2}[-\d]*)$/);
  if (code && code.index > 0) { notes.unshift(code[1]); title = title.slice(0, code.index); }
  return { title, note: notes.join(' ') };
}

let haveProbe = true;
function probe(file) {
  if (!haveProbe) return {};
  try {
    const json = execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration:format_tags=title',
      '-of', 'json', file], { encoding: 'utf8' });
    const f = JSON.parse(json).format || {};
    const tags = f.tags || {};
    return { seconds: Number(f.duration), title: tags.title || tags.TITLE };
  } catch (err) {
    if (err.code === 'ENOENT') {
      haveProbe = false;
      console.warn('ffprobe not found, so track lengths are left blank (brew install ffmpeg to fix).');
    }
    return {};
  }
}
function clock(s) {
  if (!isFinite(s) || s <= 0) return '';
  s = Math.round(s);
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
}

const args = parseArgs(process.argv.slice(2));
const dir = args._[0] && path.resolve(args._[0].replace(/^~(?=$|\/)/, process.env.HOME));
if (!dir || !fs.existsSync(dir) || !fs.statSync(dir).isDirectory()) {
  console.error('Usage: node scripts/new-playlist.js <folder of audio> [--artist slug | --band "Name"] [--year 2017]');
  process.exit(1);
}

const folder = path.basename(dir);
const slug = args.slug || slugify(folder);
// Pages are grouped by band: _playlists/<band>/<slug>.md -> /playlists/<band>/<slug>/
const group = args.artist || (args.band ? slugify(args.band) : '');
const out = path.join(ROOT, '_playlists', group, `${slug}.md`);
// An existing page is left alone (so your edits are safe) unless --force.
// With --upload, that means "just upload the audio for this page".
const writePage = !fs.existsSync(out) || args.force;
if (!writePage && !args.upload) {
  console.error(`${path.relative(process.cwd(), out)} already exists. Pick another --slug, or add --force to replace it.`);
  process.exit(1);
}

const files = fs.readdirSync(dir).filter((f) => !/^[._]/.test(f)).sort(byName);
const audioFiles = files.filter((f) => AUDIO.test(f));
if (!audioFiles.length) {
  console.error(`No audio files in ${dir}.`);
  process.exit(1);
}
const audio = args.audio || (group ? `${group}/${slug}/` : `${slug}/`);

if (writePage) writeDraft();
else console.log(`${path.relative(process.cwd(), out)} already exists; leaving it as is.`);
if (group) ensureBandPage();

// Each band gets a page listing its playlists: playlists/<band>/index.html.
function ensureBandPage() {
  const file = path.join(ROOT, 'playlists', group, 'index.html');
  if (fs.existsSync(file)) return;
  let name = args.band;
  const artistFile = args.artist && path.join(ROOT, '_artists', `${args.artist}.md`);
  const isLabelArtist = artistFile && fs.existsSync(artistFile);
  if (!name && isLabelArtist) {
    const m = fs.readFileSync(artistFile, 'utf8').match(/^title:\s*"?(.+?)"?\s*$/m);
    if (m) name = m[1];
  }
  name = name || titleCase(group);
  const lines = ['---', 'layout: playlist-band', `title: ${q(name)}`, `band: ${group}`];
  if (isLabelArtist) lines.push(`artist: ${args.artist}   # links to the label's artist page`);
  lines.push('---', '');
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, lines.join('\n'));
  console.log(`Wrote ${path.relative(process.cwd(), file)} (the band's playlist page).`);
}

function writeDraft() {
  // Cover art: cover.jpg / folder.jpg / front.png in the folder gets copied in.
  let cover;
  const coverFile = files.find((f) => COVER.test(f));
  if (coverFile) {
    const dest = path.join('images', 'playlists', `${slug}${path.extname(coverFile).toLowerCase()}`);
    fs.mkdirSync(path.join(ROOT, path.dirname(dest)), { recursive: true });
    fs.copyFileSync(path.join(dir, coverFile), path.join(ROOT, dest));
    cover = '/' + dest;
  }

  const tracks = audioFiles.map((f) => {
    const info = probe(path.join(dir, f));
    const named = fromFileName(info.title ? info.title + '.x' : f);
    return { file: f, title: named.title, note: named.note, time: clock(info.seconds) };
  });

  const lines = ['---', `title: ${q(args.title || titleCase(folder))}`];
  if (args.artist) lines.push(`artist: ${args.artist}`);
  else if (args.band) lines.push(`band: ${q(args.band)}`);
  else lines.push('# artist: least-best-beast   (or band: "Band Name")');
  lines.push(args.year ? `year: ${args.year}` : '# year: 2017');
  lines.push('listed: false        # true = show it on the site; false = only people with the link');
  lines.push('# summary: "One line, used in link previews"');
  lines.push(cover ? `cover: ${cover}` : '# cover: /images/playlists/' + slug + '.jpg');
  lines.push('# photo: /images/playlists/' + slug + '-band.jpg');
  lines.push('# photo_caption: "Who, where, when"');
  lines.push(`audio: ${q(audio)}`);
  lines.push('# credits:');
  lines.push('#   - { role: Recorded, who: "Someone, somewhere" }');
  lines.push('tracks:');
  for (const t of tracks) {
    const parts = [`file: ${q(t.file)}`, `title: ${q(t.title)}`];
    if (t.time) parts.push(`time: ${q(t.time)}`);
    if (t.note) parts.push(`note: ${q(t.note)}`);
    lines.push(`  - { ${parts.join(', ')} }`);
  }
  lines.push('---', 'A few words about where these came from.', '');

  fs.mkdirSync(path.dirname(out), { recursive: true });
  fs.writeFileSync(out, lines.join('\n'));
  console.log(`Wrote ${path.relative(process.cwd(), out)} (${tracks.length} tracks${cover ? ', with cover art' : ''}).`);
}

if (args.upload) {
  if (/^https?:/.test(audio)) {
    console.error('Not uploading: --audio is a full address, so the files already live somewhere else.');
    process.exit(1);
  }
  const bucket = args.bucket || 'sometotal-audio';
  for (const f of audioFiles) {
    const key = audio.replace(/\/?$/, '/') + f;
    console.log(`Uploading ${key}`);
    execFileSync('cf', ['r2', 'objects', 'put', key, '--bucket-name', bucket, '--file', path.join(dir, f),
      '--content-type', TYPES[path.extname(f).slice(1).toLowerCase()] || 'application/octet-stream', '-q'],
      { stdio: ['ignore', 'ignore', 'inherit'],
        env: { CLOUDFLARE_ACCOUNT_ID: '4492f4ae9901798c2196e63fb131ab3d', ...process.env } });
  }
} else if (!/^https?:/.test(audio)) {
  console.log(`Audio isn't uploaded yet. When the R2 bucket is ready, run this again with --upload,`);
  console.log(`or copy the files to the bucket under "${audio}".`);
}
