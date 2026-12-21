'use strict';
// Progressive enhancement for the global disclosure navigation. Before this
// runs, the group lists are visible and the JavaScript-only controls are hidden.
(function () {
  var nav = document.querySelector('nav[aria-label="Main navigation"]');
  if (!nav) return;
  var menuButton = nav.querySelector('.nav-menu-toggle');
  var menuList = document.getElementById('primary-navigation');
  var searchLink = nav.querySelector('.nav-search');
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
  function themeContains(node) {
    return !!themeSelector && !!node && themeSelector.contains(node);
  }
  function inExpandedMobilePanel(node) {
    return isNarrow() && menuIsOpen() && themeContains(node);
  }
  function visible(element) {
    return !!element && element.getClientRects().length > 0 &&
      getComputedStyle(element).visibility !== 'hidden';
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
      var group = toggle.parentElement;
      var focusInGroup = !!group && group.contains(document.activeElement);
      closeGroup(toggle);
      if (focusInGroup) toggle.focus();
      event.preventDefault();
      return;
    }
    if (isNarrow() && menuIsOpen()) {
      var active = document.activeElement;
      var focusBecomesHidden = menuList.contains(active) || themeContains(active);
      setMenu(false);
      if (focusBecomesHidden) menuButton.focus();
      event.preventDefault();
    }
  });
  document.addEventListener('pointerdown', function (event) {
    if (nav.contains(event.target) || inExpandedMobilePanel(event.target)) return;
    var toggle = openGroup();
    var focusInGroup = !!toggle && !!toggle.parentElement &&
      toggle.parentElement.contains(document.activeElement);
    if (toggle) closeGroup(toggle);
    if (focusInGroup) toggle.focus();
    if (isNarrow() && menuIsOpen()) {
      var focusWillBeHidden = menuList.contains(document.activeElement) || themeContains(document.activeElement);
      setMenu(false);
      if (focusWillBeHidden) {
        window.setTimeout(function () {
          if (document.activeElement === document.body || !visible(document.activeElement)) {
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
      var active = document.activeElement;
      if (!isNarrow()) {
        // Desktop CSS shows the list regardless of the mobile toggle state.
        menuButton.setAttribute('aria-expanded', 'false');
        menuButton.textContent = 'Menu';
        nav.setAttribute('data-menu-open', 'false');
        if (active === menuButton ||
            (active === document.body && lastFocused === menuButton)) {
          var firstToggle = groupToggle(groups[0]);
          if (firstToggle) firstToggle.focus();
          else if (searchLink) searchLink.focus();
        }
        return;
      }
      // Moving to the compact layout hides the list and the theme controls.
      // Keep an in-navigation focus target visible by opening the menu instead
      // of moving focus unnecessarily. Search remains visible either way.
      var retainedFocus = active;
      if (active === document.body && lastFocused &&
          (menuList.contains(lastFocused) || themeContains(lastFocused))) {
        retainedFocus = lastFocused;
      }
      if (retainedFocus && (menuList.contains(retainedFocus) || themeContains(retainedFocus))) {
        setMenu(true);
        if (document.activeElement !== retainedFocus) retainedFocus.focus();
        return;
      }
      closeGroups();
      setMenu(false);
      if (retainedFocus && retainedFocus !== menuButton && !visible(retainedFocus)) {
        menuButton.focus();
      }
    });
  }
  nav.classList.add('nav--enhanced');
  nav.setAttribute('data-nav-enhanced', 'true');
})();
