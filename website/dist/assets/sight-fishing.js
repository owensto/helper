(function () {
  var ACCESS_NOTES = {
    wade: 'Move slowly on foot, check bottom footing before stepping into soft mud or oyster shells, and confirm your exit route before water depth changes.',
    boat: 'Keep hull noise low, agree on clock-face direction calls (for example, 11 o\u2019clock at 40 feet) with the poler or partner, and clear loose line on deck.'
  };
  var CLARITY_NOTES = {
    'clear-sun': 'Keep the sun behind your shoulder when possible, wear polarized lenses with a dark-underbrim hat, and look for tails, shadows, and wakes before casting.',
    'glare-wind': 'Cloud cover, low sun, or wind ripple cuts visibility underwater. Shorten your scan distance, watch surface breaks and wakes, and switch to blind search casts if fish cannot be spotted cleanly.'
  };

  function buildBrief(profiles, selection) {
    var profile = null;
    for (var i = 0; i < profiles.length; i++) {
      if (profiles[i].id === selection.fishery) {
        profile = profiles[i];
        break;
      }
    }
    if (!profile) {
      profile = profiles[0];
    }
    var accessNote = ACCESS_NOTES[selection.access] || ACCESS_NOTES.wade;
    var clarityNote = CLARITY_NOTES[selection.clarity] || CLARITY_NOTES['clear-sun'];
    return {
      profile: profile,
      accessNote: accessNote,
      clarityNote: clarityNote
    };
  }

  function renderResult(container, brief) {
    container.textContent = '';
    var title = document.createElement('h3');
    title.textContent = brief.profile.label;
    container.appendChild(title);

    var dl = document.createElement('dl');
    dl.className = 'sf-dl';
    var items = [
      ['Habitat & depth', brief.profile.habitat],
      ['What to look for', brief.profile.cue],
      ['Forage & patterns', brief.profile.forage],
      ['Access check', brief.accessNote],
      ['Visibility & light', brief.clarityNote],
      ['Tide & water check', brief.profile.tideNote]
    ];
    for (var i = 0; i < items.length; i++) {
      var dt = document.createElement('dt');
      dt.textContent = items[i][0];
      var dd = document.createElement('dd');
      dd.textContent = items[i][1];
      dl.appendChild(dt);
      dl.appendChild(dd);
    }
    container.appendChild(dl);

    var srcP = document.createElement('p');
    srcP.className = 'small';
    srcP.textContent = 'Primary source: ';
    var a = document.createElement('a');
    a.href = brief.profile.sourceUrl;
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    a.textContent = brief.profile.sourceLabel;
    srcP.appendChild(a);
    container.appendChild(srcP);
  }

  function init() {
    var form = document.getElementById('sf-form');
    var dataEl = document.getElementById('sf-profiles');
    var result = document.getElementById('sf-result');
    if (!form || !dataEl || !result) return;
    var profiles = JSON.parse(dataEl.textContent || '[]');
    if (!profiles.length) return;

    function update() {
      var brief = buildBrief(profiles, {
        fishery: form.elements.fishery.value,
        access: form.elements.access.value,
        clarity: form.elements.clarity.value
      });
      renderResult(result, brief);
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      update();
    });
    form.addEventListener('change', update);
    form.addEventListener('reset', function () {
      setTimeout(function () {
        update();
        if (form.elements.fishery) form.elements.fishery.focus();
      }, 0);
    });
    update();
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { buildBrief: buildBrief, ACCESS_NOTES: ACCESS_NOTES, CLARITY_NOTES: CLARITY_NOTES };
  }
  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', init);
    } else {
      init();
    }
  }
})();
