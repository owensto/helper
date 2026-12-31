(function startBeacon() {
  var w = window,
    d = document,
    l = location,
    n = navigator;
  if (d.prerendering) {
    d.addEventListener("prerenderingchange", startBeacon, {once: true});
    return;
  }
  var h = l.hostname.toLowerCase(),
    q = new URLSearchParams(l.search),
    T = q.get("__track_test") === "1";
  if (
    !T &&
    (n.webdriver || h === "localhost" || h === "127.0.0.1" || h.endsWith(".vercel.app"))
  )
    return;
  var E = "https://mediaatl.as/clicks/api/track",
    S = "castward.app",
    K = "ma_src",
    AT = "mediaatlas08-20";
  function CK() {
    try {
      d.cookie =
        "ma_h=1; Path=/; Max-Age=86400; SameSite=Lax" +
        (l.protocol === "https:" ? "; Secure" : "");
    } catch (e) {}
  }
  function SL(v, m) {
    return String(v || "")
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-+|-+$/g, "")
      .slice(0, m || 32);
  }
  function C(r, u) {
    u = (u || "").toLowerCase();
    if (/^(yt|youtube|shorts)/.test(u)) return "youtube_shorts";
    if (/^(chatgpt|openai|perplexity|claude|gemini|copilot|ai)/.test(u))
      return "ai_geo";
    if (/^google/.test(u)) return "google_organic";
    if (/^(bing|msn|duck|ddg)/.test(u)) return "bing_organic";
    if (/^(reddit|pinterest|twitter|x|facebook|tiktok)/.test(u))
      return "social_other";
    var x = "";
    try {
      x = new URL(r).hostname.toLowerCase();
    } catch (e) {}
    if (!x || x === S || x === "www." + S) return "internal_or_direct";
    if (
      /(chatgpt|openai|perplexity|claude|gemini\.google|copilot\.microsoft|grok)\./.test(
        x,
      )
    )
      return "ai_geo";
    if (/(youtube|youtu\.be)/.test(x)) return "youtube_shorts";
    if (/(^|\.)google\./.test(x)) return "google_organic";
    if (/(bing|msn|duckduckgo|search\.yahoo|search\.brave)\./.test(x))
      return "bing_organic";
    if (
      /(reddit|pinterest|pin\.it|t\.co|x\.com|twitter|facebook|instagram|tiktok|linkedin)/.test(
        x,
      )
    )
      return "social_other";
    return "internal_or_direct";
  }
  function R() {
    var s = "";
    try {
      s = sessionStorage.getItem(K) || "";
    } catch (e) {}
    var c = C(d.referrer, q.get("utm_source")),
      f = c !== "internal_or_direct" ? c : s || "internal_or_direct";
    try {
      if (f !== s) sessionStorage.setItem(K, f);
    } catch (e) {}
    return f;
  }
  function P(o) {
    if (T) o.is_test = true;
    var b = JSON.stringify(o);
    try {
      var ok = false;
      if (n.sendBeacon) {
        try {
          ok = n.sendBeacon(E, new Blob([b], { type: "text/plain" }));
        } catch (z) {
          ok = false;
        }
      }
      if (!ok) {
        fetch(E, {
          method: "POST",
          body: b,
          keepalive: true,
          mode: "cors",
        }).catch(function startBeacon() {});
      }
    } catch (e) {}
  }
  function M(x) {
    if (/(^|\.)(amazon\.(com|ca|co\.uk)|amzn\.to)$/.test(x)) return "amazon";
    if (/robinhood\.com/.test(x)) return "robinhood";
    if (/americanexpress\.com/.test(x)) return "amex";
    if (/(^|\.)whop\.com$/.test(x)) return "whop";
    if (/shopify\.(pxf\.io|com)/.test(x)) return "shopify";
    if (/slash\.com/.test(x)) return "slash";
    if (/flex\.one/.test(x)) return "flex";
    if (/coinbase\.com/.test(x)) return "coinbase";
  }
  function AMZ(cp, a, u) {
    var pg =
        SL(
          cp
            .replace(/^\/|\/$/g, "")
            .split("/")
            .pop() || "home",
          32,
        ) || "home",
      ts = a.dataset.trackSrc || a.dataset.src || "",
      ex =
        a.dataset.amzProduct ||
        a.dataset.productSlug ||
        (ts.indexOf("amz:") === 0 ? ts.slice(4) : ""),
      dp = u.pathname.match(/\/dp\/([A-Z0-9]{10})/i),
      pr =
        SL(
          ex ||
            (dp ? dp[1] : u.searchParams.get("k")) ||
            a.textContent ||
            "tackle",
          32,
        ) || "tackle",
      sub = ("castward_" + pg + "_" + pr).slice(0, 96);
    u.searchParams.set("tag", AT);
    u.searchParams.set("ascsubtag", u.searchParams.get("ascsubtag") || sub);
    a.rel = "sponsored nofollow noopener noreferrer";
    if (a.href !== u.href) a.href = u.href;
    return ts.indexOf("amz:") === 0 ? ts : "amz:" + pr;
  }
  CK();
  P({
    site: S,
    event_type: "pageview",
    page_path: l.pathname || "/",
    traffic_source: R(),
    device: w.innerWidth < 768 ? "mobile" : "desktop",
    via: "beacon",
  });
  function O(e) {
    if (!e.isTrusted || (e.type === "auxclick" && e.button !== 1)) return;
    var a = e.target && e.target.closest ? e.target.closest("a[href]") : null;
    if (!a) return;
    var u;
    try {
      u = new URL(a.href, l.origin);
    } catch (z) {
      return;
    }
    var cp = l.pathname || "/",
      es = R(),
      dv = w.innerWidth < 768 ? "mobile" : "desktop";
    if (u.origin === l.origin && u.pathname.indexOf("/go/") === 0) {
      CK();
      var ch = false;
      if (!u.searchParams.has("page")) {
        u.searchParams.set("page", cp);
        ch = true;
      }
      if (!u.searchParams.has("entry") && es) {
        u.searchParams.set("entry", es);
        ch = true;
      }
      if (ch) a.href = u.toString();
      var g = u.pathname.slice(4).split("/")[0].toLowerCase();
      if (g)
        P({
          site: S,
          event_type: "outbound_click",
          page_path: cp,
          partner_slug: g,
          placement_src:
            u.searchParams.get("src") ||
            a.dataset.trackSrc ||
            a.dataset.src ||
            "direct",
          target_host: "",
          traffic_source: es,
          device: dv,
          via: "beacon",
          trusted: true,
          verified_human: true,
        });
      return;
    }
    if (u.origin === l.origin) return;
    var p = M(u.hostname.toLowerCase());
    if (!p || !/^https?:$/.test(u.protocol)) return;
    CK();
    var pl =
      p === "amazon"
        ? AMZ(cp, a, u)
        : a.dataset.trackSrc || a.dataset.src || "direct-link";
    P({
      site: S,
      event_type: "outbound_click",
      page_path: cp,
      partner_slug: p,
      placement_src: pl,
      target_host: u.hostname.toLowerCase(),
      traffic_source: es,
      device: dv,
      via: "beacon",
      trusted: true,
      verified_human: true,
    });
  }
  d.addEventListener("click", O, { capture: true, passive: true });
  d.addEventListener("auxclick", O, { capture: true, passive: true });
})();
