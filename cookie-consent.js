/* Cookie consent banner — self-injecting, theme-neutral (uses each site's CSS vars).
   Exposes window.CookieConsent = { allowed(), get(), open() }.
   GA4: reads <meta name="ga4-id" content="G-XXXX"> and loads gtag.js ONLY after "Accept all". */
(function () {
  var KEY = 'cookie-consent-v1';
  var VERSION = 1;

  function read() {
    try { return JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) { return null; }
  }

  function allowed() {
    var r = read();
    return !!(r && r.choice === 'all');
  }

  function gaId() {
    var m = document.querySelector('meta[name="ga4-id"]');
    return (m && m.content) ? m.content.trim() : '';
  }

  function loadGA() {
    var id = gaId();
    if (!id || window.__gaLoaded) return;
    window.__gaLoaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    window.gtag('config', id);
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(id);
    document.head.appendChild(s);
  }

  function save(choice) {
    var r = { choice: choice, ts: new Date().toISOString(), v: VERSION };
    try { localStorage.setItem(KEY, JSON.stringify(r)); } catch (e) {}
    try { window.dispatchEvent(new CustomEvent('consentchange', { detail: r })); } catch (e) {}
    if (choice === 'all') loadGA();
    hide();
  }

  var CSS = ''
    + '#cc-banner{position:fixed;left:0;right:0;bottom:0;z-index:2147483000;padding:14px;display:flex;justify-content:center;pointer-events:none;font-family:inherit;line-height:1.55}'
    + '#cc-banner[hidden]{display:none}'
    + '#cc-banner .cc-inner{pointer-events:auto;max-width:780px;width:100%;background:var(--card,#fff);background:var(--card,var(--panel,#fff));color:var(--ink,#1a1a1a);border:1px solid var(--line,#ddd);border-radius:12px;padding:16px 18px;box-shadow:0 8px 28px rgba(0,0,0,.22);font-size:14px}'
    + '#cc-banner .cc-title{font-weight:600;margin-bottom:4px;font-size:15px}'
    + '#cc-banner .cc-text{margin:0 0 12px;font-size:13.5px;opacity:.92}'
    + '#cc-banner .cc-text a{color:var(--accent,#185fa5);text-decoration:underline}'
    + '#cc-banner .cc-actions{display:flex;flex-wrap:wrap;gap:8px}'
    + '#cc-banner button{font:inherit;font-size:13.5px;padding:8px 14px;border-radius:8px;cursor:pointer}'
    + '#cc-banner .cc-accept{background:var(--accent,#185fa5);border:1px solid var(--accent,#185fa5);color:var(--bg,#fff);font-weight:600}'
    + '#cc-banner .cc-reject{background:transparent;border:1px solid var(--line,#c9c9c0);color:var(--ink,#1a1a1a)}'
    + '#cc-banner button:focus-visible,.cc-open-btn:focus-visible{outline:2px solid var(--accent,#185fa5);outline-offset:2px}'
    + '.cc-open-btn{background:none;border:0;padding:0;margin:0;font:inherit;color:inherit;text-decoration:underline;cursor:pointer}'
    + '@media(max-width:560px){#cc-banner{padding:10px}#cc-banner .cc-inner{padding:14px}#cc-banner .cc-actions button{flex:1 1 auto}}';

  function injectCss() {
    if (document.getElementById('cc-style')) return;
    var s = document.createElement('style');
    s.id = 'cc-style';
    s.textContent = CSS;
    (document.head || document.documentElement).appendChild(s);
  }

  function hide() {
    var b = document.getElementById('cc-banner');
    if (b) b.hidden = true;
  }

  function show() {
    injectCss();
    var b = document.getElementById('cc-banner');
    if (!b) {
      b = document.createElement('div');
      b.id = 'cc-banner';
      b.setAttribute('role', 'dialog');
      b.setAttribute('aria-label', 'Cookie consent');
      b.setAttribute('aria-live', 'polite');
      b.innerHTML = ''
        + '<div class="cc-inner">'
        + '<div class="cc-title">Cookies &amp; privacy</div>'
        + '<p class="cc-text">We use essential cookies to run this site. With your consent, we also use Google Analytics and partner cookies to measure traffic and show ads. You can change your choice at any time via &ldquo;Cookie settings&rdquo; in the footer. <a href="/privacy-policy/">Privacy Policy</a></p>'
        + '<div class="cc-actions">'
        + '<button type="button" class="cc-accept">Accept all</button>'
        + '<button type="button" class="cc-reject">Reject non-essential</button>'
        + '</div></div>';
      document.body.appendChild(b);
      b.querySelector('.cc-accept').addEventListener('click', function () { save('all'); });
      b.querySelector('.cc-reject').addEventListener('click', function () { save('essential'); });
    } else {
      b.hidden = false;
    }
    var acc = b.querySelector('.cc-accept');
    if (acc) { try { acc.focus({ preventScroll: true }); } catch (e) {} }
  }

  function addFooterButton() {
    if (document.querySelector('.cc-open-btn')) return;
    var host = document.querySelector('.legal-links') || document.querySelector('footer');
    if (!host) return;
    var sep = document.createElement('span');
    sep.textContent = ' \u00b7 ';
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'cc-open-btn';
    btn.textContent = 'Cookie settings';
    btn.addEventListener('click', show);
    host.appendChild(sep);
    host.appendChild(btn);
  }

  window.CookieConsent = { allowed: allowed, get: read, open: show };

  function init() {
    injectCss();
    addFooterButton();
    if (allowed()) loadGA();
    var r = read();
    if (!r || r.v !== VERSION) show();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
