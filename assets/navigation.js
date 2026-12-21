'use strict';
// Progressive enhancement for the global disclosure navigation. Before this
// runs, the group lists are visible and the JavaScript-only controls are hidden.
(function () {
  var nav = document.querySelector('nav[aria-label="Main navigation"]');
  if (!nav) return;
  var menuButton = nav.querySelector('.nav-menu-toggle');
  var menuList = document.getElementById('primary-navigation');
  if (!menuButton || !menuList) return;
  var themeSelector = document.getElementById('theme-selector');
  var groups = Array.prototype.slice.call(nav.querySelectorAll('.nav-group'));
  var narrow = window.matchMedia('(max-width: 1199px)');
  var lastFocused = null;

  function isNarrow() {
    return narrow.matches;
  }
  function expanded(button) {
    return button.getAttribute('aria-expanded') === 'true';
  }
  function groupToggle(group) {
    return group.querySelector('.nav-toggle');
  }
  function openGroup() {
    for (var i = 0; i < groups.length; i += 1) {
      var toggle = groupToggle(groups[i]);
      if (toggle && expanded(toggle)) return toggle;
    }
    return null;
  }
  function closeGroup(toggle) {
    if (toggle) toggle.setAttribute('aria-expanded', 'false');
  }
  function closeGroups(except) {
    for (var i = 0; i < groups.length; i += 1) {
      var toggle = groupToggle(groups[i]);
      if (toggle && toggle !== except) closeGroup(toggle);
    }
  }
  function menuIsOpen() {
    return expanded(menuButton);
  }
  function inExpandedMobilePanel(node) {
    return isNarrow() && menuIsOpen() && !!themeSelector && themeSelector.contains(node);
  }
  function setMenu(open) {
    menuButton.setAttribute('aria-expanded', open ? 'true' : 'false');
    menuButton.textContent = open ? 'Close menu' : 'Menu';
    nav.setAttribute('data-menu-open', open ? 'true' : 'false');
    if (!open) closeGroups();
  }

  menuButton.hidden = false;
  setMenu(false);
  groups.forEach(function (group) {
    var toggle = groupToggle(group);
    if (!toggle) return;
    toggle.hidden = false;
    toggle.addEventListener('click', function () {
      var wasOpen = expanded(toggle);
      closeGroups(toggle);
      toggle.setAttribute('aria-expanded', wasOpen ? 'false' : 'true');
    });
  });
  menuButton.addEventListener('click', function () {
    if (menuIsOpen()) {
      setMenu(false);
    } else {
      closeGroups();
      setMenu(true);
    }
  });
  document.addEventListener('keydown', function (event) {
    if (event.key !== 'Escape') return;
    var toggle = openGroup();
    if (toggle) {
      closeGroup(toggle);
      toggle.focus();
      event.preventDefault();
      return;
    }
    if (isNarrow() && menuIsOpen()) {
      var focusWasInside = nav.contains(document.activeElement) ||
        inExpandedMobilePanel(document.activeElement);
      setMenu(false);
      if (focusWasInside) menuButton.focus();
      event.preventDefault();
    }
  });
  document.addEventListener('pointerdown', function (event) {
    if (nav.contains(event.target) || inExpandedMobilePanel(event.target)) return;
    var focusWasInside = nav.contains(document.activeElement);
    if (openGroup()) closeGroups();
    if (isNarrow() && menuIsOpen()) {
      setMenu(false);
      if (focusWasInside) {
        window.setTimeout(function () {
          if (document.activeElement === document.body || nav.contains(document.activeElement)) {
            menuButton.focus();
          }
        }, 0);
      }
    }
  });
  document.addEventListener('focusin', function (event) {
    lastFocused = event.target;
    if (nav.contains(event.target)) return;
    if (inExpandedMobilePanel(event.target)) return;
    if (openGroup()) closeGroups();
    if (isNarrow() && menuIsOpen()) setMenu(false);
  });
  if (narrow.addEventListener) {
    narrow.addEventListener('change', function () {
      if (!isNarrow()) {
        // Desktop CSS shows the list regardless of the mobile toggle state.
        menuButton.setAttribute('aria-expanded', 'false');
        menuButton.textContent = 'Menu';
        nav.setAttribute('data-menu-open', 'false');
        if (document.activeElement === menuButton ||
            (document.activeElement === document.body && lastFocused === menuButton)) {
          var firstToggle = groupToggle(groups[0]);
          if (firstToggle) firstToggle.focus();
        }
        return;
      }
      var active = document.activeElement;
      var focusWasInside =
        (nav.contains(active) && active !== menuButton) ||
        (active === document.body && !!lastFocused &&
          (nav.contains(lastFocused) || !!themeSelector && themeSelector.contains(lastFocused)));
      closeGroups();
      setMenu(false);
      if (focusWasInside) menuButton.focus();
    });
  }
  nav.classList.add('nav--enhanced');
  nav.setAttribute('data-nav-enhanced', 'true');
})();
