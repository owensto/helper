(function () {
  'use strict';

  function fToC(f) {
    return ((f - 32) * 5 / 9).toFixed(1);
  }

  function initTimelineFilter() {
    var root = document.querySelector('[data-mt-timeline]');
    if (!root) return;
    var btns = Array.prototype.slice.call(root.querySelectorAll('[data-mt-pillar]'));
    var cards = Array.prototype.slice.call(root.querySelectorAll('[data-mt-event]'));
    btns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var pillar = btn.getAttribute('data-mt-pillar');
        btns.forEach(function (b) {
          var on = b === btn;
          b.classList.toggle('is-active', on);
          b.setAttribute('aria-pressed', String(on));
        });
        cards.forEach(function (card) {
          card.hidden = pillar !== 'all' && card.getAttribute('data-pillar') !== pillar;
        });
      });
    });
  }

  function initSpeciesMatrix() {
    var root = document.querySelector('[data-mt-matrix]');
    var dataEl = document.getElementById('mt-species-data');
    if (!root || !dataEl) return;

    var species = [];
    try {
      species = JSON.parse(dataEl.textContent || '[]');
    } catch (_e) {
      return;
    }
    var byId = {};
    species.forEach(function (s) { byId[s.id] = s; });

    var slider = root.querySelector('[data-mt-temp]');
    var readout = document.getElementById('mt-temp-readout');
    var search = root.querySelector('[data-mt-search]');
    var waterBtns = Array.prototype.slice.call(root.querySelectorAll('[data-mt-water]'));
    var presetBtns = Array.prototype.slice.call(root.querySelectorAll('[data-mt-temp-preset]'));
    var primeBtn = root.querySelector('[data-mt-prime-only]');
    var summaryEl = root.querySelector('[data-mt-summary]');
    var rows = Array.prototype.slice.call(root.querySelectorAll('[data-mt-species-row]'));

    var state = {
      tempF: slider ? Number(slider.value) : 65,
      water: 'all',
      primeOnly: false,
      query: ''
    };

    function classify(sp, tempF) {
      var aType = sp.alert_type;
      var aThresh = Number(sp.alert_threshold_f);
      if (aType === 'heat_stress' && tempF >= aThresh) {
        return {
          code: 'alert',
          label: aThresh <= 68 ? 'Hoot-Owl / Stress Alert' : 'Thermal Stress Alert',
          badgeClass: 'mt-badge mt-badge-alert'
        };
      }
      if (aType === 'cold_stun' && tempF <= aThresh) {
        return {
          code: 'alert',
          label: 'Cold-Stun Alert',
          badgeClass: 'mt-badge mt-badge-alert'
        };
      }
      if (tempF >= sp.prime_min_f && tempF <= sp.prime_max_f) {
        return {
          code: 'prime',
          label: 'Prime Feeding',
          badgeClass: 'mt-badge mt-badge-prime'
        };
      }
      if (tempF >= sp.active_min_f && tempF <= sp.active_max_f) {
        return {
          code: 'active',
          label: 'Active / Transition',
          badgeClass: 'mt-badge mt-badge-active'
        };
      }
      if (tempF < sp.active_min_f) {
        return {
          code: 'slow',
          label: 'Cold / Slow',
          badgeClass: 'mt-badge mt-badge-slow'
        };
      }
      return {
        code: 'slow',
        label: 'Warm / Deep Hold',
        badgeClass: 'mt-badge mt-badge-slow'
      };
    }

    function render() {
      var t = state.tempF;
      if (readout) readout.textContent = t + '°F (' + fToC(t) + '°C)';
      var terms = state.query.toLowerCase().trim().split(/\s+/).filter(Boolean);

      var primeNames = [];
      var alertItems = [];
      var shownCount = 0;

      rows.forEach(function (row) {
        var id = row.getAttribute('data-id');
        var sp = byId[id];
        if (!sp) return;
        var rowWater = row.getAttribute('data-water');
        var waterMatch = (
          state.water === 'all' ||
          rowWater === state.water ||
          rowWater === 'both'
        );
        var res = classify(sp, t);

        var badge = row.querySelector('[data-mt-status-badge]');
        if (badge) {
          badge.className = res.badgeClass;
          badge.textContent = res.label;
        }
        row.classList.toggle('is-prime-row', res.code === 'prime');
        row.classList.toggle('is-alert-row', res.code === 'alert');

        var textMatch = !terms.length || terms.every(function (term) {
          return row.textContent.toLowerCase().indexOf(term) !== -1;
        });
        var primeMatch = !state.primeOnly || res.code === 'prime';
        var show = waterMatch && textMatch && primeMatch;
        row.hidden = !show;

        if (waterMatch && textMatch) {
          if (res.code === 'prime') primeNames.push(sp.species);
          if (res.code === 'alert') alertItems.push(sp.species + ' (' + res.label + ')');
        }
        if (show) shownCount += 1;
      });

      if (summaryEl) {
        var primeText = primeNames.length
          ? primeNames.join(', ')
          : 'None in prime feeding band at this temperature — widen water filter or check active transition species below.';
        var html = '<p><strong>At ' + t + '°F (' + fToC(t) + '°C)</strong> · Showing <strong>' + shownCount +
          '</strong> species · <strong>' + primeNames.length + ' in Prime Metabolic Feeding Band:</strong> ' +
          primeText + '</p>';
        if (alertItems.length) {
          html += '<div class="mt-alert-box"><strong>Thermal / Release Alerts Active (' + alertItems.length + '):</strong> ' +
            alertItems.join(' · ') + '. Check local USGS gauges, NOAA NDBC buoys, and state Hoot-Owl or cold-stun advisories.</div>';
        }
        summaryEl.innerHTML = html;
      }
    }

    if (slider) {
      slider.addEventListener('input', function () {
        state.tempF = Number(slider.value);
        presetBtns.forEach(function (b) {
          b.classList.toggle('is-active', Number(b.getAttribute('data-mt-temp-preset')) === state.tempF);
        });
        render();
      });
    }

    presetBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var val = Number(btn.getAttribute('data-mt-temp-preset'));
        state.tempF = val;
        if (slider) slider.value = String(val);
        presetBtns.forEach(function (b) {
          b.classList.toggle('is-active', b === btn);
        });
        render();
      });
    });

    waterBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        state.water = btn.getAttribute('data-mt-water');
        waterBtns.forEach(function (b) {
          var on = b === btn;
          b.classList.toggle('is-active', on);
          b.setAttribute('aria-pressed', String(on));
        });
        render();
      });
    });

    if (primeBtn) {
      primeBtn.addEventListener('click', function () {
        state.primeOnly = !state.primeOnly;
        primeBtn.classList.toggle('is-active', state.primeOnly);
        primeBtn.setAttribute('aria-pressed', String(state.primeOnly));
        render();
      });
    }

    if (search) {
      search.addEventListener('input', function () {
        state.query = search.value || '';
        render();
      });
    }

    render();
  }

  function initCiteBox() {
    var root = document.querySelector('[data-mt-cite]');
    var dataEl = document.getElementById('mt-citations-data');
    if (!root || !dataEl) return;

    var citations = {};
    try {
      citations = JSON.parse(dataEl.textContent || '{}');
    } catch (_e) {
      return;
    }

    var btns = Array.prototype.slice.call(root.querySelectorAll('[data-mt-cite-fmt]'));
    var out = document.getElementById('mt-cite-output');
    var copyBtn = root.querySelector('[data-mt-copy-cite]');
    var status = document.getElementById('mt-cite-status');
    var activeFmt = 'markdown';

    btns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        activeFmt = btn.getAttribute('data-mt-cite-fmt') || 'markdown';
        btns.forEach(function (b) {
          var on = b === btn;
          b.classList.toggle('is-active', on);
          b.setAttribute('aria-pressed', String(on));
        });
        if (out && citations[activeFmt]) out.textContent = citations[activeFmt];
      });
    });

    if (copyBtn && out) {
      copyBtn.addEventListener('click', function () {
        var text = out.textContent || '';
        function done() {
          copyBtn.textContent = 'Copied ' + activeFmt.toUpperCase() + ' Citation ✓';
          if (status) status.textContent = 'Copied ' + activeFmt.toUpperCase() + ' citation to clipboard (CC-BY-4.0).';
          window.setTimeout(function () {
            copyBtn.textContent = 'Copy Citation';
          }, 2200);
        }
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(done).catch(function () {
            var ta = document.createElement('textarea');
            ta.value = text;
            document.body.appendChild(ta);
            ta.select();
            document.execCommand('copy');
            document.body.removeChild(ta);
            done();
          });
        } else {
          var ta = document.createElement('textarea');
          ta.value = text;
          document.body.appendChild(ta);
          ta.select();
          document.execCommand('copy');
          document.body.removeChild(ta);
          done();
        }
      });
    }
  }

  document.addEventListener('DOMContentLoaded', function () {
    initTimelineFilter();
    initSpeciesMatrix();
    initCiteBox();
  });
})();
