// Player for playlist pages (_layouts/playlist.html). The track list is
// already in the page, one <button data-src> per track; this wires up playback.
(function () {
  var deck = document.querySelector('.deck');
  if (!deck) return;
  var audio = deck.querySelector('audio');
  var buttons = Array.prototype.slice.call(deck.querySelectorAll('.pl-tracks button'));
  var playBtn = deck.querySelector('.play');
  var seek = deck.querySelector('.seek');
  var pos = deck.querySelector('.pos');
  var dur = deck.querySelector('.dur');
  var num = deck.querySelector('.now-num');
  var title = deck.querySelector('.now-title');
  if (!buttons.length) return;

  var current = 0;
  var dragging = false;

  function clock(s) {
    if (!isFinite(s)) return '0:00';
    s = Math.floor(s);
    return Math.floor(s / 60) + ':' + ('0' + (s % 60)).slice(-2);
  }
  function two(n) { return ('0' + n).slice(-2); }

  function load(i, play) {
    current = (i + buttons.length) % buttons.length;
    var b = buttons[current];
    audio.src = b.dataset.src;
    buttons.forEach(function (x, j) {
      x.parentNode.classList.toggle('playing', j === current);
      if (j === current) x.setAttribute('aria-current', 'true');
      else x.removeAttribute('aria-current');
    });
    num.textContent = two(current + 1);
    title.textContent = b.querySelector('.name').textContent;
    dur.textContent = b.querySelector('.time').textContent || '0:00';
    pos.textContent = '0:00';
    seek.value = 0;
    if (play) audio.play();
    if ('mediaSession' in navigator && window.MediaMetadata) {
      var meta = { title: title.textContent, artist: deck.dataset.artist, album: deck.dataset.album };
      if (deck.dataset.artwork) meta.artwork = [{ src: deck.dataset.artwork }];
      navigator.mediaSession.metadata = new MediaMetadata(meta);
    }
  }

  buttons.forEach(function (b, i) {
    b.addEventListener('click', function () {
      if (i === current && audio.src) { audio.paused ? audio.play() : audio.pause(); }
      else load(i, true);
    });
  });
  playBtn.addEventListener('click', function () {
    if (!audio.src) load(current, true);
    else if (audio.paused) audio.play();
    else audio.pause();
  });
  deck.querySelector('.prev').addEventListener('click', function () {
    // Like most players: Prev restarts the song unless you're near its start.
    if (audio.currentTime > 3) audio.currentTime = 0;
    else load(current - 1, true);
  });
  deck.querySelector('.next').addEventListener('click', function () { load(current + 1, true); });

  audio.addEventListener('play', function () { deck.classList.add('is-playing'); playBtn.setAttribute('aria-label', 'Pause'); });
  audio.addEventListener('pause', function () { deck.classList.remove('is-playing'); playBtn.setAttribute('aria-label', 'Play'); });
  audio.addEventListener('loadedmetadata', function () { dur.textContent = clock(audio.duration); });
  audio.addEventListener('timeupdate', function () {
    pos.textContent = clock(audio.currentTime);
    if (!dragging && audio.duration) seek.value = Math.round(audio.currentTime / audio.duration * 1000);
  });
  audio.addEventListener('ended', function () {
    if (current < buttons.length - 1) load(current + 1, true);
  });

  seek.addEventListener('input', function () {
    dragging = true;
    if (audio.duration) pos.textContent = clock(seek.value / 1000 * audio.duration);
  });
  seek.addEventListener('change', function () {
    dragging = false;
    if (audio.duration) audio.currentTime = seek.value / 1000 * audio.duration;
  });

  if ('mediaSession' in navigator) {
    navigator.mediaSession.setActionHandler('previoustrack', function () { load(current - 1, true); });
    navigator.mediaSession.setActionHandler('nexttrack', function () { load(current + 1, true); });
  }
})();
