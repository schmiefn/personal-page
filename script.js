/* Renders the page from content/site.json + content/<lang>.json.
   To change text or add entries, edit the JSON files – no code changes needed. */
(function () {
  'use strict';

  var LANGS = ['en', 'de'];
  var root = document.documentElement;
  var site = null;
  var cache = {};

  /* ---------- helpers ---------- */
  function esc(t) {
    return String(t).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  // Resolve "link:key" to the URL defined in site.json; allow only safe schemes.
  function url(u) {
    if (u.indexOf('link:') === 0) {
      var l = site.links[u.slice(5)];
      u = l ? l.url : '#';
    }
    return /^(https?:|mailto:|#|assets\/|content\/)/.test(u) ? u : '#';
  }
  function linkAttrs(u) {
    return /^https?:/.test(u) ? ' target="_blank" rel="noopener"' : '';
  }

  // Tiny inline markup: **bold**, *italic*, [text](url)
  function md(text) {
    return esc(text)
      .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, function (_, t, u) {
        var href = url(u.replace(/&amp;/g, '&'));
        return '<a href="' + esc(href) + '"' + linkAttrs(href) + '>' + t + '</a>';
      })
      .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
      .replace(/\*([^*]+)\*/g, '<em>$1</em>');
  }

  function pills(tags, small) {
    if (!tags || !tags.length) return '';
    return '<ul class="pills">' + tags.map(function (t) {
      var o = typeof t === 'string' ? { text: t } : t;
      var cls = 'pill' + (small ? ' pill-sm' : '') + (o.highlight ? ' pill-live' : '');
      return '<li class="' + cls + '">' + esc(o.text) + '</li>';
    }).join('') + '</ul>';
  }

  function linkPills(keys, labels, large) {
    return '<ul class="pills' + (large ? ' hero-links' : '') + '">' + keys.map(function (k) {
      var l = site.links[k];
      if (!l) return '';
      var u = url(l.url);
      return '<li><a class="pill pill-link' + (large ? ' pill-lg' : '') + '" href="' + esc(u) + '"' +
        linkAttrs(u) + '>' + esc(labels[k] || k) + '</a></li>';
    }).join('') + '</ul>';
  }

  /* ---------- section renderers ---------- */
  var renderers = {
    text: function (s) {
      return '<div class="card">' + (s.paragraphs || []).map(function (p) {
        return '<p>' + md(p) + '</p>';
      }).join('') + '</div>';
    },

    publications: function (s) {
      var items = (s.items || []).map(function (p) {
        return '<li class="card pub"><div class="pub-year">' + esc(p.year) + '</div><div>' +
          (p.image ? '<img class="pub-thumb" src="' + esc(p.image) + '" alt="' + esc(p.imageAlt || '') + '" loading="lazy">' : '') +
          '<h3>' + md(p.title) + '</h3>' +
          (p.authors ? '<p class="authors">' + md(p.authors) + '</p>' : '') +
          (p.venue ? '<p class="venue">' + md(p.venue) + '</p>' : '') +
          (p.note ? '<p class="pub-note">' + md(p.note) + '</p>' : '') +
          pills(p.tags, true) +
          (p.links && p.links.length ? '<p class="links">' + p.links.map(function (l) {
            var u = url(l.url);
            return '<a class="link" href="' + esc(u) + '"' + linkAttrs(u) + '>' + esc(l.label) + '</a>';
          }).join(' · ') + '</p>' : '') +
          '</div></li>';
      }).join('');
      return '<ol class="pubs">' + items + '</ol>' +
        (s.footnote ? '<p class="muted">' + md(s.footnote) + '</p>' : '');
    },

    timeline: function (s) {
      return '<ol class="timeline">' + (s.items || []).map(function (i) {
        return '<li class="card tl"><div class="tl-date">' + esc(i.date) + '</div><div>' +
          '<h3>' + md(i.title) + '</h3>' +
          (i.subtitle ? '<p class="where">' + md(i.subtitle) + '</p>' : '') +
          (i.text ? '<p>' + md(i.text) + '</p>' : '') +
          (i.bullets && i.bullets.length ? '<ul class="bullets">' + i.bullets.map(function (b) {
            return '<li>' + md(b) + '</li>';
          }).join('') + '</ul>' : '') +
          pills(i.tags, true) +
          '</div></li>';
      }).join('') + '</ol>';
    },

    news: function (s) {
      return '<ul class="news card">' + (s.items || []).map(function (n) {
        return '<li><span class="pill pill-sm news-date">' + esc(n.date) + '</span><p>' + md(n.text) + '</p></li>';
      }).join('') + '</ul>';
    },

    skills: function (s) {
      return '<div class="grid">' + (s.groups || []).map(function (g) {
        return '<article class="card"><h3>' + esc(g.title) + '</h3>' + pills(g.tags, false) + '</article>';
      }).join('') + '</div>';
    },

    contact: function (s, c) {
      return '<div class="card contact"><div><h3>' + esc(s.name || '') + '</h3><p>' +
        (s.address || []).map(esc).join('<br>') + '</p></div>' +
        linkPills(s.links || [], c.ui.linkLabels, false) + '</div>';
    }
  };

  /* ---------- page rendering ---------- */
  function render(c, lang) {
    root.setAttribute('lang', lang);
    document.title = c.meta.title;
    var d = document.querySelector('meta[name="description"]');
    if (d) d.setAttribute('content', c.meta.description);

    // nav
    document.getElementById('nav-links').innerHTML = c.sections.map(function (s) {
      return '<li><a href="#' + esc(s.id) + '">' + esc(s.nav || s.title) + '</a></li>';
    }).join('');

    // hero
    var h = c.hero;
    document.getElementById('hero').innerHTML =
      '<div class="hero-text">' +
        '<span class="pill pill-accent">' + esc(h.badge) + '</span>' +
        '<h1>' + esc(c.ui.greeting) + ' <span class="grad">' + esc(site.name) + '</span></h1>' +
        '<p class="lead">' + md(h.intro) + '</p>' +
        linkPills(h.links || [], c.ui.linkLabels, true) +
        '<div class="actions">' + (h.buttons || []).map(function (b) {
          return '<a class="btn btn-' + esc(b.style || 'ghost') + '" href="' + esc(url(b.target)) + '">' + esc(b.label) + '</a>';
        }).join('') + '</div>' +
      '</div>' +
      '<div class="hero-photo"><img src="' + esc(site.photo) + '" alt="' + esc(h.photoAlt || site.name) + '" width="220" height="220"></div>';
    var img = document.querySelector('.hero-photo img');
    img.addEventListener('error', function () {
      img.outerHTML = '<div class="photo-placeholder" aria-hidden="true">' +
        esc(site.name.split(' ').map(function (w) { return w[0]; }).join('')) + '</div>';
    });

    // sections
    document.getElementById('sections').innerHTML = c.sections.map(function (s) {
      var r = renderers[s.type];
      return '<section id="' + esc(s.id) + '"><h2><span class="pill pill-accent">' + esc(s.title) + '</span></h2>' +
        (r ? r(s, c) : '') + '</section>';
    }).join('');

    // footer
    document.getElementById('footer-name').textContent = site.name;
    document.getElementById('footer-text').textContent = c.ui.footer;
    document.getElementById('year').textContent = new Date().getFullYear();

    // language switch state
    Array.prototype.forEach.call(document.querySelectorAll('.lang button'), function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-lang') === lang ? 'true' : 'false');
    });
  }

  function load(file) {
    if (cache[file]) return Promise.resolve(cache[file]);
    return fetch('content/' + file + '.json').then(function (r) {
      if (!r.ok) throw new Error(file + '.json: HTTP ' + r.status);
      return r.json();
    }).then(function (j) { return (cache[file] = j); });
  }

  function show(lang, keepScroll) {
    return Promise.all([load('site'), load(lang)]).then(function (res) {
      site = res[0];
      var y = window.scrollY;
      render(res[1], lang);
      try { localStorage.setItem('lang', lang); } catch (e) {}
      if (keepScroll) window.scrollTo(0, y);
      else if (location.hash) {
        var el = document.getElementById(location.hash.slice(1));
        if (el) el.scrollIntoView();
      }
    }).catch(function (err) {
      document.getElementById('sections').innerHTML =
        '<div class="card"><p><strong>Could not load content.</strong> ' + esc(err.message) +
        '</p><p>If you opened index.html directly from disk, start a local server instead ' +
        '(e.g. <code>python -m http.server</code>) or view the page via GitHub Pages.</p></div>';
    });
  }

  function initialLang() {
    var q = new URLSearchParams(location.search).get('lang');
    if (LANGS.indexOf(q) > -1) return q;
    try {
      var s = localStorage.getItem('lang');
      if (LANGS.indexOf(s) > -1) return s;
    } catch (e) {}
    return 'en'; // English is the default
  }

  /* ---------- optional alternative stylesheet: ?theme=alt ---------- */
  if (new URLSearchParams(location.search).get('theme') === 'alt') {
    var alt = document.createElement('link');
    alt.rel = 'stylesheet';
    alt.href = 'style-alt.css';
    document.head.appendChild(alt);
  }

  /* ---------- theme ---------- */
  var saved = null;
  try { saved = localStorage.getItem('theme'); } catch (e) {}
  var dark = saved ? saved === 'dark' : window.matchMedia('(prefers-color-scheme: dark)').matches;
  root.setAttribute('data-theme', dark ? 'dark' : 'light');
  document.getElementById('theme').addEventListener('click', function () {
    var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    try { localStorage.setItem('theme', next); } catch (e) {}
  });

  /* ---------- language switch ---------- */
  Array.prototype.forEach.call(document.querySelectorAll('.lang button'), function (b) {
    b.addEventListener('click', function () { show(b.getAttribute('data-lang'), true); });
  });

  show(initialLang(), false);
})();
