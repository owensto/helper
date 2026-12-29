(() => {
  'use strict';
  const id = 'G-4NYGJ2BF32';
  const privacyBlocked = navigator.doNotTrack === '1' || !!navigator.globalPrivacyControl;
  const allowed = !privacyBlocked;

  function campaignTags(search) {
    const input = new URLSearchParams(search), out = new URLSearchParams(), params = {};
    for (const key of ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content']) {
      const value = input.get(key);
      if (value && /^[a-zA-Z0-9][a-zA-Z0-9._ -]{0,59}$/.test(value)) {
        out.set(key, value);
        params[key.replace('utm_', 'from_')] = value;
      }
    }
    return out.has('utm_source') ? { query: out.toString(), params } : null;
  }

  function safeReferrerOrigin() {
    if (!document.referrer) return '';
    try { return new URL(document.referrer).origin; } catch { return ''; }
  }

  window['ga-disable-' + id] = !allowed;
  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };

  function event(name, props = {}) {
    if (allowed) window.gtag('event', name, { ...props, page_location: location.origin + location.pathname, send_to: id });
  }
  window.castwardEvent = event;

  function pageEvent() {
    const kind = document.body.dataset.analyticsKind;
    if (kind === 'planner') event('plan_start');
    if (kind === 'trip' || kind === 'destination') event('trip_view');
    if (['article', 'habitat-guide'].includes(kind)) event('guide_view');
  }

  if (allowed) {
    const page = {
      page_location: location.origin + location.pathname,
      page_title: location.pathname,
      page_referrer: safeReferrerOrigin(),
    };
    const utm = campaignTags(location.search);
    window.gtag('js', new Date());
    window.gtag('config', id, {
      send_page_view: false,
      page_location: page.page_location,
      page_title: page.page_title,
      page_referrer: page.page_referrer,
      allow_google_signals: false,
      allow_ad_personalization_signals: false,
      cookie_expires: 15552000,
    });
    window.gtag('set', page);
    window.gtag('event', 'page_view', {
      ...page,
      ...(utm ? { page_location: page.page_location + '?' + utm.query } : {}),
      send_to: id,
    });
    if (utm) {
      window.gtag('event', 'campaign_landing', {
        ...utm.params,
        landing_page: location.pathname,
        send_to: id,
      });
    }
    const s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
    document.head.append(s);
    pageEvent();
  }

  document.addEventListener('click', (e) => {
    if (e.target.closest('[data-cookie-settings]') && location.pathname !== '/cookies/') {
      location.href = '/cookies/';
      return;
    }
    const a = e.target.closest('a[data-outbound]');
    if (a && a.dataset.outbound === 'operator') event('outbound_booking_click', { link_domain: new URL(a.href).hostname });
  });
  window.addEventListener('atlas:event', (e) => {
    if (e.detail.event === 'atlas_search') event('search');
    if (e.detail.event === 'plan_saved') event('plan_save');
  });
  let searchTimer;
  document.addEventListener('input', (e) => {
    if (['trip-search', 'destination-search'].includes(e.target.id)) {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(() => event('search'), 800);
    }
  });
  document.addEventListener('play', (e) => {
    if (e.target.tagName === 'VIDEO' && !e.target.autoplay) event('video_play', { video_title: e.target.getAttribute('aria-label') || 'Castward film' });
  }, true);

  const form = document.getElementById('contact-form');
  if (form) {
    let startedAt = Date.now(), requestId = crypto.randomUUID();
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      if (!form.reportValidity()) return;
      const status = document.getElementById('contact-status'), button = form.querySelector('[type=submit]');
      button.disabled = true;
      status.textContent = 'Send in progress…';
      try {
        const b = Object.fromEntries(new FormData(form));
        b.consent = form.elements.consent.checked;
        b.startedAt = startedAt;
        b.requestId = requestId;
        const r = await fetch('/api/contact', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(b) });
        const data = await r.json();
        if (!r.ok || !data.ok) throw Error(data.error || 'The message was not accepted.');
        status.textContent = 'Your message was accepted by our email provider. Thank you. This does not confirm a booking.';
        event('contact_submit', { topic: b.topic });
        form.reset();
        startedAt = Date.now();
        requestId = crypto.randomUUID();
      } catch (err) {
        status.textContent = err.message || 'The message was not sent. Please email contact@castward.app.';
      } finally {
        button.disabled = false;
      }
    });
  }
})();
