/* Basic Consent Mode: no Google tags before a current, explicit statistics consent. */
(function () {
  'use strict';
  const KEY = 'spondylus-consent';
  const VERSION = 1;
  const DAYS = 180;
  const TTL = DAYS * 24 * 60 * 60 * 1000;
  const DENIED = { analytics_storage: 'denied', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' };

  function parseRecord(raw, now) {
    try {
      const record = JSON.parse(raw);
      if (!record || record.version !== VERSION || typeof record.analytics !== 'boolean'
        || !Number.isSafeInteger(record.savedAt) || !Number.isSafeInteger(record.expiresAt)
        || record.savedAt > now || record.expiresAt <= now
        || record.expiresAt - record.savedAt !== TTL) return null;
      return { version: VERSION, savedAt: record.savedAt, expiresAt: record.expiresAt, analytics: record.analytics };
    } catch (_) { return null; }
  }

  function createController(win, doc, config) {
    const now = () => win.Date.now();
    const banner = doc.getElementById('cookies');
    if (!banner) return null;
    const find = selector => banner.querySelector(selector);
    const details = find('[data-consent-details]');
    const choice = find('[data-consent-analytics]');
    const customize = find('[data-consent-settings]');
    const close = find('[data-consent-close]');
    const status = find('[data-consent-status]');
    const previewNote = find('[data-consent-preview]');
    const localPreview = config.preview === true || !!doc.body.dataset.podglad
      || /^\/new(?:\/|$)/.test(win.location.pathname)
      || !['spondylus.pl', 'www.spondylus.pl'].includes(win.location.hostname);
    const storageKey = localPreview ? KEY + '-preview' : KEY;
    let active = null;
    let loaded = false;
    let expiryTimer = null;
    let previousFocus = null;

    const read = () => {
      try { return parseRecord(win.localStorage.getItem(storageKey), now()); } catch (_) { return null; }
    };
    const removeStored = () => { try { win.localStorage.removeItem(storageKey); } catch (_) {} };
    const isCurrent = () => active && parseRecord(JSON.stringify(active), now());
    const analyticsAllowed = () => !localPreview && !!isCurrent()?.analytics;
    const notify = text => { status.textContent = text; status.hidden = !text; };
    const withoutQuery = value => {
      try { const url = new URL(value); return /^https?:$/.test(url.protocol) ? url.origin + url.pathname : ''; } catch (_) { return ''; }
    };

    function cleanCookies() {
      if (localPreview) return; // /new shares the production origin; preview choices must not change its cookies.
      const names = doc.cookie.split(';').map(part => part.trim().split('=')[0])
        .filter(name => /^(?:_ga(?:_|$)|_gid$|_gat(?:_|$)|_gac_|_gcl_)/.test(name));
      const host = win.location.hostname;
      const domains = new Set(['', host, '.' + host]);
      if (host === 'www.spondylus.pl') { domains.add('spondylus.pl'); domains.add('.spondylus.pl'); }
      const paths = new Set(['/']);
      const pieces = win.location.pathname.split('/').filter(Boolean);
      pieces.forEach((_, i) => { paths.add('/' + pieces.slice(0, i + 1).join('/')); paths.add('/' + pieces.slice(0, i + 1).join('/') + '/'); });
      names.forEach(name => domains.forEach(domain => paths.forEach(path => {
        doc.cookie = name + '=; Max-Age=0; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=' + path
          + (domain ? '; domain=' + domain : '') + '; SameSite=Lax' + (win.location.protocol === 'https:' ? '; Secure' : '');
      })));
    }

    function appendScript(id, url) {
      if (doc.getElementById(id)) return;
      const script = doc.createElement('script');
      script.id = id;
      script.async = true;
      script.src = url;
      script.setAttribute('data-consent-tag', 'analytics');
      doc.head.appendChild(script);
    }

    function loadAnalytics() {
      if (loaded || !analyticsAllowed()) return;
      if (!/^G-[A-Z0-9]+$/.test(config.ga4) || !/^GTM-[A-Z0-9]+$/.test(config.gtm)) return;
      loaded = true;
      win['ga-disable-' + config.ga4] = false;
      win.dataLayer = win.dataLayer || [];
      win.gtag = function () { win.dataLayer.push(arguments); };
      // These commands are queued only after a valid statistics choice; advertising stays denied.
      win.gtag('consent', 'default', { ...DENIED });
      win.gtag('consent', 'update', { ...DENIED, analytics_storage: 'granted' });
      win.gtag('js', new win.Date());
      win.gtag('config', config.ga4, {
        cookie_expires: Math.min(TTL / 1000, Math.max(1, Math.floor((active.expiresAt - now()) / 1000))),
        cookie_update: false,
        allow_google_signals: false,
        allow_ad_personalization_signals: false,
        page_location: withoutQuery(win.location.href),
        page_referrer: withoutQuery(doc.referrer)
      });
      appendScript('spondylus-google-analytics', 'https://www.googletagmanager.com/gtag/js?id=' + config.ga4);
      // Public container reviewed on 2026-12-02: statistics events only. Re-audit before changing its tags.
      win.dataLayer.push({ 'gtm.start': now(), event: 'gtm.js' });
      appendScript('spondylus-google-tag-manager', 'https://www.googletagmanager.com/gtm.js?id=' + config.gtm);
    }

    function stopAnalytics() {
      const needsReload = loaded;
      win['ga-disable-' + config.ga4] = true;
      loaded = false;
      if (needsReload && typeof win.gtag === 'function') win.gtag('consent', 'update', { ...DENIED });
      doc.querySelectorAll('[data-consent-tag]').forEach(script => script.remove());
      cleanCookies();
      // Removing script elements cannot undo listeners/timers already installed by a vendor.
      if (needsReload) { notify('Statystyki wyłączone. Odświeżamy stronę, aby zakończyć działanie wcześniej załadowanych narzędzi.'); win.location.reload(); }
      return needsReload;
    }

    function setDetails(open) {
      details.hidden = !open;
      customize.setAttribute('aria-expanded', String(open));
    }

    function show(custom, focus) {
      previousFocus = doc.activeElement;
      choice.checked = !!isCurrent()?.analytics;
      close.hidden = !isCurrent();
      setDetails(custom);
      notify('');
      banner.hidden = false;
      if (focus) find('[data-consent-title]').focus();
    }

    function hide() {
      banner.hidden = true;
      if (previousFocus?.isConnected) previousFocus.focus();
      previousFocus = null;
    }

    function scheduleExpiry() {
      if (expiryTimer !== null) win.clearTimeout(expiryTimer);
      if (active) expiryTimer = win.setTimeout(checkExpiry, Math.max(1, Math.min(active.expiresAt - now(), 2147483647)));
    }

    function checkExpiry() {
      if (active && !isCurrent()) {
        active = null;
        removeStored();
        if (!stopAnalytics()) show(false, false);
      } else scheduleExpiry();
    }

    function save(analytics) {
      const timestamp = now();
      active = { version: VERSION, savedAt: timestamp, expiresAt: timestamp + TTL, analytics: analytics === true };
      let persisted = true;
      try { win.localStorage.setItem(storageKey, JSON.stringify(active)); } catch (_) { persisted = false; }
      scheduleExpiry();
      if (!active.analytics && stopAnalytics()) return;
      if (active.analytics) loadAnalytics();
      if (persisted) hide();
      else { close.hidden = false; notify('Wybór obowiązuje na tej stronie. Przeglądarka nie pozwala go zapisać — przy kolejnej wizycie zapytamy ponownie.'); }
    }

    find('[data-consent-accept]').addEventListener('click', () => save(true));
    find('[data-consent-reject]').addEventListener('click', () => save(false));
    find('[data-consent-save]').addEventListener('click', () => save(choice.checked));
    customize.addEventListener('click', () => setDetails(details.hidden));
    close.addEventListener('click', hide);
    doc.querySelectorAll('[data-cookies-open]').forEach(button => button.addEventListener('click', () => show(true, true)));
    banner.addEventListener('keydown', event => { if (event.key === 'Escape' && isCurrent()) hide(); });
    doc.addEventListener('visibilitychange', checkExpiry);
    win.addEventListener('storage', event => {
      if (event.key !== storageKey && event.key !== null) return;
      active = read();
      scheduleExpiry();
      if (!active?.analytics && stopAnalytics()) return;
      if (active?.analytics) loadAnalytics();
      if (active) hide(); else show(false, false);
    });

    // Legacy yes/no choices did not include this policy version or expiry and are not migrated.
    if (!localPreview) { try { win.localStorage.removeItem('spondylus-cookies'); } catch (_) {} }
    active = read();
    if (!active) removeStored();
    previewNote.hidden = !localPreview;
    if (active?.analytics) loadAnalytics(); else stopAnalytics();
    if (!active) show(false, false);
    scheduleExpiry();

    return {
      isAnalyticsAllowed: analyticsAllowed,
      track: function (name, parameters) {
        // Existing form event only; actions performed before consent are never queued for later replay.
        if (!analyticsAllowed() || !loaded || typeof win.gtag !== 'function') return false;
        win.gtag('event', name, parameters);
        return true;
      }
    };
  }

  // The same controller is exercised by local tests with an inert DOM and no network.
  if (typeof module === 'object' && module.exports) {
    module.exports = { createController, parseRecord, KEY, VERSION, TTL };
    return;
  }
  const node = document.getElementById('consent-config');
  if (!node) return;
  try { window.SpondylusConsent = createController(window, document, JSON.parse(node.textContent)); } catch (_) {
    // Fail closed: no optional vendor is loaded when configuration or setup cannot be read.
    const banner = document.getElementById('cookies');
    if (banner) banner.hidden = false;
  }
})();
