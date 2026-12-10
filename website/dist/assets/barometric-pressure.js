(function () {
  var root = document.querySelector('[data-pressure-tool]');
  if (!root) return;
  var valEl = root.querySelector('[data-bp-val]');
  var unitEl = root.querySelector('[data-bp-unit]');
  var trendEl = root.querySelector('[data-bp-trend]');
  var windEl = root.querySelector('[data-bp-wind]');
  var outEl = root.querySelector('[data-bp-output]');
  var printBtn = root.querySelector('[data-bp-print]');
  var INHG_TO_HPA = 33.86389;
  var INHG_TO_MMHG = 25.4;
  var KT_TO_MPH = 1.15077945;

  function render() {
    var raw = parseFloat(valEl.value);
    var unit = unitEl.value;
    var trend = trendEl.value;
    var kt = parseFloat(windEl.value);
    if (!isFinite(raw) || raw <= 0) {
      outEl.innerHTML = '<p class="fw-res-main">Enter a valid barometric pressure reading.</p>';
      return;
    }
    var inhg = unit === 'inhg' ? raw : (unit === 'hpa' ? raw / INHG_TO_HPA : raw / INHG_TO_MMHG);
    var hpa = inhg * INHG_TO_HPA;
    var mmhg = inhg * INHG_TO_MMHG;
    var diffIn = inhg - 29.92;
    var diffHpa = hpa - 1013.25;
    var signIn = diffIn >= 0 ? '+' : '';
    var signHpa = diffHpa >= 0 ? '+' : '';

    var trendTxt = 'Steady pressure indicates a stable air mass between frontal boundaries.';
    if (trend === 'falling') {
      trendTxt = 'Falling pressure signals an approaching low-pressure trough or weather front; watch for increasing wind and shifting sky cover.';
    } else if (trend === 'rising') {
      trendTxt = 'Rising pressure typically follows frontal passage as a higher-pressure, drier air mass builds.';
    }

    var windTxt = '';
    if (isFinite(kt) && kt >= 0) {
      var mph = (kt * KT_TO_MPH).toFixed(1);
      if (kt >= 64) {
        windTxt = '<strong>' + kt + ' knots (' + mph + ' mph) — NWS Hurricane Force Wind Warning range (64+ kt):</strong> Extreme marine hazard; stay off the water.';
      } else if (kt >= 48) {
        windTxt = '<strong>' + kt + ' knots (' + mph + ' mph) — NWS Storm Warning range (48–63 kt):</strong> Severe marine hazard across all NWS zones.';
      } else if (kt >= 34) {
        windTxt = '<strong>' + kt + ' knots (' + mph + ' mph) — NWS Gale Warning range (34–47 kt):</strong> Dangerous winds for vessels of all sizes.';
      } else if (kt >= 20) {
        windTxt = '<strong>' + kt + ' knots (' + mph + ' mph) — NWS Small Craft Advisory wind range (20–33 kt by region):</strong> Hazardous conditions for small boats; verify your local WFO marine forecast and wave height criteria.';
      } else {
        windTxt = '<strong>' + kt + ' knots (' + mph + ' mph):</strong> Below standard NWS Small Craft Advisory wind thresholds (20–33 kt depending on region), though wave height, swell period, and boat size still govern safe launching.';
      }
    }

    outEl.innerHTML =
      '<p class="fw-res-main"><strong>' + inhg.toFixed(2) + ' inHg = ' + hpa.toFixed(2) + ' hPa (mb) = ' + mmhg.toFixed(1) + ' mmHg</strong> (' + signIn + diffIn.toFixed(2) + ' inHg / ' + signHpa + diffHpa.toFixed(1) + ' hPa vs NOAA 29.92 inHg / 1013.25 hPa standard).</p>' +
      '<p class="fw-res-sub">' + trendTxt + '</p>' +
      (windTxt ? '<p class="fw-res-sub">' + windTxt + '</p>' : '');
  }

  valEl.addEventListener('input', render);
  unitEl.addEventListener('change', render);
  trendEl.addEventListener('change', render);
  windEl.addEventListener('input', render);
  if (printBtn) printBtn.addEventListener('click', function () { window.print(); });
  render();
})();
