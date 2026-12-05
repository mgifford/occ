'use strict';
// Three-state theme control. The small inline boot script sets the initial theme
// before paint; this file wires the buttons and swaps SVG variants.
(function () {
  var KEY = 'occ-theme';
  var modes = ['system', 'light', 'dark'];
  var root = document.documentElement;
  var buttons = Array.prototype.slice.call(document.querySelectorAll('.theme-mode-btn'));
  var selector = document.querySelector('#theme-selector');
  var media = window.matchMedia('(prefers-color-scheme: dark)');

  function stored() {
    try {
      var value = localStorage.getItem(KEY);
      return modes.indexOf(value) !== -1 ? value : 'system';
    } catch (e) { return 'system'; }
  }
  function resolve(mode) {
    return mode === 'system' ? (media.matches ? 'dark' : 'light') : mode;
  }
  function swapImages(mode, theme) {
    var images = document.querySelectorAll('img[data-theme-default]');
    for (var i = 0; i < images.length; i++) {
      var img = images[i];
      var src = mode === 'system' ? img.getAttribute('data-theme-default')
        : (theme === 'dark' ? img.getAttribute('data-theme-dark') : img.getAttribute('data-theme-light'));
      if (src && img.getAttribute('src') !== src) img.setAttribute('src', src);
    }
  }
  function apply(mode) {
    var theme = resolve(mode);
    root.setAttribute('data-theme-mode', mode);
    root.setAttribute('data-theme', theme);
    for (var i = 0; i < buttons.length; i++) {
      buttons[i].setAttribute('aria-pressed', buttons[i].getAttribute('data-theme-value') === mode ? 'true' : 'false');
    }
    swapImages(mode, theme);
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', theme === 'dark' ? '#0b1417' : '#112f3b');
  }
  function save(mode) {
    try { localStorage.setItem(KEY, mode); } catch (e) {}
  }
  buttons.forEach(function (button) {
    button.addEventListener('click', function () {
      var mode = button.getAttribute('data-theme-value');
      save(mode);
      apply(mode);
    });
  });
  if (media.addEventListener) {
    media.addEventListener('change', function () {
      if (stored() === 'system') apply('system');
    });
  }
  if (selector) selector.hidden = false;
  apply(stored());
})();
