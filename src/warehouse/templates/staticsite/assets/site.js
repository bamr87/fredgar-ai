/* Behaviour for the static mirror. Every page reads fully without this file. */
(function () {
  'use strict';
  var root = document.documentElement;
  // This file is <site>/assets/site.js, so the site root is one level up.
  var siteRoot = new URL('../', document.currentScript.src);
  var byId = function (id) {
    return document.getElementById(id);
  };
  var all = function (selector, scope) {
    return Array.prototype.slice.call((scope || document).querySelectorAll(selector));
  };

  // Theme: shares the app's storage key and light/dark/system rules.
  byId('theme-btn').addEventListener('click', function () {
    var current =
      root.getAttribute('data-theme') ||
      (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
    var next = current === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    try {
      localStorage.setItem('edgarTheme', next);
    } catch (e) {
      /* private mode: the choice lasts for this page only */
    }
  });

  // Mobile menu
  var menuBtn = byId('menu-btn');
  function setMenu(open) {
    byId('sidebar').classList.toggle('open', open);
    byId('scrim').classList.toggle('show', open);
    menuBtn.setAttribute('aria-expanded', String(open));
  }
  menuBtn.addEventListener('click', function () {
    setMenu(true);
    byId('sidebar').querySelector('a').focus();
  });
  byId('scrim').addEventListener('click', function () {
    setMenu(false);
  });
  byId('sidebar').addEventListener('click', function (e) {
    if (e.target.closest('a')) setMenu(false);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && byId('sidebar').classList.contains('open')) {
      setMenu(false);
      menuBtn.focus();
    }
  });

  // Company search (the app's CompanySearch, over the list in companies.js)
  var input = byId('site-search');
  var panel = byId('site-search-results');
  var active = 0;
  function el(tag, className, text) {
    var node = document.createElement(tag);
    node.className = className;
    if (text) node.textContent = text;
    return node;
  }
  function closeSearch() {
    panel.hidden = true;
    input.setAttribute('aria-expanded', 'false');
    input.removeAttribute('aria-activedescendant');
  }
  function highlight(index) {
    var items = all('.combo-item', panel);
    if (!items.length) return;
    active = Math.max(0, Math.min(index, items.length - 1));
    items.forEach(function (item, i) {
      item.classList.toggle('active', i === active);
      item.setAttribute('aria-selected', String(i === active));
    });
    input.setAttribute('aria-activedescendant', items[active].id);
    items[active].scrollIntoView({ block: 'nearest' });
  }
  function search() {
    var q = input.value.trim().toLowerCase();
    if (!q) return closeSearch();
    var rank = function (c) {
      var ticker = c.ticker.toLowerCase();
      var name = c.name.toLowerCase();
      if (ticker === q) return 0;
      if (ticker.indexOf(q) === 0 || name.indexOf(q) === 0) return 1;
      return (name + ' ' + ticker + ' ' + c.cik).indexOf(q) !== -1 ? 2 : -1;
    };
    var hits = (window.FREDGAR_COMPANIES || [])
      .filter(function (c) {
        return rank(c) >= 0;
      })
      .sort(function (a, b) {
        return rank(a) - rank(b);
      })
      .slice(0, 8);
    panel.textContent = '';
    hits.forEach(function (c, i) {
      var item = el('a', 'combo-item');
      item.id = 'site-search-' + i;
      item.href = new URL(c.href, siteRoot).href;
      item.tabIndex = -1;
      item.setAttribute('role', 'option');
      item.appendChild(el('div', 'brand-mark', (c.ticker || c.name).slice(0, 2).toUpperCase()));
      var body = el('div', 'grow');
      body.appendChild(el('div', 'truncate name', c.name));
      var meta = [c.ticker, 'CIK ' + c.cik, c.sic_description].filter(Boolean).join(' · ');
      body.appendChild(el('div', 'caption truncate', meta));
      item.appendChild(body);
      panel.appendChild(item);
    });
    if (!hits.length) {
      panel.appendChild(el('div', 'combo-empty', 'No companies match “' + input.value + '”.'));
    }
    panel.hidden = false;
    input.setAttribute('aria-expanded', 'true');
    highlight(0);
  }
  input.addEventListener('input', search);
  input.addEventListener('focus', search);
  input.addEventListener('keydown', function (e) {
    var items = all('.combo-item', panel);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      highlight(active + (e.key === 'ArrowDown' ? 1 : -1));
    } else if (e.key === 'Enter' && !panel.hidden && items[active]) {
      items[active].click();
    } else if (e.key === 'Escape' || e.key === 'Tab') {
      closeSearch();
    }
  });
  document.addEventListener('mousedown', function (e) {
    if (!e.target.closest('.topbar-search')) closeSearch();
  });
  document.addEventListener('keydown', function (e) {
    if (!(e.metaKey || e.ctrlKey) || e.key.toLowerCase() !== 'k') return;
    if (/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)) return;
    e.preventDefault();
    input.focus();
  });

  // Company tabs. A hash may name a tab or anything inside one (#statements).
  var tablist = byId('company-tabs');
  if (tablist) {
    var tabs = all('.tab', tablist);
    var panels = tabs.map(function (tab) {
      return byId(tab.hash.slice(1));
    });
    tablist.setAttribute('role', 'tablist');
    tabs.forEach(function (tab, i) {
      tab.setAttribute('role', 'tab');
      tab.setAttribute('aria-controls', panels[i].id);
      panels[i].setAttribute('role', 'tabpanel');
    });
    var showTab = function (index) {
      tabs.forEach(function (tab, i) {
        tab.classList.toggle('active', i === index);
        tab.setAttribute('aria-selected', String(i === index));
        tab.tabIndex = i === index ? 0 : -1;
        panels[i].hidden = i !== index;
      });
    };
    var openTab = function (index) {
      showTab(index);
      history.replaceState(null, '', tabs[index].hash);
    };
    var showHash = function () {
      var target = location.hash.length > 1 && byId(location.hash.slice(1));
      var index = target ? panels.indexOf(target.closest('.panel')) : 0;
      if (index < 0) return;
      showTab(index);
      if (target && target !== panels[index]) target.scrollIntoView();
    };
    tablist.addEventListener('click', function (e) {
      var tab = e.target.closest('.tab');
      if (!tab) return;
      e.preventDefault();
      openTab(tabs.indexOf(tab));
    });
    tablist.addEventListener('keydown', function (e) {
      var i = tabs.indexOf(document.activeElement);
      var next = {
        ArrowRight: (i + 1) % tabs.length,
        ArrowLeft: (i - 1 + tabs.length) % tabs.length,
        Home: 0,
        End: tabs.length - 1,
      }[e.key];
      if (i < 0 || next === undefined) return;
      e.preventDefault();
      openTab(next);
      tabs[next].focus();
    });
    window.addEventListener('hashchange', showHash);
    showHash();
  }

  // Landing: filter the company table
  var filter = byId('q');
  if (filter) {
    filter.addEventListener('input', function () {
      var v = filter.value.trim().toLowerCase();
      var shown = 0;
      all('#companies tbody tr').forEach(function (row) {
        var hit = !v || row.getAttribute('data-text').indexOf(v) !== -1;
        row.hidden = !hit;
        if (hit) shown++;
      });
      byId('empty').hidden = shown > 0;
    });
  }

  // Landing: one example card at a time, chosen by its button
  var pills = all('#demo-pills .pill');
  if (pills.length) {
    var cards = all('#demo-cards .example-card');
    var activate = function (idx) {
      pills.forEach(function (pill) {
        var on = pill.getAttribute('data-idx') === idx;
        pill.classList.toggle('active', on);
        pill.setAttribute('aria-pressed', String(on));
      });
      cards.forEach(function (card) {
        card.classList.toggle('active', card.getAttribute('data-idx') === idx);
      });
    };
    pills.forEach(function (pill) {
      pill.addEventListener('click', function () {
        activate(pill.getAttribute('data-idx'));
      });
    });
    byId('demo-q').addEventListener('input', function (e) {
      var v = e.target.value.trim().toLowerCase();
      var hits = pills.filter(function (pill) {
        pill.hidden = !!v && pill.getAttribute('data-search').indexOf(v) === -1;
        return !pill.hidden;
      });
      var current = hits.filter(function (pill) {
        return pill.classList.contains('active');
      })[0];
      activate(hits.length ? (current || hits[0]).getAttribute('data-idx') : null);
      byId('demo-empty').hidden = hits.length > 0;
    });
  }

  // Copy a table as TSV; data-copy holds the raw value behind a compact one.
  window.copyTable = function (id) {
    var tsv = all('tr', byId(id))
      .map(function (row) {
        return all('th,td', row)
          .map(function (cell) {
            var raw = cell.getAttribute('data-copy');
            return (raw !== null ? raw : cell.innerText).trim().replace(/\s+/g, ' ');
          })
          .join('\t');
      })
      .join('\n');
    navigator.clipboard.writeText(tsv).then(function () {
      var button = document.querySelector('[data-copy-for="' + id + '"]');
      var label = button.textContent;
      button.textContent = '✓ Copied';
      setTimeout(function () {
        button.textContent = label;
      }, 1400);
    });
  };
})();
