(function (root) {
  'use strict';
  const KEY = 'castward.chat.v1';
  const esc = text => String(text).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  function inline(text, allowed) {
    let result = '', end = 0;
    const pattern = /\[([^\]\n]{1,200})\]\(([^\s)]+)\)/g;
    for (const match of text.matchAll(pattern)) {
      result += esc(text.slice(end, match.index));
      const href = match[2];
      result += allowed.has(href) && /^\/(?!\/)[a-zA-Z0-9/_?=&%#.-]+$/.test(href) ? '<a href="'+esc(href)+'">'+esc(match[1])+'</a>' : esc(match[1]);
      end = match.index + match[0].length;
    }
    return result + esc(text.slice(end));
  }
  function render(text, allowed = new Set()) {
    let output = '', list = '';
    for (const line of text.split('\n')) {
      const match = line.match(/^\s*(?:([-*])|\d+\.)\s+(.+)/);
      const type = match ? (match[1] ? 'ul' : 'ol') : '';
      if (list && type !== list) { output += '</'+list+'>'; list = ''; }
      if (type && !list) { list = type; output += '<'+list+'>'; }
      if (match) output += '<li>'+inline(match[2], allowed)+'</li>';
      else if (line.trim()) output += '<p>'+inline(line, allowed)+'</p>';
    }
    return output + (list ? '</'+list+'>' : '');
  }
  function parseEvent(block) {
    let type = 'message'; const data = [];
    for (const line of block.split('\n')) {
      if (line.startsWith('event:')) type = line.slice(6).trim();
      if (line.startsWith('data:')) data.push(line.slice(5).trimStart());
    }
    return {type, data:data.join('\n')};
  }
  // Retain partial UTF-8 and SSE frames across arbitrary network chunk boundaries.
  async function readStream(body, onEvent) {
    const reader = body.getReader(), decoder = new TextDecoder(); let buffer = '';
    function consume() {
      let match;
      while ((match = /\r?\n\r?\n/.exec(buffer))) {
        const block = buffer.slice(0, match.index).replace(/\r\n/g, '\n');
        buffer = buffer.slice(match.index + match[0].length);
        onEvent(parseEvent(block));
      }
    }
    try {
      while (true) {
        const {value, done} = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, {stream:true}); consume();
        if (buffer.length > 65536) throw Error('The answer stream is invalid.');
      }
      buffer += decoder.decode(); consume();
      if (buffer.trim()) onEvent(parseEvent(buffer.replace(/\r\n/g, '\n')));
    } finally { await reader.cancel().catch(() => {}); reader.releaseLock(); }
  }
  function requestMessages(history, text, page) {
    const messages = [...history.map(({role, content}) => ({role, content})), {role:'user', content:text}];
    while (messages.length > 12 || messages.reduce((n, m) => n + m.content.length, 0) + page.length > 4000) messages.shift();
    while (messages[0]?.role === 'assistant') messages.shift();
    return messages;
  }
  const api = {render, readStream, parseEvent, requestMessages};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (typeof document === 'undefined') return;
  let dialog, history = [], busy = false, controller;
  try {
    const saved = JSON.parse(sessionStorage.getItem(KEY));
    if (Array.isArray(saved)) history = saved.filter(m => m && ['user','assistant'].includes(m.role) && typeof m.content === 'string' && m.content.length <= 6000).slice(-12).map(m => ({role:m.role, content:m.content, links:Array.isArray(m.links) ? m.links.filter(x => typeof x === 'string').slice(0, 24) : []}));
  } catch (_) { /* Chat works without browser storage. */ }
  function save() { try { sessionStorage.setItem(KEY, JSON.stringify(history.slice(-12))); } catch (_) { /* Optional. */ } }
  function build() {
    dialog = document.createElement('dialog'); dialog.id = 'castward-chat'; dialog.setAttribute('aria-labelledby', 'chat-title');
    dialog.innerHTML = '<header class="chat-head"><h2 id="chat-title">Plan with Castward</h2><button type="button" data-plan-back hidden>Back</button><button type="button" data-chat-mode></button><button type="button" data-chat-clear>Clear</button><button type="button" data-chat-close aria-label="Close trip planner">✕</button></header><div class="plan-flow" aria-live="polite"></div><div class="chat-messages" role="log" aria-label="Trip conversation" aria-live="polite" aria-relevant="additions"></div><form class="chat-form"><label for="chat-input">Your trip question</label><textarea id="chat-input" rows="2" maxlength="1800" required placeholder="Where would you like to fish?"></textarea><button type="submit">Send</button><p class="chat-status" role="status"></p><p class="chat-privacy">AI trip help. Check local regulations and licences. Messages go to our AI provider. History stays in this tab. Do not include sensitive details.</p></form>';
    document.body.append(dialog);
    const log = dialog.querySelector('.chat-messages'), input = dialog.querySelector('textarea'), status = dialog.querySelector('.chat-status'), submit = dialog.querySelector('[type=submit]'), clear = dialog.querySelector('[data-chat-clear]');
    function message(role, content, links = []) {
      const node = document.createElement('div'); node.className = 'chat-message'; node.dataset.role = role;
      node.innerHTML = '<strong>'+(role === 'user' ? 'You' : 'Castward')+'</strong>'+render(content, new Set(links)); log.append(node); return node;
    }
    function redraw() {
      log.replaceChildren();
      if (history.length) history.forEach(m => message(m.role, m.content, m.links));
      else {
        message('assistant', 'Tell me about your trip. I can help with a place, a season, and a useful kit.');
        const starters = document.createElement('div'); starters.className = 'chat-starters';
        for (const question of ['Where can I plan a first saltwater trip?', 'What should I bring for a Montana river trip?', 'Help me plan a Florida Keys trip.']) {
          const button = document.createElement('button'); button.type = 'button'; button.textContent = question;
          button.onclick = () => { input.value = question; input.focus(); }; starters.append(button);
        }
        log.append(starters);
      }
    }
    // One-tap trip finder: three taps, then real trip pages from this site. The typed chat stays one tap away.
    const flow = dialog.querySelector('.plan-flow'), form = dialog.querySelector('form'), modeBtn = dialog.querySelector('[data-chat-mode]'), back = dialog.querySelector('[data-plan-back]');
    const WATER = [['river', 'Rivers and streams', 'rivers-streams'], ['lake', 'Lakes', 'lakes-reservoirs'], ['inshore', 'Flats, estuaries and surf', 'saltwater-flats'], ['offshore', 'Offshore and reef', 'offshore'], ['ice', 'Ice', 'ice-fishing']];
    let trips = null, failed = false, pick = {}, stage = 0, shown = 3, trail = [], mode = history.length ? 'chat' : 'flow';
    const match = extra => { const p = {...pick, ...extra}; return trips.filter(t => (!p.water || t[4].includes(p.water)) && (!p.where || t[3] === p.where) && (!p.fish || t[5].includes(p.fish))); };
    const count = n => n + (n === 1 ? ' trip' : ' trips');
    const top = (rows, field, max) => { const m = new Map(); for (const t of rows) for (const v of [].concat(t[field])) m.set(v, (m.get(v) || 0) + 1); return [...m].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])).slice(0, max); };
    const options = (rows, any) => rows.map(([v, label, n]) => '<button type="button" data-v="'+esc(v)+'"><b>'+esc(label)+'</b><span>'+count(n)+'</span></button>').join('')+'<button type="button" data-v="" class="plan-any"><b>'+any+'</b><span>'+count(match({}).length)+'</span></button>';
    function setMode(next) {
      mode = next; flow.hidden = mode !== 'flow'; log.hidden = form.hidden = mode === 'flow'; clear.hidden = mode === 'flow';
      modeBtn.textContent = 'Trip finder'; modeBtn.hidden = mode === 'flow'; back.hidden = mode !== 'flow' || !trail.length;
      if (mode === 'flow') { drawFlow(); if (!trips && !failed) loadTrips(); }
    }
    async function loadTrips() {
      try {
        const src = document.querySelector('script[data-plan-src]')?.dataset.planSrc; if (!src) throw Error('No trip list');
        const response = await fetch(src); if (!response.ok) throw Error('No trip list');
        const rows = await response.json(); if (!Array.isArray(rows) || !rows.length) throw Error('No trip list');
        trips = rows;
      } catch (_) { failed = true; }
      if (mode === 'flow') drawFlow();
    }
    function drawFlow() {
      back.hidden = !trail.length;
      if (failed) { flow.innerHTML = '<p class="plan-q">The trip list could not load.</p><div class="plan-actions"><a href="/trips/">Open all trips</a><button type="button" data-ask>Ask a question</button></div>'; return; }
      if (!trips) { flow.innerHTML = '<p class="plan-step">Open the trip list…</p>'; return; }
      const ask = '<p class="plan-alt"><button type="button" data-ask>Or ask a question in your own words</button></p>';
      // Skip a question when it cannot make the list shorter.
      if (stage === 1 && top(match({}), 3, 2).length < 2) stage = 2;
      if (stage === 2 && (match({}).length <= 3 || top(match({}), 5, 2).length < 2)) stage = 3;
      if (stage === 0) flow.innerHTML = '<p class="plan-step">Question 1 of 3</p><h3 class="plan-q">What water do you want to fish?</h3><div class="plan-options">'+options(WATER.map(([v, label]) => [v, label, match({water:v}).length]).filter(r => r[2]), 'Any water')+'</div><p class="plan-note">Three taps. Then you get real trip pages, a gear list and the licence page. Free.</p>'+ask;
      else if (stage === 1) flow.innerHTML = '<p class="plan-step">Question 2 of 3</p><h3 class="plan-q">Where?</h3><div class="plan-options">'+options(top(match({}), 3, 6).map(([v, n]) => [v, v, n]), 'Anywhere')+'</div>'+ask;
      else if (stage === 2) flow.innerHTML = '<p class="plan-step">Question 3 of 3</p><h3 class="plan-q">Which fish?</h3><div class="plan-options">'+options(top(match({}), 5, 6).map(([v, n]) => [v, v, n]), 'Any fish')+'</div>'+ask;
      else {
        const rows = match({}), water = WATER.find(w => w[0] === pick.water), parts = [water && water[1], pick.where, pick.fish].filter(Boolean);
        flow.innerHTML = '<p class="plan-step">Your short list</p><h3 class="plan-q">'+count(rows.length)+(rows.length === 1 ? ' matches' : ' match')+'</h3>'+(parts.length ? '<p class="plan-sum">'+esc(parts.join(' · '))+'</p>' : '')
          +'<ol class="plan-trips">'+rows.slice(0, shown).map(t => '<li><a href="'+esc(t[1])+'"><b>'+esc(t[0])+'</b><span>'+esc([t[2], t[3]].filter(Boolean).join(', '))+(t[5].length ? ' · '+esc(t[5].slice(0, 3).join(', ')) : '')+'</span></a></li>').join('')+'</ol>'
          +(rows.length > shown ? '<button type="button" class="plan-more" data-more>Show 3 more</button>' : '')
          +'<h4>Next steps</h4><ul class="plan-next">'+(water ? '<li><a href="/environments/'+water[2]+'/#shopping-list">What to bring: the gear list for '+esc(water[1].toLowerCase())+'</a></li>' : '<li><a href="/guides/">What to bring: gear guides with shopping lists</a></li>')
          +'<li><a href="/fishing-licenses/">Find the fishing licence for the place</a></li><li><a href="/tools/weather/">Check the fishing weather</a></li><li><a href="/near-me/">Find water near you</a></li></ul>'
          +'<p class="plan-note">These are planning guides from this site. Check local rules, seasons and licences before you go.</p><div class="plan-actions"><button type="button" data-restart>Start again</button><button type="button" data-ask>Ask a question</button></div>';
      }
      flow.scrollTop = 0;
    }
    flow.onclick = event => {
      const option = event.target.closest('[data-v]');
      if (option && stage < 3) { trail.push(stage); pick[['water', 'where', 'fish'][stage]] = option.dataset.v; stage++; shown = 3; drawFlow(); flow.querySelector('button,a')?.focus(); return; }
      if (event.target.closest('[data-more]')) { shown += 3; drawFlow(); return; }
      if (event.target.closest('[data-restart]')) { pick = {}; stage = 0; trail = []; drawFlow(); return; }
      if (event.target.closest('[data-ask]')) { const water = WATER.find(w => w[0] === pick.water); setMode('chat'); if (water || pick.where || pick.fish) input.value = 'Help me plan a '+(pick.fish ? pick.fish.toLowerCase()+' ' : '')+'fishing trip'+(water ? ' on '+water[1].toLowerCase() : '')+(pick.where ? ' in '+pick.where : '')+'.'; input.focus(); }
    };
    back.onclick = () => { if (!trail.length) return; stage = trail.pop(); ['water', 'where', 'fish'].slice(stage).forEach(key => delete pick[key]); shown = 3; drawFlow(); };
    modeBtn.onclick = () => { setMode(mode === 'flow' ? 'chat' : 'flow'); if (mode === 'chat') input.focus(); };
    dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
    api.focus = () => (mode === 'flow' ? dialog.querySelector('.plan-flow button, [data-chat-close]') : input)?.focus();
    setMode(mode);
    dialog.querySelector('[data-chat-close]').onclick = () => dialog.close();
    dialog.addEventListener('close', () => { controller?.abort(); document.querySelector('[data-chat-launch]')?.focus(); });
    clear.onclick = () => { if (!busy) { history = []; save(); redraw(); status.textContent = 'History cleared.'; input.focus(); } };
    dialog.querySelector('form').addEventListener('submit', async event => {
      event.preventDefault();
      const text = input.value.trim(); if (!text || busy) return;
      busy = true; submit.disabled = true; clear.disabled = true; input.disabled = true;
      log.setAttribute('aria-busy', 'true'); status.textContent = 'Prepare your trip answer…';
      log.querySelector('.chat-starters')?.remove();
      const userNode = message('user', text), answer = message('assistant', '');
      log.scrollTop = log.scrollHeight;
      const page = location.pathname.slice(0, 300), messages = requestMessages(history, text, page);
      const links = new Set(); let content = '', done = false;
      controller = new AbortController(); const timer = setTimeout(() => controller.abort(), 60000);
      try {
        const response = await fetch('/api/chat/', {method:'POST', headers:{'Content-Type':'application/json'}, signal:controller.signal, body:JSON.stringify({messages, page})});
        if (!response.ok) {
          let error; try { error = (await response.json()).error; } catch (_) { /* Use the generic message. */ }
          throw Error(error || 'The trip assistant is unavailable. Please try again.');
        }
        if (!response.body || !response.headers.get('content-type')?.includes('text/event-stream')) throw Error('The answer stream is unavailable.');
        await readStream(response.body, event => {
          if (!event.data) return;
          if (event.type === 'links') { const urls = JSON.parse(event.data); if (Array.isArray(urls)) urls.forEach(url => { if (typeof url === 'string') links.add(url); }); return; }
          if (event.type === 'error') throw Error('The answer stopped. Please try again.');
          if (event.data === '[DONE]') { done = true; return; }
          const chunk = JSON.parse(event.data);
          if (chunk.error) throw Error('The answer stopped. Please try again.');
          const delta = chunk.choices?.[0]?.delta?.content;
          if (typeof delta === 'string') {
            content += delta;
            if (content.length > 12000) throw Error('The answer is too long. Please try a shorter question.');
            const atBottom = log.scrollHeight - log.scrollTop - log.clientHeight < 90;
            answer.innerHTML = '<strong>Castward</strong>'+render(content, links);
            if (atBottom) log.scrollTop = log.scrollHeight;
          }
        });
        if (!done || !content.trim()) throw Error('The answer stopped. Please try again.');
        const previous = history;
        history = [...messages.map(m => ({...m, links:previous.find(old => old.role === m.role && old.content === m.content)?.links || []})), {role:'assistant', content, links:[...links]}].slice(-12);
        // Preserve the allowed links on retained assistant messages across requests.
        history = history.map(m => m.role === 'assistant' && !m.links ? {...m, links:[]} : m);
        save(); input.value = ''; status.textContent = 'Answer complete. Check local regulations and licences.';
      } catch (error) {
        userNode.remove(); answer.remove();
        status.textContent = error.name === 'AbortError' ? 'The answer stopped. Your question is ready to send again.' : error.message;
      } finally {
        clearTimeout(timer); controller = undefined; busy = false; submit.disabled = false; clear.disabled = false; input.disabled = false; log.setAttribute('aria-busy', 'false'); if (dialog.open) input.focus();
      }
    });
    redraw();
  }
  api.open = () => { if (!dialog) build(); if (!dialog.open) dialog.showModal(); api.focus(); };
  root.CastwardChat = api;
})(typeof window !== 'undefined' ? window : globalThis);
